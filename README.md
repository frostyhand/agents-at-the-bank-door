# Agents at the Bank Door

How the public websites of FDIC-supervised US banks treat AI agents that say what they are.

Each bank's homepage is requested twice from the same US IP a few seconds apart: once with an ordinary browser identity, once with a user agent that openly declares an automated AI agent. Read-only, public pages only (homepage, robots.txt, llms.txt). No login pages, forms or account pages. Design: [PROTOCOL.md](PROTOCOL.md).

## Results, 14 December 2026

Panel: 2,581 FDIC-supervised banks with a website in FDIC BankFind.

- Of the 2,191 banks whose homepage the browser request reached, **263 (12.0%) blocked the request that declared itself an agent**, on the same IP: 13.5% of banks under $1B in assets (238 of 1,757), 6.2% of $1B to $10B (25 of 401), none of 33 above $10B.
- The block is on any non-browser identity: on 12 checked banks a research identity without "AI", and curl, were blocked too; the browser identity always got in.
- 210 of the 263 sit behind Akamai or Cloudflare, both of which say they can verify signed agents (IETF Web Bot Auth).
- 153 of the 263 (58%) run one community-bank website vendor's platform; 153 of that platform's 154 banks block the declared agent.
- 255 more banks challenge both requests (non-browser clients); a real browser passed on all 3 hand-checked.
- 19 of 1,865 robots.txt files name any user-directed AI agent.
- A same-day rerun of 50 random banks agreed in 50 of 50.

Files: [runs/2026-12-14/summary.md](runs/2026-12-14/summary.md), [checks.md](runs/2026-12-14/checks.md), [aggregate.csv](runs/2026-12-14/aggregate.csv) (size class x edge x outcome). Pilot and rerun in `runs/`.

## What is not published

Banks and the website vendor are not named. Per-bank rows, hostnames, FDIC cert numbers and page snapshots stay with the author. The panel is public FDIC data and can be rebuilt with `study/build_panel.py`.

## Run it

```
python3 -m venv .venv && .venv/bin/pip install httpx protego socksio
python3 study/build_panel.py
.venv/bin/python study/run.py --out runs/<date> [--proxy] [--limit N]
.venv/bin/python study/analyze.py runs/<date>
```

## Limits

One run, homepage only. Edge rules on login and API hosts may differ and were not tested. A homepage block does not show how a bank treats agents its own customers authorise. Bot-defence vendors were detected from response headers and cookies, which misses some.

Author: Tejaswi Naidu (Crawlog LLC). Code: Apache 2.0. Results: CC BY 4.0.
