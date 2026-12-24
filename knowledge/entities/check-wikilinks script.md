---
genitor: "[[entities]]"
tags: [entity, script, knowledge-commons]
---

# check-wikilinks script

`plugins/knowledge-commons/scripts/check-wikilinks.sh <graph-root>`. Lists every wikilink split across a line break, which stops it being
a link. Reads raw text, frontmatter included, and never writes. It does not check that a link's target exists.

Exit 0 clean, 1 findings, 2 couldn't check. Skips code, and the raw archives `.commons.yml` names. Rationale:
`docs/specs/knowledge-commons-wikilink-check.md`. Tests: `test-check-wikilinks.sh`. Other projects reach it
through the `knowledge-commons:check-wikilinks` skill.

- 2026-11-25 — added in 0.10.0 (PR #84).
