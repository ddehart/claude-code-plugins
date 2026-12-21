---
genitor: "[[observations]]"
tags: [plugins, distribution, staleness]
date: 2026-12-20
supports: ["[[graph-patch reports whether its log is current, comparing plugin versions rather than delta ids]]"]
---
The PR said it plainly: "Installs older than 0.11.0 don't have the check, so each needs one manual update
first." At merge, four installs on this machine were on 0.9.1 or 0.10.2 and could not say they were behind.
The remedy for those lives in the distribution channel, not the plugin: the session confirmed in the docs
that auto-update is set per marketplace, found that workstations already had it on and devbox did not,
turned it on in the chezmoi settings template, then updated every install to 0.11.0 (the user-scope one
needed `--scope user`).
