"""Reapply run.classify to the saved pages of a finished run, without fetching anything.

Usage: .venv/bin/python study/reclassify.py runs/<date>
Writes runs/<date>/results-corrected.jsonl, which analyze.py then uses. results.jsonl is never changed.
"""
import collections, json, sys
from pathlib import Path

from run import classify

run = Path(sys.argv[1])
rows = {r["cert"]: r for r in map(json.loads, open(run / "results.jsonl"))}  # last record per cert
STOPPED = ("challenge", "blocked")
changes, changed = collections.Counter(), []
for r in rows.values():
    if not (r.get("B") and r.get("D")):
        continue
    old = (r["B"]["outcome"], r["D"]["outcome"])
    for arm in "BD":
        if r[arm]["outcome"] != "error":
            body = (run / "snap" / f"{r['cert']}_{arm}.html").read_text(errors="replace")
            r[arm]["outcome"] = classify(r[arm]["status"], body, None)
    b, d = r["B"]["outcome"], r["D"]["outcome"]
    r["declared_penalised"] = b == "ok" and d in STOPPED
    r["browser_penalised"] = d == "ok" and b in STOPPED
    if (b, d) != old:
        changes[f"{' / '.join(old)} -> {b} / {d}"] += 1
        changed.append(r["cert"])
(run / "results-corrected.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows.values()))
print(f"{len(changed)} banks changed (browser / agent):")
for k, n in changes.most_common():
    print(f"  {n}  {k}")
if "--certs" in sys.argv:  # local check only: cert numbers are not published
    print(*changed)
