# Changelog

This file follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and
Yaya uses [Semantic Versioning](https://semver.org/).

## [1.3.0](https://github.com/yuanqimanong/yaya/releases/tag/v1.3.0) — 2026-12-20

First public release. This version includes the changes tested in local builds
1.0.0 through 1.2.0.

### Editing and review

- Choose full or compact Professional review based on targets, domain and the source. Report the reason in the plan.
- Check openings, headings and instructions from the reader's perspective. Restore missing context in the requested voice and keep sound passages intact.
- Trace obligations, exceptions and data comparisons in full review. Both depths preserve the existing delivery and validation rules.
- Reuse the source and instructions during Professional review. Isolated reviewers can return only exact changes. Keep final checks and file permissions separate.
- Route editing requests to Lite, Professional or Style. Keep read-only tasks separate.
- Load language and task guidance selectively and review complex prose once before delivery.
- Clarify ambiguous comparisons after removing filler. Keep protected examples and their surrounding instructions consistent.
- Preserve explicit benefits in short edits, consolidate business approvals
  and distinguish routine financial updates from corrections. Style transfer
  now checks the example's cadence and paragraph structure.
- Load document and saved-card guidance on demand. Explain changes between
  prose quantities and inline code without suppressing strict checks.

### Validation and testing

- Compare the final build with 1.1.0 in a [two-round blind review](tests/evals/professional-1.3.0-final.md).
  The [earlier comparison](tests/evals/professional-1.3.0.md) covers the initial candidate, two earlier builds and direct editing.
- Add a separate eight-case writing suite with long document excerpts,
  multi-paragraph dependencies and bilingual style transfer.
- Fixed first-line Markdown protections with UTF-8 BOM, overlapping inline
  content and quantity checks with extra protected literals.
- Bound checkers to captured input bytes. Batch evidence accepts repeated
  mechanical targets and revalidates all snapshots at summary time.
- Fixed leading `--json` routing, duplicate flags and conflicting file roles.
  A `style --base` revision preserves the previous card.
- Validate the extracted core before writing release assets. Added 24 offline
  editorial regression cases with a separate human rating workflow.

### Core and language packs

- Ten task commands (`human`, `polish`, `review`, `verify`, `comment`, `prompt`,
  `style`, `origin`, `scan`, `check`) plus `help`, `domains` and `doctor`. One
  catalog defines each command's scope, options and help; unknown commands,
  domains or incompatible options fail instead of widening the task.
- Five experimental domain profiles: `tech`, `finance`, `data`, `academic` and
  `business`.
- Bundled Simplified Chinese (`zh-Hans`) and English (`en`) packs. Optional
  packs for Traditional Chinese in Taiwan (`zh-Hant-TW`) and Hong Kong
  (`zh-Hant-HK`), Japanese, Korean, French, Spanish, Brazilian Portuguese,
  Russian and Arabic. Every pack is experimental.
- Language-pack format 1 for core major 1, with checksum-verified installation,
  backups and rollback. `zh-MO` falls back to the Hong Kong pack.
- Standard-library Python helpers for task planning, wording scans, mechanical
  rewrite checks, comment and docstring boundaries, edit evidence, installation
  diagnostics and reproducible release builds.
