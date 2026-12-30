"""Agents at the Bank Door: fetch robots.txt, llms.txt and the homepage (browser arm + declared agent arm)
for FDIC-supervised banks. Public pages only. See PROTOCOL.md.

Usage:
  .venv/bin/python study/run.py --out runs/2026-12-14-pilot --limit 25 --sample 7 [--proxy]
  .venv/bin/python study/run.py --out runs/<date> [--certs 1,2,3]

--proxy reads SERPINTEL_PROXY_* (template with {user} {password} {host} {port} {country} {session}) from the file in
$BANKDOOR_PROXY_ENV (default .env); credentials are never printed or saved.
Without --proxy the run uses the machine's own exit (a US cloud runner for the full run).
"""
import argparse, asyncio, csv, json, os, random, re, secrets, sys
from datetime import datetime, timezone
from pathlib import Path

import httpx
from protego import Protego

VERSION = "0.1.0"
UA_AGENT = f"AgenticWebCensus/{VERSION} (+https://github.com/frostyhand/agentic-web-census; research; read-only; AI agent test)"
UA_TOKEN = "AgenticWebCensus"
UA_BROWSER = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
BROWSER_HEADERS = {
    "accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,*/*;q=0.8",
    "accept-language": "en-US,en;q=0.9",
    "upgrade-insecure-requests": "1",
    "sec-fetch-dest": "document", "sec-fetch-mode": "navigate", "sec-fetch-site": "none", "sec-fetch-user": "?1",
}
AGENT_HEADERS = {"accept": "text/html,*/*;q=0.8", "accept-language": "en-US,en;q=0.9"}
LANG = {"us": "en-US,en;q=0.9", "gb": "en-GB,en;q=0.9", "au": "en-AU,en;q=0.9"}
MAX_BODY = 64 * 1024
TIMEOUT = 20.0
ENV = Path(os.environ.get("BANKDOOR_PROXY_ENV", ".env"))  # file with SERPINTEL_PROXY_* settings

USER_AGENTS = ["ChatGPT-User", "Claude-User", "Perplexity-User", "Google-Agent", "Amazon-Agent"]
CRAWLERS = ["GPTBot", "OAI-SearchBot", "ClaudeBot", "PerplexityBot", "Google-Extended", "Applebot-Extended", "Amazonbot", "Meta-ExternalAgent", "CCBot", "Bytespider"]

# Challenge / block page markers (body or title)
CHALLENGE_RE = re.compile(
    r"just a moment\.\.\.|cf-chl-|challenge-platform|cf_chl_opt|attention required! \| cloudflare|"
    r"_Incapsula_Resource|incapsula incident|request unsuccessful\. incapsula|"
    r"px-captcha|_pxCaptcha|perimeterx|captcha-delivery\.com|geo\.captcha-delivery|datadome|"
    r"/_sec/cp_challenge|sec-if-cpt|akamai.{0,40}(?:challenge|bot)|"
    r"access denied.{0,200}reference #|you don't have permission to access|"
    r"the requested url was rejected|request rejected|support id is|"
    r"aws-waf-token|awswaf|"
    r"sucuri website firewall|access denied - sucuri|"
    r"enable javascript and cookies to continue|please enable js and disable any ad blocker|"
    r"verify you are (?:a )?human|are you a robot|bot detection|unusual traffic",
    re.I | re.S)


def load_proxy(country="us"):
    env = {}
    for line in ENV.read_text().splitlines():
        m = re.match(r'^\s*(SERPINTEL_PROXY_[A-Z_]+)\s*=\s*"?([^"]*)"?\s*$', line)
        if m:
            env[m.group(1)] = m.group(2)
    tpl = env["SERPINTEL_PROXY_TEMPLATE"]

    def make(session):
        # Same str.format call as SERP's serpintel/proxy/pool.py _render(); sticky session per bank.
        return tpl.format(host=env["SERPINTEL_PROXY_HOST"], port=env["SERPINTEL_PROXY_PORT"],
                          user=env.get("SERPINTEL_PROXY_USER", ""), password=env.get("SERPINTEL_PROXY_PASS", env.get("SERPINTEL_PROXY_PASSWORD", "")),
                          country=country, session=session)
    return make


