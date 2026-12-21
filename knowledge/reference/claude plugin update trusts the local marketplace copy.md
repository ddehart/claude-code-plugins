---
genitor: "[[reference]]"
tags: [claude-code, plugins, marketplace, reference]
---

# claude plugin update trusts the local marketplace copy

`claude plugin update <plugin>@<marketplace>` decides what "latest" means from the local clone of the
marketplace catalog under `~/.claude/plugins/marketplaces/`, not from the marketplace's remote. That
clone is refreshed only on demand. With it left at an old commit, the update reports success on a stale
install:

```
✔ knowledge-commons is already at the latest version (0.9.1).
```

while 0.10.2 was published. Refreshing the catalog first fixes it:

```
claude plugin marketplace update ddehart-plugins
claude plugin update knowledge-commons@ddehart-plugins
```

which then printed "updated from 0.9.1 to 0.10.2 … Restart to apply changes." A running session keeps
the version it loaded until restart.

**Scope.** Run from a project directory with the plugin installed at both user and project scope, the
update moved only that project's install; the user-scope entry stayed at 0.9.1. Passing
`--scope user` (run from `~`) updated it. Plugin READMEs that say "run from this project's directory"
don't cover a user-scope install.

**Auto-update** is set per marketplace, in the `/plugin` Marketplaces tab (or `autoUpdate: true` on the
marketplace's entry in `extraKnownMarketplaces`). Checked against the Claude Code docs, 2026-12-20.

*Tested 2026-12-20 in a scratch `CLAUDE_CONFIG_DIR`, with the catalog clone checked out at the 0.9.1
commit; see [[claude plugin update called a stale install the latest version until the catalog was refreshed]].*
Why `/graph-patch` fetches the published version over HTTPS instead of reading this clone:
[[graph-patch reports whether its log is current, comparing plugin versions rather than delta ids]].
