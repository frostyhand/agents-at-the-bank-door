# Agents at the Bank Door, Australian edition: protocol v1.0 (frozen 30 Dec 2026, before the full run)

Same design as the US run of 14 December 2026 ([PROTOCOL.md](PROTOCOL.md)), so the two can be read side by side.

**Question.** When an AI agent says what it is, do the public websites of Australian banks treat it differently from a browser?

## Panel
- **Main panel (74):** every locally incorporated authorised deposit-taking institution on APRA's register, updated 21 December 2026: 65 Australian-owned and 9 foreign subsidiaries. This includes banks, mutual banks and credit unions. One website each.
- **Left out by rule:** branches of foreign banks, which mostly serve companies and use global sites.
- **Second panel (12), reported separately:** other live consumer brand sites named on the register, plus the 2 licensed purchased payment facility providers. Of 17 looked up, 4 redirect to a main panel site and 1 has no live site.
- **Website check, before the run:** a site was accepted when the page showed the legal name or the institution's own name with its business number, on the register's trading name. Sites that stopped the check were opened in a real browser. This took a few extra homepage requests per institution on 30 December.
- 2 of the 74 have only a global parent site and are marked `group`. 3 of the 74 sell services to other firms and not to the public.

## What is fetched
As in the US run, from an Australian residential connection, one IP per institution: `/robots.txt`, `/llms.txt`, then the homepage twice in random order, 2 to 4 seconds apart.
- **Browser request:** desktop Chrome user agent and headers, `en-AU`.
- **Declared agent request:** `AgenticWebCensus/0.1.0 (+https://github.com/frostyhand/agentic-web-census; research; read-only; AI agent test)`.

No login pages, forms or account pages. If robots.txt disallows `/` for the declared name, no homepage is fetched.

## Measures, fixed now
- **Headline:** of institutions whose homepage the browser request reached, the share where the declared agent was challenged or blocked on the same IP, with a 95% Wilson interval.
- Also: institutions that stop both requests, the reverse case, robots.txt files that name an agent acting for a user, llms.txt.
- The result is reported whatever it is, including zero.

## Checks, fixed now
- Page classifier: the corrected version of 29 December (`study/run.py`).
- Rerun the whole main panel on new IPs.
- Read by hand the saved page of every institution not let in on both requests, and every very small "let in" page.
- On every penalised institution: same IP, five identities (browser, declared agent, a research name without "AI", agent name with browser headers, plain curl).
- Open a sample of sites that stop both requests in a real browser.

## Disclosure
Institutions and vendors are not named in any output. Only counts are published.

Author: Tejaswi Naidu (RankSaga Ltd). Code: Apache 2.0. Results: CC BY 4.0.

Wording note: two mentions of another, unpublished edition were removed for publication. The panel, measures and checks are as frozen.