def vendor(headers: httpx.Headers, cookies: str, body: str) -> list[str]:
    h = {k.lower(): v for k, v in headers.items()}
    keys = " ".join(h.keys())
    server = h.get("server", "").lower()
    v = set()
    if "cf-ray" in h or "__cf_bm" in cookies or server == "cloudflare":
        v.add("cloudflare")
    if "_abck" in cookies or "bm_sz" in cookies or "ak_bmsc" in cookies or "akamai" in server or "x-akamai" in keys or "akamaighost" in server:
        v.add("akamai")
    if "incap_ses" in cookies or "visid_incap" in cookies or "x-iinfo" in h or "x-cdn" in h and "imperva" in h.get("x-cdn", "").lower():
        v.add("imperva")
    if "_px" in cookies or "perimeterx" in body[:20000].lower():
        v.add("human_px")
    if "datadome" in cookies or "x-datadome" in h:
        v.add("datadome")
    if "x-amzn-waf" in keys or "aws-waf-token" in cookies or "awselb" in cookies or "cloudfront" in server or "x-amz-cf-id" in h:
        v.add("aws")
    if "bigip" in cookies.lower() or "ts01" in cookies.lower() or "f5" in server:
        v.add("f5")
    if "x-sucuri-id" in h or "sucuri" in server:
        v.add("sucuri")
    if "x-served-by" in h and "cache-" in h.get("x-served-by", "") or "fastly" in keys:
        v.add("fastly")
    if "x-azure-ref" in h:
        v.add("azure_fd")
    return sorted(v)


# Pages answered below 400 that are really a stop. Checked first, because the status alone reads as success.
WAIT_RE = re.compile(r"<title>\s*one moment, please|sucuri_cloudproxy_js", re.I)
ERROR_PAGE_RE = re.compile(r"page cannot be displayed\. please contact your service provider", re.I)


def visible_words(body):
    text = re.sub(r"(?is)<(script|style|noscript)\b.*?</\1>|<[^>]+>", " ", body)
    return len(text.split())


def classify(status, body, err):
    if err:
        return "error"
    title = re.search(r"<title[^>]*>(.*?)</title>", body, re.I | re.S)
    t = (title.group(1).strip() if title else "")[:200]
    if status < 400:
        if WAIT_RE.search(body[:MAX_BODY]) and len(body) < 20000:
            return "challenge"
        if ERROR_PAGE_RE.search(body[:MAX_BODY]) and len(body) < 2000:
            return "blocked"
    if CHALLENGE_RE.search(body[:MAX_BODY]) and (status >= 400 or len(body) < 40000 or re.search(r"just a moment|attention required|access denied|captcha|robot", t, re.I)):
        if status >= 400:
            return "challenge" if status in (403, 429, 503) and re.search(r"just a moment|captcha|challenge|verify", body[:MAX_BODY], re.I) else "blocked"
        # Bot vendors also put their script on ordinary pages, so a marker on a page with real content is not a challenge.
        if visible_words(body[:MAX_BODY]) < 60:
            return "challenge"
    if status in (401, 403, 406, 429, 451, 503):
        return "blocked"
    if 200 <= status < 400:
        return "ok"
    return "error_status"


async def get(client: httpx.AsyncClient, url: str, headers: dict, limit=MAX_BODY):
    try:
        async with client.stream("GET", url, headers=headers) as r:
            buf = b""
            async for chunk in r.aiter_bytes():
                buf += chunk
                if len(buf) >= limit:
                    break
            cookies = "; ".join(f"{k}" for k in r.cookies.keys()) + "; " + " ".join(r.headers.get_list("set-cookie"))
            body = buf.decode(r.encoding or "utf-8", errors="replace")
            return {"status": r.status_code, "final": str(r.url), "headers": r.headers, "cookies": cookies, "body": body, "err": None,
                    "redirects": [str(h.url) for h in r.history]}
    except Exception as e:  # noqa: BLE001
        msg = f"{type(e).__name__}: {str(e)[:160]}"
        return {"status": 0, "final": url, "headers": httpx.Headers(), "cookies": "", "body": "", "err": msg, "redirects": []}


