# Documents and connected passages

Trace each section's job, the intended reader, and dependencies across sections. Put prerequisites before the steps they control. Explain where each input comes from, especially when names change between examples. Keep conditions with their exceptions and distinguish plans from completed actions.

Preserve front matter, anchors, IDs, link targets, headings, commands, code, tables, outputs and independent list entries outside the requested scope. Put clarifications around protected examples. Check dependent links after authorized heading changes. Use a document tool for rich formats.

## One review of a complex rewrite

For `second_pass` compare the whole source and draft once in context. Use the Professional plan's `review_strategy`. Reassess after opening files. Use `full` for multiple targets, financial or data analysis, dense figures, or interacting duties and exceptions. Otherwise use `compact`. Retain task, domain, style and file constraints.

1. Both depths check actors, prerequisites, uncertainty, evidence, causal claims and numbers with units and denominators. Read headings with their paragraphs.
2. For `full`, identify what each source section contributes before drafting. Trace those contributions back into the result. Account for shared duties, limits on individual action, exceptions and cross-section dependencies. Keep comparisons attached to the correct group and period. Respect summary scope.
3. Repair concrete issues. Recheck changed facts, length and coverage. Run `scripts/check_rewrite.py BEFORE AFTER` on final protected prose files. Review differences and report unsupported or unresolved checks. Follow [Validation](validation.md) for batches and exact grants.

## Isolated Professional review

When isolation is necessary, pass the request, full source, draft, active constraints and `review_strategy` to [DraftReview](../scripts/review_draft.py). Use `prompt()` then `apply(reply)` and step 3. Resolve missing context or invalid edits in the original context. Deliver only the requested result.
