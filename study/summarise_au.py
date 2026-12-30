"""Counts for an Australian run (no names). Usage: summarise_au.py runs/<run> [data/au/panel_au.csv]"""
import collections, csv, json, math, sys
from pathlib import Path
import run as M
run = Path(sys.argv[1]); P = {r["cert"]: r for r in csv.DictReader(open(sys.argv[2] if len(sys.argv) > 2 else "data/au/panel_au.csv"))}
R = [json.loads(l) for l in open(run / "results.jsonl")]
BAD = ("challenge", "blocked")


def wilson(k, n, z=1.96):
    if not n: return (0, 0)
    p = k / n; d = 1 + z * z / n; m = (p + z * z / (2 * n)) / d; h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return round(100 * (m - h), 1), round(100 * (m + h), 1)


def figs(x):
    g = lambda r: (r["B"]["outcome"], r["D"]["outcome"])
    ok = [r for r in x if g(r)[0] == "ok"]; k = sum(g(r)[1] in BAD for r in ok); bs = sum(g(r)[0] in BAD and g(r)[1] in BAD for r in x)
    return {"n": len(x), "browser_ok": len(ok), "agent_stopped": k, "pct": round(100 * k / max(1, len(ok)), 1), "wilson95": wilson(k, len(ok)), "both_ok": sum(g(r) == ("ok", "ok") for r in x),
            "both_stopped": bs, "both_stopped_wilson95": wilson(bs, len(x)), "browser_stopped_agent_ok": sum(g(r)[0] in BAD and g(r)[1] == "ok" for r in x), "error": sum("error" in g(r)[0] or "error" in g(r)[1] for r in x)}


out = {"all": figs(R)}
for key in ("size", "scope", "retail"):
    for v in sorted({P[r["cert"]][key] for r in R}):
        out[f"{key}={v}"] = figs([r for r in R if P[r["cert"]][key] == v])
rb = [r["robots"] for r in R if r["robots"].get("present")]
out["robots"] = {"present": len(rb), "names_user_agent": sum(any(x[t]["named"] for t in M.USER_AGENTS) for x in rb), "names_crawler": sum(any(x[t]["named"] for t in M.CRAWLERS) for x in rb), "llms_txt": sum(bool(r["llms_txt"]) for r in R)}
out["edge_both_stopped"] = dict(collections.Counter((r["vendor"] or ["none"])[0] for r in R if r["B"]["outcome"] in BAD and r["D"]["outcome"] in BAD))
print(json.dumps(out, indent=1))  # breakdowns are for local reading only
(run / "counts.json").write_text(json.dumps({"all": out["all"], "robots": out["robots"]}, indent=1) + "\n")