def robots_summary(txt):
    if not txt:
        return {"present": False}
    rp = Protego.parse(txt)
    groups = {m.group(1).strip().lower() for m in re.finditer(r"(?im)^\s*user-agent\s*:\s*([^\s#]+)", txt)}
    out = {"present": True, "us_allowed_home": rp.can_fetch("/", UA_TOKEN), "star_home": rp.can_fetch("/", "*"),
           "ai_comment": bool(re.search(r"(?im)^\s*#.*\b(?:agents?|agentic|LLM|AI\b)", txt))}
    for t in USER_AGENTS + CRAWLERS:
        out[t] = {"named": t.lower() in groups, "home": rp.can_fetch("/", t)}
    return out


async def one_bank(bank, make_proxy, out_dir, sem):
    async with sem:
        session = secrets.token_hex(6)
        proxy = make_proxy(session) if make_proxy else None
        rec = {"cert": bank["cert"], "size": bank["size"], "state": bank["state"], "host": bank["host"],
               "ts": datetime.now(timezone.utc).isoformat(timespec="seconds")}
        async with httpx.AsyncClient(proxy=proxy, follow_redirects=True, timeout=TIMEOUT, http2=False, verify=True) as c:
            base = f"https://{bank['host']}"
            rb = await get(c, base + "/robots.txt", {"user-agent": UA_AGENT, **AGENT_HEADERS}, limit=512 * 1024)
            robots_txt = rb["body"] if rb["status"] == 200 and "<html" not in rb["body"][:500].lower() else ""
            rec["robots_status"] = rb["status"] or rb["err"]
            rec["robots"] = robots_summary(robots_txt)
            lt = await get(c, base + "/llms.txt", {"user-agent": UA_AGENT, **AGENT_HEADERS}, limit=8192)
            rec["llms_txt"] = lt["status"] == 200 and "<html" not in lt["body"][:500].lower() and len(lt["body"].strip()) > 20
            if robots_txt and not rec["robots"]["us_allowed_home"]:
                rec["skipped"] = "robots_opt_out"
            else:
                arms = [("B", {"user-agent": UA_BROWSER, **BROWSER_HEADERS}), ("D", {"user-agent": UA_AGENT, **AGENT_HEADERS})]
                random.shuffle(arms)
                rec["order"] = "".join(a for a, _ in arms)
                for i, (arm, hdrs) in enumerate(arms):
                    if i:
                        await asyncio.sleep(random.uniform(2, 4))
                    r = await get(c, base + "/", hdrs)
                    title = re.search(r"<title[^>]*>(.*?)</title>", r["body"], re.I | re.S)
                    rec[arm] = {"status": r["status"], "outcome": classify(r["status"], r["body"], r["err"]),
                                "final_host": re.sub(r"^https?://([^/]+).*$", r"\1", r["final"]), "err": r["err"],
                                "title": re.sub(r"\s+", " ", title.group(1)).strip()[:120] if title else "",
                                "bytes": len(r["body"]), "vendor": vendor(r["headers"], r["cookies"], r["body"]),
                                "server": r["headers"].get("server", "")[:60]}
                    snap = out_dir / "snap" / f"{bank['cert']}_{arm}.html"
                    snap.write_text(r["body"][:MAX_BODY])
        b, d = rec.get("B", {}), rec.get("D", {})
        rec["vendor"] = sorted(set(b.get("vendor", [])) | set(d.get("vendor", [])))
        rec["declared_penalised"] = b.get("outcome") == "ok" and d.get("outcome") in ("challenge", "blocked")
        rec["browser_penalised"] = d.get("outcome") == "ok" and b.get("outcome") in ("challenge", "blocked")
        return rec


