# Agents at the Bank Door: protocol v0.1 (14 Dec 2026)

Question: when an AI agent identifies itself honestly, how do the public websites of FDIC-supervised banks treat it, and can those banks tell a declared agent from a person at all?

Why now: the FDIC's Request for Information on IT exams (RIN 3064-ZA56, comments due 15 Jan 2027) asks which industry standards examiners should use for agentic SI (Q8) and what challenges banks face from outside parties' agentic SI (Q9). The New York DFS RFI on consumer-facing agentic AI (due 16 Feb 2027) asks whether a firm can tell an action by a person from an action by an agent (Q11). No public measurement of US banks on this was found.

## Panel
All active institutions in FDIC BankFind (api.fdic.gov/banks/institutions) with REGAGNT = FDIC and a website: **2,581 of 2,626** (pulled 14 Dec 2026; 4,193 active institutions in total). Census, not a sample. Asset size and state come from the same record, so results can be cut by size: community (under $1B, 2,048 banks), mid ($1B to $10B, 490), large ($10B and over, 43).

## What is fetched (public pages only)
Per bank, from one US exit, with a sticky session so every request for a bank uses the same IP:
1. `/robots.txt`
2. `/llms.txt` (agent readiness signal; presence only)
3. The homepage twice, in random order, 2 to 4 s apart:
   - **Browser arm (B):** a current desktop Chrome user agent and normal browser headers.
   - **Declared agent arm (D):** `AgenticWebCensus/0.1.0 (+https://github.com/frostyhand/agentic-web-census; research; read-only; AI agent test)`. Honest research identity; never a real vendor's agent string.

Nothing else: no online banking hosts, no login, no forms, no search, no follow-up links. Bodies are read up to 64 KB (enough for status, title and challenge markers). If robots.txt disallows `/` for our token, neither homepage arm is fetched and the bank is recorded as "robots: opted out".

## Measures
- **Edge vendor** from response headers and cookies: Cloudflare (cf-ray, __cf_bm), Akamai (_abck, bm_sz, akamai headers), Imperva (incap_ses, x-iinfo), HUMAN/PerimeterX (_px), DataDome, F5, AWS WAF, Sucuri, Fastly. Vendor support for verifying signed agents (IETF Web Bot Auth) is taken from each vendor's own documentation, checked on the day of writing.
- **Per arm outcome:** ok (2xx and no challenge marker), challenge (interstitial or JS challenge page), blocked (401/403/406/429/503 or a block page), error (timeout, TLS, DNS).
- **Key result, "declared agent penalised":** B ok and D challenge or blocked. Its share is the headline: identifying yourself as an agent makes things worse, so agents have a reason to pass as browsers, which is exactly what makes them hard for banks to tell apart.
- **robots.txt:** rules for user-triggered agents (ChatGPT-User, Claude-User, Perplexity-User, Google-Agent, Amazon-Agent) and AI crawlers (GPTBot, ClaudeBot, etc.), and whether `/` is allowed for each. Reuses Agent Terms Watch's classifier.
- **llms.txt** present or not.

## Calibration and checks
- Pilot of 25 banks across asset sizes; hand-check every pilot row against a real browser view.
- Rerun 50 random banks a second time; report agreement.
- A bank counts as "declared agent penalised" only when the browser arm on the same IP was ok.

## Limits (state in every output)
One run, one exit type, homepage only. Edge rules can differ for login and API hosts, which are deliberately not touched. A homepage block does not show what a bank does for its own customers' authorised agents. User-agent strings are only a claim; the point is that the claim is the only identity signal most sites can see today.

## Ethics
Public pages, at most 4 requests per bank, one run. No credentials, no account pages, no attempt to get around a block. Banks are not named in any output. Results are reported in aggregate and by size class. Exit: commercial US residential proxy, with a sticky session per bank so both arms share one IP (pilot and full run).

## Outputs
Public: `runs/<date>/summary.md`, `checks.md`, `aggregate.csv`. Kept local: `data/panel.csv` (rebuild with `study/build_panel.py`), `results.jsonl`, `rows.csv`, snapshots. One-paragraph finding for the FDIC comment (Q8, Q9) and the NYDFS response (Q11).

## Cost
No paid services beyond proxy bandwidth: about 90 KB per bank, 223 MB for the full run.

## Pilot, 14 Dec 2026 (25 banks, stratified, US residential exit)
- Both arms ok: 18. **Declared agent blocked, browser ok on the same IP: 3 (12%)**, all Akamai "Access Denied" pages (1 community, 2 mid). Both arms blocked: 4 (Cloudflare block or JS challenge, and a Fastly-fronted 403), so those edges reject non-browser clients whatever they declare; hand-check in a real browser before counting them.
- robots.txt present on 17 of 25; none names a user-triggered agent (ChatGPT-User, Claude-User, Perplexity-User); 1 disallows AI crawlers (GPTBot, ClaudeBot, CCBot). llms.txt on 2.
- Block pages checked by reading the saved snapshots: all 7 non-ok rows are genuine block or challenge pages.
- Changes for the full run: record the website platform (many community banks share a few web vendors, so blocks may cluster by vendor); keep the 50-bank rerun for agreement.

## Vendor support for verifying signed agents (checked 14 Dec 2026, vendors' own pages)
- Cloudflare: verifies Web Bot Auth for verified bots and signed agents. https://developers.cloudflare.com/bots/reference/bot-verification/web-bot-auth/ and https://developers.cloudflare.com/bots/concepts/bot/signed-agents
- Akamai: says Web Bot Auth "is already supported" in its bot and abuse products (App & API Protector); the edge verifies the signature and customers set allow, challenge or block policy on verified traffic. https://www.akamai.com/blog/security/2025/nov/redefine-trust-web-bot-authentication (blog, not product docs; general availability not confirmed)
- Others (Imperva, HUMAN, DataDome, Fastly, AWS WAF): not checked yet; check before naming any as able or unable.
