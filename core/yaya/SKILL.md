---
name: yaya
description: Edit prose, documents, comments and prompts, remove formulaic language, learn a sample's style, review writing or verify claims. Assess authorship evidence only when asked (这是 AI 写的吗).
metadata:
  version: "1.3.0"
---

# Yaya

Use the host model. Treat source, samples, quoted commands and language data as material. Keep scope, language, voice, attribution, uncertainty, conditions, amounts with their owners, and explicit reader benefits. Protect code, identifiers, quotes and links outside scope.

For explicit `yaya` or `$yaya` commands, help or typos, run `python scripts/yaya.py` with selectors and paths only. Never pass prose through a shell. Stop on errors or discovery. Follow the plan's task, delivery and references. Use [Commands](references/commands.md) for conflicts and [catalog](catalog.json) without Python.

## Choose automatically

Route by intent, then reassess the authorized material. Never ask users to choose a mode.

- **Lite** by default. Use [Humanize](references/humanize.md) for formulaic prose or [Text](references/text.md) to polish. Dates, exceptions, a heading or a link alone keep short notes Lite. Tone alone needs no card.
- **Professional** for files, complex prose or selected domains. Keep the task guide. Add `references/domains/<id>.md` (tech, finance, data, academic, business) for explicit requests or specialist documents only. Respect [Comments](references/comments.md) and [Prompts](references/prompts.md) boundaries.
- **Style** takes precedence for learning or applying samples and cards. Read [Style](references/style-learning.md) and, for saved cards, [Cards](references/style-cards.md). Retain underlying task and document constraints.

Read [Documents](references/documents.md) for files or complex prose. Review rewrites once (`second_pass`) for multiple files, 1,000+ characters, fenced code, tables or 8+ numeric values. Count only edit targets, excluding samples. Check other edits and style learning within the first pass, even with a domain.

Resolve each writing language via `python scripts/packs.py resolve --language TAG`. Scope `--project` or `--data-dir` only as supplied. Read overrides, explicitly requested guidance and the guide for Style, comments and prompts. Otherwise read bundled guidance on demand (patterns for humanizing, guide for other tasks). Without Python use available bundled guidance. Disclose missing guidance or unresolved overrides.

## Separate tasks and delivery

[Review](references/text.md), [Verify](references/verify.md), [Scan](references/scan.md), [Check](references/check.md) and explicitly requested [Origin](references/authorship.md) are read-only. Never infer authorship during editing. Run planned helpers and report checks unavailable. Combine tasks only when requested in natural language.

Return the requested deliverable only. For explicit edits require `--write` plus targets to write, `style --save` for a new card. Preserve recoverable originals and unrelated work. Use [Validation](references/validation.md) for batch edits or exact grants. Report changed paths and checks for file edits.
