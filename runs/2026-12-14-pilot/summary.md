# Agents at the Bank Door: run 2026-12-14-pilot

Panel: 25 FDIC-supervised banks. Homepage measured in both arms: 25. Skipped by robots.txt opt-out: 0. Fatal errors: 0.

## Outcome pairs (browser arm, declared agent arm)

- ok / ok: 18
- ok / blocked: 3
- challenge / challenge: 2
- blocked / blocked: 2

## Headline

- Browser arm reached the homepage: 21 of 25 (84.0%)
- Of those, **declared agent challenged or blocked on the same IP: 3 of 21 (14.3%)**
- Reverse (agent ok, browser blocked): 0
- Both arms blocked or challenged: 4

## Declared agent penalty by size (of banks where the browser got in)

- community: 1 of 11 (9.1%)
- mid: 2 of 6 (33.3%)
- large: 0 of 4 (0.0%)

## Edge vendor (any arm)

- none detected: 11
- cloudflare: 6 banks; declared agent penalised at 0 of 4 (0.0%)
- akamai: 3 banks; declared agent penalised at 3 of 3 (100.0%)
- fastly: 2 banks; declared agent penalised at 0 of 0
- aws: 1 banks; declared agent penalised at 0 of 1 (0.0%)
- imperva: 1 banks; declared agent penalised at 0 of 1 (0.0%)
- sucuri: 1 banks; declared agent penalised at 0 of 1 (0.0%)

## robots.txt and llms.txt

- robots.txt present: 17 of 25 (68.0%)
- ChatGPT-User: named 0, homepage disallowed 0
- Claude-User: named 0, homepage disallowed 0
- Perplexity-User: named 0, homepage disallowed 0
- Google-Agent: named 0, homepage disallowed 0
- Amazon-Agent: named 0, homepage disallowed 0
- GPTBot: named 1, homepage disallowed 1
- ClaudeBot: named 1, homepage disallowed 1
- PerplexityBot: named 1, homepage disallowed 1
- Google-Extended: named 1, homepage disallowed 1
- CCBot: named 1, homepage disallowed 1
- AI-related comment in robots.txt: 1
- llms.txt present: 2 of 25 (8.0%)
