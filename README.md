# Agents at the Bank Door

How the public websites of banks treat AI agents that say what they are. The main study covers FDIC-supervised US banks, and a smaller one covers Australia.

Each bank's homepage is requested twice from the same US IP a few seconds apart: once with an ordinary browser identity, once with a user agent that openly declares an automated AI agent. Read-only, public pages only (homepage, robots.txt, llms.txt). No login pages, forms or account pages. Design: [PROTOCOL.md](PROTOCOL.md).

## Results, 14 December 2026

Panel: 2,581 FDIC-supervised banks with a website in FDIC BankFind.

- Of the 2,184 banks whose homepage the browser request reached, **264 (12.1%) blocked the request that declared itself an agent**, on the same IP: 13.7% of banks under $1B in assets (239 of 1,750), 6.2% of $1B to $10B (25 of 401), none of 33 above $10B.
- The block is on any non-browser identity: on 12 checked banks a research identity without "AI", and curl, were blocked too; the browser identity always got in.
- 211 of the 264 sit behind Akamai or Cloudflare, both of which say they can verify signed agents (IETF Web Bot Auth).
- 153 of the 264 (58%) run one community-bank website vendor's platform; 153 of that platform's 154 banks block the declared agent.
- 262 more banks challenge or block both requests (non-browser clients); a real browser passed on all 3 hand-checked.
- 19 of 1,865 robots.txt files name any user-directed AI agent.
- A same-day rerun of 50 random banks agreed in 50 of 50.

Files: [runs/2026-12-14/summary.md](runs/2026-12-14/summary.md), [checks.md](runs/2026-12-14/checks.md), [aggregate.csv](runs/2026-12-14/aggregate.csv) (size class x edge x outcome). Pilot and rerun in `runs/`.

## Correction, 29 December 2026

The first version of these results said 263 of 2,191 banks (12.0%). The corrected figure is 264 of 2,184 (12.1%). My script misread the saved pages of 25 banks:

- 15 banks showed both requests a waiting or script check page with a success status. They were counted as letting both in and now count as challenging both.
- 8 banks served both requests their normal homepage with a bot vendor's script on it. They were counted as challenging both and now count as letting both in.
- 1 bank gave the browser its homepage and the declared agent a bare error page with a success status. It now counts as blocking the agent.
- 1 bank showed the declared agent a waiting page, and the browser request had failed. This does not affect the headline.

The corrected counts come from the saved pages. I also requested the bank with the error page three more times on 29 December, and the browser got in and the agent got the error each time. The classifier in `study/run.py` is fixed, `study/reclassify.py` reapplies it to the saved pages, and the summary and aggregate files are regenerated. The pilot and the rerun did not change.

## Australia, 30 December 2026

The same test from an Australian connection on all 74 locally incorporated deposit takers on APRA's register.

- Of the 58 institutions whose homepage the browser request reached, **1 (1.7%, 95% interval 0.3% to 9.1%) stopped the declared agent**. A full repeat the same day gave 2 of 59.
- 13 of 74 stopped both requests. All 13 opened normally in a real browser.
- 2 stopped the browser request but let the declared agent in.
- 2 of 68 robots.txt files name an agent that acts for a user.

Files: [results.md](runs/au-2026-12-30/results.md), [checks.md](runs/au-2026-12-30/checks.md), [counts.json](runs/au-2026-12-30/counts.json), [PROTOCOL-AU.md](PROTOCOL-AU.md).

## What is not published

Banks and the website vendor are not named. Per-bank rows, hostnames, FDIC cert numbers and page snapshots stay with the author, and so does the Australian website list. The panel is public FDIC data and can be rebuilt with `study/build_panel.py`.

## Run it

```
python3 -m venv .venv && .venv/bin/pip install httpx protego socksio
python3 study/build_panel.py
.venv/bin/python study/run.py --out runs/<date> [--proxy] [--limit N]
.venv/bin/python study/analyze.py runs/<date>
# only for a run made before the 29 December 2026 fix, then analyze again:
.venv/bin/python study/reclassify.py runs/<date>
```

## Limits

One run, homepage only. Edge rules on login and API hosts may differ and were not tested. A homepage block does not show how a bank treats agents its own customers authorise. Bot-defence vendors were detected from response headers and cookies, which misses some.

Author: Tejaswi Naidu (Crawlog LLC). Code: Apache 2.0. Results: CC BY 4.0.
