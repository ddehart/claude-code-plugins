---
genitor: "[[patterns]]"
tags: [verification, testing, generator]
---

# execution against real data catches what authoring and review miss

The most reliable way to find a just-authored mechanism's defects is to run it end-to-end against
representative real input — not to review the design, and not to run it against a toy stub. Textual review
by the author reliably misses what first execution exposes immediately. A corollary for guards: a check
that has only ever been observed passing a happy path proves nothing, because it may be structurally
incapable of failing; verify a guard by feeding it a planted failure it must catch. The
"guard-reports-success-it-never-earned" defect recurred four times inside a single run and was escaped
only by testing against a known-bad input.

*Five witnesses (2026-07-15, 2026-07-28, 2026-11-06 → 11-08, 2026-11-08 → 11-11, 2026-12-20). Open.*

## evidence
- [[a real transcript surfaced three defects a design review had missed]]
- [[the guard-reports-success-it-never-earned failure recurred four times in one run]]
- [[seven releases in one day were each driven by a real defect from actual use]]
- [[a planner cold read caught omissions but not a referent that misbinds only at execution]]
- [[a PR described its matching as strict before probe inputs found ten defects]]
- [[the old skill version failed the new checks as a negative control must]]
- [[a test run got past a PATH stub and the rest named the stub]]
- [[a scratch project's permission allowlist was ignored until the folder was trusted]]
- [[the first graduation walk followed decisions the shipped procedure did not state yet]]
- [[the successor delta's restated cadence test required a bracket the original never did]]
- [[drafting all thirteen graphs before applying any left the defective delta unstamped and fixable in place]]
- [[a repaired pre-commit guard blocked the next run, and the workaround was another channel around it]]
- [[claude plugin update called a stale install the latest version until the catalog was refreshed]]
- [[the security review, not the code review or the author's mutations, found the locale bug that read a malformed version as current]]

## related
- [[added complexity generates its own defect supply]]
- [[break the self-review chain with a different agent]]
