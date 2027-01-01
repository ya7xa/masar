# Risk list

| # | Risk | Likelihood | Impact | Mitigation | Owner |
|---|---|---|---|---|---|
| 1 | A published fact is wrong or out of date | High | High | Sources + dates on everything; 90-day stale queue; second-person review; "still being verified" labels | Content lead |
| 2 | Users think Masar is a government site | Medium | High | Banner and footer disclaimer; no official marks; legal check of name | Owner |
| 3 | Official APIs (Theqa, Oman Business Platform, Riyada) unavailable to a private platform | High | Medium | Product works without integrations; interfaces + mocks; access requests listed in ADR 0008 | Owner |
| 4 | PDPL obligations (permits, transfers, automated decisions) misread | Medium | High | Questions for an Omani lawyer before launch; minimal data; no account needed | Owner + counsel |
| 5 | Single server fails | Medium | High | Backups with 15-minute RPO, restore drill, failover runbook | Ops |
| 6 | Arabic quality feels translated | Medium | Medium | Arabic-first writing; native proofreading gate in Phase 5 | Content lead |
| 7 | Funding matcher overpromises | Low | High | Outcomes never exceed "possible" when criteria are unverified; provider named as decision-maker | Product |
| 8 | Seed content drafted without human review | Certain today | High | Marked `seed:build-team`; must be reviewed before launch | Content lead |
