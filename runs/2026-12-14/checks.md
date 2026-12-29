# Checks for run 2026-12-14

- Rerun of 50 random measured banks, same day: outcome pairs agree 50 of 50; penalised flag 7 and 7.
- Identity test on 12 penalised banks (8 Akamai, 4 AWS): an honest research user agent without "AI" and plain curl were also blocked (403) on all 12; the browser identity got 200 on all 12. The block is on any non-browser identity, not on the word "AI".
- Real-browser check of 3 random "both blocked" banks (Cloudflare challenge): all 3 loaded normally in a real browser. Those edges stop non-browser clients, not people.
- Platform: 154 banks load assets from one community-bank website vendor's domain; 153 of them (99%) penalise the declared agent, which is 153 of all 264 penalised banks (58%). Vendor not named in outputs.
- Edges of the 264 penalised banks: Akamai 207, Cloudflare 4, AWS only 32, Sucuri 1, none detected 20.
- robots.txt: of 1,865 files, 19 name any user-directed agent (ChatGPT-User etc.), 86 name any AI token; 11 disallow the homepage for a user-directed agent. 6 banks disallow our research token and were skipped.
- Correction, 29 December 2026: every saved page was reclassified after a classifier fix. 25 banks changed, and the headline moved from 263 of 2,191 to 264 of 2,184. Details in the README.
