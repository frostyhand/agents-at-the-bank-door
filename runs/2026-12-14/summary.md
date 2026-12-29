# Agents at the Bank Door: run 2026-12-14

Panel: 2581 FDIC-supervised banks. Homepage measured in both arms: 2575. Skipped by robots.txt opt-out: 6. Fatal errors: 0.

## Outcome pairs (browser arm, declared agent arm)

- ok / ok: 1914
- ok / blocked: 263
- challenge / challenge: 235
- error / error: 69
- blocked / blocked: 27
- error / blocked: 24
- error / ok: 14
- blocked / ok: 10
- ok / error: 6
- error_status / blocked: 6
- challenge / ok: 4
- ok / challenge: 1
- error / error_status: 1
- error / challenge: 1

## Headline

- Browser arm reached the homepage: 2184 of 2575 (84.8%)
- Of those, **declared agent challenged or blocked on the same IP: 264 of 2184 (12.1%)**
- Reverse (agent ok, browser blocked): 14
- Both arms blocked or challenged: 262

## Declared agent penalty by size (of banks where the browser got in)

- community: 239 of 1750 (13.7%)
- mid: 25 of 401 (6.2%)
- large: 0 of 33 (0.0%)

## Edge vendor (any arm)

- none detected: 1036
- cloudflare: 1011 banks; declared agent penalised at 4 of 778 (0.5%)
- akamai: 302 banks; declared agent penalised at 207 of 301 (68.8%)
- sucuri: 79 banks; declared agent penalised at 1 of 76 (1.3%)
- aws: 64 banks; declared agent penalised at 32 of 64 (50.0%)
- fastly: 60 banks; declared agent penalised at 0 of 35 (0.0%)
- azure_fd: 29 banks; declared agent penalised at 0 of 29 (0.0%)
- imperva: 13 banks; declared agent penalised at 0 of 11 (0.0%)
- f5: 1 banks; declared agent penalised at 1 of 1 (100.0%)

## robots.txt and llms.txt

- robots.txt present: 1865 of 2581 (72.3%)
- ChatGPT-User: named 19, homepage disallowed 11
- Claude-User: named 6, homepage disallowed 9
- Perplexity-User: named 5, homepage disallowed 8
- Google-Agent: named 2, homepage disallowed 8
- Amazon-Agent: named 0, homepage disallowed 6
- GPTBot: named 78, homepage disallowed 43
- ClaudeBot: named 75, homepage disallowed 41
- PerplexityBot: named 23, homepage disallowed 11
- Google-Extended: named 71, homepage disallowed 38
- CCBot: named 70, homepage disallowed 44
- AI-related comment in robots.txt: 64
- llms.txt present: 213 of 2581 (8.3%)