async def safe_bank(bank, make_proxy, out_dir, sem):
    try:
        return await one_bank(bank, make_proxy, out_dir, sem)
    except Exception as e:  # noqa: BLE001
        return {"cert": bank["cert"], "size": bank["size"], "state": bank["state"], "host": bank["host"],
                "fatal": f"{type(e).__name__}: {str(e)[:160]}", "vendor": [], "declared_penalised": False, "browser_penalised": False}


async def main(a):
    banks = list(csv.DictReader(open(a.panel)))
    lang = LANG.get(a.country, LANG["us"])
    BROWSER_HEADERS["accept-language"] = AGENT_HEADERS["accept-language"] = lang
    if a.certs:
        want = set(a.certs.split(","))
        banks = [b for b in banks if b["cert"] in want]
    elif a.limit:
        rnd = random.Random(a.sample)
        by = {}
        for b in banks:
            by.setdefault(b["size"], []).append(b)
        # stratified pilot: all sizes represented
        if set(by) == {"community", "mid", "large"}:
            quota = {"large": max(3, a.limit // 5), "mid": max(5, a.limit // 3)}
            quota["community"] = a.limit - quota["large"] - quota["mid"]
        else:  # any other strata: equal shares, remainder to the largest stratum
            quota = {s: min(len(v), a.limit // len(by)) for s, v in by.items()}
            big = max(by, key=lambda s: len(by[s]))
            quota[big] = min(len(by[big]), quota[big] + a.limit - sum(quota.values()))
        banks = [x for s, q in quota.items() for x in rnd.sample(by[s], q)]
    out = Path(a.out)
    (out / "snap").mkdir(parents=True, exist_ok=True)
    make_proxy = load_proxy(a.country) if a.proxy else None
    if make_proxy:
        async with httpx.AsyncClient(proxy=make_proxy(secrets.token_hex(6)), timeout=30) as c:
            g = (await c.get("https://ipinfo.io/json")).json()
        want = {"gb": "GB"}.get(a.country, a.country.upper())
        if g.get("country") != want:
            sys.exit(f"exit is not in {want}; stopping")
        print(f"exit: {want}")
    sem = asyncio.Semaphore(a.concurrency)
    res_p = out / "results.jsonl"
    done = set()
    if res_p.exists():  # resume
        done = {json.loads(l)["cert"] for l in open(res_p)}
        banks = [b for b in banks if b["cert"] not in done]
    recs = []
    with open(res_p, "a") as f:
        for i, fut in enumerate(asyncio.as_completed([safe_bank(b, make_proxy, out, sem) for b in banks]), 1):
            r = await fut
            recs.append(r)
            f.write(json.dumps(r) + "\n")
            f.flush()
            if i % 100 == 0:
                print(f"{i + len(done)} done", flush=True)
    recs = [json.loads(l) for l in open(res_p)]
    meta = {"version": VERSION, "ua_agent": UA_AGENT, "ua_browser": UA_BROWSER, "exit": f"{a.country}_residential_proxy" if a.proxy else "direct", "panel": a.panel,
            "n": len(recs), "finished": datetime.now(timezone.utc).isoformat(timespec="seconds")}
    (out / "meta.json").write_text(json.dumps(meta, indent=2))
    print(f"done: {len(recs)} banks -> {out}")


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--out", required=True)
    p.add_argument("--limit", type=int, default=0)
    p.add_argument("--sample", type=int, default=7)
    p.add_argument("--certs", default="")
    p.add_argument("--proxy", action="store_true")
    p.add_argument("--concurrency", type=int, default=8)
    p.add_argument("--panel", default="data/panel.csv")
    p.add_argument("--country", default="us", help="proxy exit country code: us, gb or au")
    asyncio.run(main(p.parse_args()))
