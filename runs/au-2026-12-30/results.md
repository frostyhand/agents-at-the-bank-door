# Agents at the Australian Bank Door: results, 30 December 2026

Design: [PROTOCOL-AU.md](../../PROTOCOL-AU.md), frozen before the run. Checks: [checks.md](checks.md). Institutions are not named.

**Question.** When an AI agent says what it is, do Australian banks treat it differently from a browser?

**Answer.** Rarely. Of 58 institutions whose homepage the browser request reached, 1 (1.7%, 95% interval 0.3% to 9.1%) stopped the declared agent on the same IP. A full repeat the same day gave 2 of 59 (3.4%, 0.9% to 11.5%). In the US run of 14 December the figure was 264 of 2,184 (12.1%).

## Outcomes, 74 institutions

| Browser request | Declared agent | First run | Repeat |
|---|---|---|---|
| let in | let in | 57 | 57 |
| let in | stopped | 1 | 2 |
| stopped | stopped | 13 | 13 |
| stopped | let in | 2 | 2 |
| connection error | let in | 1 | 0 |

## What it means
- **Declaring itself rarely hurt.** The one institution that stopped the agent in both runs showed it a maintenance page while the browser got the normal site.
- **That block is not about AI.** A research name without "AI", the agent name with browser headers, and plain curl were all stopped there too.
- **13 of 74 (17.6%, 10.6% to 27.8%) stopped both requests.** Their defences judge the client, not the name it gives.
- **2 institutions did the reverse, in both runs and in two further tests.** They stopped the program that posed as Chrome and let the declared agent in.
- **Few state a rule.** 2 of 68 robots.txt files name an agent that acts for a user. 15 of 74 publish an llms.txt file.

## Second panel, 12 other consumer brand and payment sites
10 let both in, 1 stopped both, 1 stopped only the declared agent. That last one also stopped the browser on a recheck, so it is not a clear case.

## Limits
- Homepages only. Login pages, apps, APIs and payments were not tested.
- 1 or 2 cases is a very small number. Read the interval, not only the percentage.
- The Australian panel is every locally incorporated deposit taker; the US panel is small and mid-sized banks for the most part, so the two do not compare like with like.
- One simple client made both requests. A full browser driven by an agent may be treated differently.

Author: Tejaswi Naidu (RankSaga Ltd). Results: CC BY 4.0.
