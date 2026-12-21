---
genitor: "[[patterns]]"
tags: [prose-as-code, skills, precision]
---

# ambiguous prose in an LLM-executed skill is a correctness bug

A skill is prose executed by an LLM, so a sentence that can be misread is a defect on par with a code bug —
even in a change that touches "no executable code." A pronoun that binds to the wrong noun, or a soft
"if applicable" condition, will be executed wrong by some fraction of sessions and can break the very
structure the design rests on. Write for the misreading: when a field is required by the target, instruct
an explicit check rather than a conditional; when a reference could bind two ways, disambiguate it. Two
independent promotion runs disagreeing on whether to add a date is the drift a firmer sentence prevents.

*Three witnesses (2026-07-15, 2026-11-06, 2026-12-20). Open.*

## evidence
- [[a soft if-applicable instruction produced two promotion runs that disagreed]]
- [[the deep-review count was untestable until it moved from prose into a script]]
- [[version comparison went into a tested script because 0.9.1 and 0.10.2 sort the wrong way as text]]

## related
- [[a generator reproduces its template's flaws]]
- [[the generated process skill]]
