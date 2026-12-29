"""Summarise a run: outcomes by arm, declared-agent penalty by size, edge vendor and website platform; robots.txt and llms.txt.

Usage: .venv/bin/python study/analyze.py runs/<date>
Writes runs/<date>/summary.md and runs/<date>/rows.csv. Bank names never appear in outputs (cert numbers only in rows.csv).
"""
import collections, csv, json, re, sys
from pathlib import Path

run = Path(sys.argv[1])
src = run / "results-corrected.jsonl"  # written by reclassify.py
if not src.exists():
    src = run / "results.jsonl"
R = [json.loads(l) for l in open(src)]
# keep the last record per cert (resume safety)
R = list({r["cert"]: r for r in R}.values())

GEN_RE = re.compile(r'<meta[^>]+name=["\']generator["\'][^>]+content=["\']([^"\']+)', re.I)
BY_RE = re.compile(r"(?:website|site|web site|web design|designed|developed|powered)\s+(?:design(?:ed)?\s+)?(?:and\s+\w+\s+)?by:?\s*(?:<[^>]+>\s*)*([A-Z][\w&.\- ]{2,40})", re.I)
HOST_RE = re.compile(r'(?:src|href)=["\']https?://([a-z0-9.-]+)', re.I)


def platform(cert):
    p = run / "snap" / f"{cert}_B.html"
    if not p.exists():
        return "", "", set()
    s = p.read_text(errors="replace")
    g = GEN_RE.search(s)
    gen = re.sub(r"\s*[\d.]+$", "", g.group(1).strip())[:40] if g else ""
    b = BY_RE.search(re.sub(r"\s+", " ", s))
    by = b.group(1).strip()[:40] if b else ""
    hosts = {".".join(h.lower().split(".")[-2:]) for h in HOST_RE.findall(s)}
    return gen, by, hosts


def pct(a, b):
    return f"{a} of {b} ({100 * a / b:.1f}%)" if b else f"{a} of 0"


rows = []
host_counts = collections.Counter()
for r in R:
    gen, by, hosts = platform(r["cert"])
    r["gen"], r["by"], r["hosts"] = gen, by, hosts
    host_counts.update(hosts)
    rows.append(r)

measured = [r for r in rows if r.get("B") and r.get("D")]
pair = collections.Counter((r["B"]["outcome"], r["D"]["outcome"]) for r in measured)
both_ok_or_pen = [r for r in measured if r["B"]["outcome"] == "ok"]
pen = [r for r in measured if r["declared_penalised"]]
bpen = [r for r in measured if r["browser_penalised"]]

L = []
L.append(f"# Agents at the Bank Door: run {run.name}\n")
L.append(f"Panel: {len(rows)} FDIC-supervised banks. Homepage measured in both arms: {len(measured)}. "
         f"Skipped by robots.txt opt-out: {sum(1 for r in rows if r.get('skipped') == 'robots_opt_out')}. Fatal errors: {sum(1 for r in rows if r.get('fatal'))}.\n")
L.append("## Outcome pairs (browser arm, declared agent arm)\n")
for (b, d), n in pair.most_common():
    L.append(f"- {b} / {d}: {n}")
L.append("")
L.append("## Headline\n")
L.append(f"- Browser arm reached the homepage: {pct(len(both_ok_or_pen), len(measured))}")
L.append(f"- Of those, **declared agent challenged or blocked on the same IP: {pct(len(pen), len(both_ok_or_pen))}**")
L.append(f"- Reverse (agent ok, browser blocked): {len(bpen)}")
L.append(f"- Both arms blocked or challenged: {sum(n for (b, d), n in pair.items() if b in ('challenge', 'blocked') and d in ('challenge', 'blocked'))}")
L.append("")
L.append("## Declared agent penalty by size (of banks where the browser got in)\n")
for s in ("community", "mid", "large"):
    base = [r for r in both_ok_or_pen if r["size"] == s]
    L.append(f"- {s}: {pct(sum(r['declared_penalised'] for r in base), len(base))}")
L.append("")
L.append("## Edge vendor (any arm)\n")
vc = collections.Counter(v for r in measured for v in r["vendor"])
L.append(f"- none detected: {sum(1 for r in measured if not r['vendor'])}")
for v, n in vc.most_common():
    vp = sum(1 for r in both_ok_or_pen if v in r["vendor"] and r["declared_penalised"])
    vb = sum(1 for r in both_ok_or_pen if v in r["vendor"])
    L.append(f"- {v}: {n} banks; declared agent penalised at {pct(vp, vb)}")
L.append("")
P = ["# Platforms among penalised banks (LOCAL ONLY: names vendors; never publish)\n"]
P.append("## Penalised banks: shared platforms (meta generator, credit line, common asset hosts)\n")
gc = collections.Counter(r["gen"] for r in pen if r["gen"])
bc = collections.Counter(r["by"] for r in pen if r["by"])
hc = collections.Counter(h for r in pen for h in r["hosts"])
P.append("- generator: " + ", ".join(f"{k} ({v})" for k, v in gc.most_common(8)))
P.append("- credit line: " + ", ".join(f"{k} ({v})" for k, v in bc.most_common(8)))
P.append("- asset hosts over-represented among penalised banks (share penalised vs all measured):")
for h, n in hc.most_common(15):
    allc = sum(1 for r in measured if h in r["hosts"])
    if n >= 3:
        P.append(f"  - {h}: {n} penalised of {allc} banks using it")
P.append("")
rp = [r["robots"] for r in rows if r.get("robots")]
present = [x for x in rp if x.get("present")]
L.append("## robots.txt and llms.txt\n")
L.append(f"- robots.txt present: {pct(len(present), len(rows))}")
for t in ["ChatGPT-User", "Claude-User", "Perplexity-User", "Google-Agent", "Amazon-Agent", "GPTBot", "ClaudeBot", "PerplexityBot", "Google-Extended", "CCBot"]:
    L.append(f"- {t}: named {sum(1 for x in present if x[t]['named'])}, homepage disallowed {sum(1 for x in present if not x[t]['home'])}")
L.append(f"- AI-related comment in robots.txt: {sum(1 for x in present if x.get('ai_comment'))}")
L.append(f"- llms.txt present: {pct(sum(1 for r in rows if r.get('llms_txt')), len(rows))}")
(run / "summary.md").write_text("\n".join(L) + "\n")
(run / "platforms-local.md").write_text("\n".join(P) + "\n")

with open(run / "rows.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["cert", "size", "state", "B_status", "B_outcome", "D_status", "D_outcome", "declared_penalised", "vendor", "generator", "credit", "robots_present", "llms_txt", "fatal"])
    for r in rows:
        b, d = r.get("B", {}), r.get("D", {})
        w.writerow([r["cert"], r["size"], r["state"], b.get("status"), b.get("outcome"), d.get("status"), d.get("outcome"), r.get("declared_penalised"),
                    "|".join(r.get("vendor", [])), r["gen"], r["by"], (r.get("robots") or {}).get("present"), r.get("llms_txt"), r.get("fatal", "")])
def edge(r):
    v = r.get("vendor", [])
    for k in ("akamai", "cloudflare", "aws", "fastly", "imperva", "sucuri", "azure_fd"):
        if k in v:
            return k
    return "other" if v else "none_detected"
agg = collections.Counter((r["size"], edge(r), r["B"]["outcome"], r["D"]["outcome"]) for r in measured)
with open(run / "aggregate.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["size_class", "edge", "browser_arm", "declared_agent_arm", "banks"])
    for k, n in sorted(agg.items()):
        w.writerow([*k, n])
print("\n".join(L))
