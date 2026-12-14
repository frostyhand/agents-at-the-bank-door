"""Build data/panel.csv from FDIC BankFind: active institutions supervised by the FDIC (REGAGNT = FDIC) with a website.
Size classes from total assets (thousands of dollars): community < $1B, mid $1B to $10B, large >= $10B.

Usage: python3 study/build_panel.py
"""
import csv, json, urllib.parse, urllib.request
from pathlib import Path

q = urllib.parse.urlencode({"filters": "ACTIVE:1", "fields": "NAME,CERT,WEBADDR,STALP,ASSET,REGAGNT", "limit": 10000, "format": "json"})
with urllib.request.urlopen(f"https://api.fdic.gov/banks/institutions?{q}", timeout=60) as r:
    rows = [x["data"] for x in json.load(r)["data"]]
rows = [r for r in rows if r.get("REGAGNT") == "FDIC" and r.get("WEBADDR")]


def host(w):
    w = w.strip().lower()
    for p in ("https://", "http://"):
        if w.startswith(p):
            w = w[len(p):]
    return w.split("/")[0].strip(".")


Path("data").mkdir(exist_ok=True)
with open("data/panel.csv", "w", newline="") as f:
    wr = csv.writer(f)
    wr.writerow(["cert", "name", "state", "asset_k", "size", "host"])
    for r in sorted(rows, key=lambda r: r["CERT"]):
        a = r.get("ASSET") or 0
        wr.writerow([r["CERT"], r["NAME"], r["STALP"], a, "large" if a >= 10_000_000 else "mid" if a >= 1_000_000 else "community", host(r["WEBADDR"])])
print(f"{len(rows)} banks -> data/panel.csv")
