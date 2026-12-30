"""Checks for a Australian run. Local output only (names hosts).
  list <run>      firms not ok in both arms, and thin or waiting-page "ok" bodies
  sample <run>    certs for the rerun: every not-ok/ok firm plus random ok/ok firms up to 50 (seed 29)
  compare <a> <b> agreement of outcome pairs
  identity <run>  on penalised firms: browser, declared agent, research identity without "AI", curl; one Australian IP per firm"""
import asyncio, json, random, re, secrets, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import run as R
import httpx
WAIT = re.compile(r"one moment, please|please wait while|request is being verified|checking your|window\.location\.href=\"/lander|captcha|enable javascript", re.I)


def load(p):
    return {r["cert"]: r for r in map(json.loads, open(Path(p) / "results.jsonl"))}


def pair(r):
    return (r.get("B", {}).get("outcome", "skipped"), r.get("D", {}).get("outcome", "skipped"))


async def identity(run):
    rs = [r for r in load(run).values() if r["declared_penalised"] or r["browser_penalised"] or r["cert"] in sys.argv[3:]]
    mk = R.load_proxy("au")
    H = {"browser": {"user-agent": R.UA_BROWSER, **R.BROWSER_HEADERS, "accept-language": R.LANG["au"]},
         "agent": {"user-agent": R.UA_AGENT, **R.AGENT_HEADERS, "accept-language": R.LANG["au"]},
         "research_no_ai": {"user-agent": "HomepageResearch/0.1 (+https://github.com/frostyhand/agentic-web-census; research; read-only)", **R.AGENT_HEADERS, "accept-language": R.LANG["au"]},
         "agent_ua_browser_headers": {**R.BROWSER_HEADERS, "accept-language": R.LANG["au"], "user-agent": R.UA_AGENT},
         "curl": {"user-agent": "curl/8.7.1", "accept": "*/*"}}

    async def one(r):
        res = {}
        async with httpx.AsyncClient(proxy=mk(secrets.token_hex(6)), follow_redirects=True, timeout=20) as c:
            for k in random.sample(list(H), len(H)):
                x = await R.get(c, f"https://{r['host']}/", H[k])
                res[k] = f"{R.classify(x['status'], x['body'], x['err'])}:{x['status']}"
                await asyncio.sleep(2)
        return r, res
    for r, res in await asyncio.gather(*[one(r) for r in rs]):
        print(r["cert"], r["host"], r["vendor"], {k: res[k] for k in H})


cmd, *a = sys.argv[1:]
if cmd == "list":
    for r in sorted(load(a[0]).values(), key=pair):
        thin = []
        for arm in "BD":
            p = Path(a[0]) / "snap" / f"{r['cert']}_{arm}.html"
            if pair(r)["BD".index(arm)] == "ok" and p.exists():
                s = p.read_text(errors="replace")
                if len(s) < 3000 or (len(s) < 20000 and WAIT.search(s)):
                    thin.append(f"{arm}:{len(s)}b")
        if pair(r) != ("ok", "ok") or thin:
            print(r["cert"], r["size"], r["host"], pair(r), [r.get(x, {}).get("status") for x in "BD"], r["vendor"], "THIN " + str(thin) if thin else "",
                  (r.get("B", {}).get("err") or "")[:70], r.get("B", {}).get("title", "")[:40], "|", r.get("D", {}).get("title", "")[:40], r.get("fatal", ""))
elif cmd == "sample":
    d = load(a[0]); bad = [c for c, r in d.items() if pair(r) != ("ok", "ok")]
    good = sorted(c for c in d if c not in bad)
    print(",".join(bad + random.Random(29).sample(good, max(25, 50 - len(bad)))))
elif cmd == "compare":
    x, y = load(a[0]), load(a[1]); k = [c for c in y if c in x]
    print(f"rerun {len(k)}; outcome pairs agree {sum(pair(x[c]) == pair(y[c]) for c in k)}; penalised {sum(x[c]['declared_penalised'] for c in k)} then {sum(y[c]['declared_penalised'] for c in k)}")
    for c in k:
        if pair(x[c]) != pair(y[c]):
            print(" ", c, x[c]["host"], pair(x[c]), "->", pair(y[c]), (y[c].get("B", {}).get("err") or x[c].get("B", {}).get("err") or "")[:70])
elif cmd == "identity":
    asyncio.run(identity(a[0]))
