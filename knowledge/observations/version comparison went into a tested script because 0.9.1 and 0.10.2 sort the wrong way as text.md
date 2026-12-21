---
genitor: "[[observations]]"
tags: [scripts, testing, prose-as-instructions]
date: 2026-12-20
supports: ["[[ambiguous prose in an LLM-executed skill is a correctness bug]]", "[[graph-patch reports whether its log is current, comparing plugin versions rather than delta ids]]"]
---
Spec D25: "*The script decides, not the model.* `0.9.1` and `0.10.2` sort the wrong way as text, and an
offline check must not read as a pass. Both are tested cases." The skill only reads the exit code of
`check-version.sh`. Its tests run against a fake `curl` on PATH, and a `CHECK_VERSION` override ran them
against two deliberately broken copies, one comparing versions as text and one ignoring a failed download;
both went red ("0.9.1 is behind 0.10.2 (wanted exit 1, got 0)"). The comparison a model would get wrong is
held by code a test can fail.
