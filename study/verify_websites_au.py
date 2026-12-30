"""Check that each candidate website belongs to the APRA-listed institution: one homepage fetch per candidate host from an
Australian exit, then look for the legal name, or the name words plus an ABN/AFSL, on the page.
Reads data/au/panel_src.txt, writes data/au/verify.csv (both local only)."""
import asyncio, csv, html, re, secrets, sys
from pathlib import Path
import httpx
sys.path.insert(0, str(Path(__file__).parent))
import run as R
D = Path(__file__).resolve().parent.parent / "data/au"


async def fetch(host, mk, sem):
    async with sem:
        h = {"user-agent": R.UA_BROWSER, **R.BROWSER_HEADERS, "accept-language": R.LANG["au"]}
        try:
            async with httpx.AsyncClient(proxy=mk(secrets.token_hex(6)), follow_redirects=True, timeout=25) as c:
                return host, await R.get(c, f"https://{host}/", h, limit=1_500_000)
        except Exception as e:  # noqa: BLE001
            return host, {"status": 0, "body": "", "final": "", "err": type(e).__name__}


async def main():
    only = set(sys.argv[1].split(",")) if len(sys.argv) > 1 else None
    src = [l.split("|") for l in (D / "panel_src.txt").read_text().splitlines() if l and l[0] != "#"]
    src = [s for s in src if not only or s[0] in only]
    mk, sem = R.load_proxy("au"), asyncio.Semaphore(20)
    async with httpx.AsyncClient(proxy=mk(secrets.token_hex(6)), timeout=30) as c:
        g = (await c.get("https://ipinfo.io/json")).json().get("country")
    if g != "AU":
        sys.exit(f"exit is {g}, not AU")
    got = dict(await asyncio.gather(*[fetch(h, mk, sem) for h in sorted({h for s in src for h in s[3].split()})]))
    print("hosts", len(got), "decoded bytes", sum(len(v["body"]) for v in got.values()))
    out = []
    norm = lambda s: re.sub(r"[^a-z0-9]+", " ", html.unescape(s).lower().replace("&", " and ").replace("limited", "ltd")).strip()
    for i, name, grp, hosts in src:
        for h in hosts.split():
            r = got[h]; b = r["body"]
            text = norm(re.sub(r"<[^>]+>", " ", re.sub(r"(?is)<(script|style)\b.*?</\1>", " ", b)))
            legal = norm(re.sub(r"\s*\([AF]\d\d\)$", "", name))
            t = re.search(r"(?is)<title[^>]*>(.*?)</title>", b)
            abn = re.search(r"\babn\s*((?:\d\s*){11})", text)
            out.append({"id": i, "name": name, "group": grp, "cand": h, "final_host": re.sub(r"^https?://([^/]+).*$", r"\1", r["final"]) if r["status"] else "",
                        "status": r["status"], "outcome": R.classify(r["status"], b, r["err"]), "legal_name": legal in text or legal in norm(b), "abn": abn.group(1).strip() if abn else "",
                        "title": re.sub(r"\s+", " ", html.unescape(t.group(1))).strip()[:70] if t else "", "err": (r["err"] or "")[:50]})
    p = D / ("verify_extra.csv" if only else "verify.csv")
    with open(p, "w", newline="") as o:
        w = csv.DictWriter(o, fieldnames=list(out[0])); w.writeheader(); w.writerows(out)
    for r in out:
        print("|".join(str(v) for v in r.values()))


asyncio.run(main())
