---
genitor: "[[observations]]"
tags: [plugins, marketplace, execution]
date: 2026-12-20
supports: ["[[graph-patch reports whether its log is current, comparing plugin versions rather than delta ids]]", "[[an index omission silently disables the check that reads it]]", "[[execution against real data catches what authoring and review miss]]"]
---
Before choosing where `check-version.sh` should get the published version, the session reproduced a stale
install in a scratch `CLAUDE_CONFIG_DIR`: the real marketplace added from GitHub, its local clone checked
out at the 0.9.1 commit, the plugin installed. `claude plugin update` answered "already at the latest
version (0.9.1)" and exited 0 while 0.10.2 was published; after `claude plugin marketplace update` the same
command moved it to 0.10.2. That one run decided two things: the script fetches the published
`plugin.json` over HTTPS instead of reading the local clone, and every update instruction gives two
commands, the catalog refresh first. A reviewer later found the repo's root README still gave only one.
Facts in [[claude plugin update trusts the local marketplace copy]].
