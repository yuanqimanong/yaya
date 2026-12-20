# Yaya · 牙牙学语

[简体中文](README.md) · [Download v1.3.0](https://github.com/yuanqimanong/yaya/releases/tag/v1.3.0) · [Installation](INSTALL.md) · [Command reference](core/yaya/references/commands.md)

Yaya is a writing and editing skill for AI assistants. Ask it to cut filler, organize a document around a reader's questions, or borrow the rhythm of a writing sample. It checks the revision against the original for numbers, conditions, responsibilities and uncertainty.

> **Draft**　We are currently in the process of rebuilding the search index. We expect this work to be completed by Thursday. During this period, users will continue to have access to search functionality.
>
> **Example edit**　You can still search while we rebuild the index. We expect to finish by Thursday.

The edit puts the reader's question first. “Expect” keeps the date an estimate.

## Install and try it

Send this request in Codex chat to install the core with English and Simplified Chinese.

```text
$skill-installer Install https://github.com/yuanqimanong/yaya/tree/v1.3.0/core/yaya
```

For a manual install, download `yaya-core-1.3.0.zip` and `catalog.json` from the [v1.3.0 release](https://github.com/yuanqimanong/yaya/releases/tag/v1.3.0). Follow the [verification and installation steps](INSTALL.md#2-install-the-core). If you already have Yaya, see [updates and rollback](INSTALL.md#4-update-remove-or-roll-back).

Try this in your next message. The `--` separator marks where the [command options end and the draft begins](docs/usage.md#start).

```text
$yaya human -- We are currently in the process of rebuilding the search index. We expect this work to be completed by Thursday. During this period, users will continue to have access to search functionality.
```

Plain requests work too. Try “Use Yaya to shorten this notice. Keep the estimated finish date and explain what users can still do.”

Your AI assistant edits the text. Yaya needs no additional model account, API key or background service. Local helpers use the Python 3.10+ standard library to plan tasks, scan wording and check files.

## Edit a file

Choose one command and make sure the assistant can access the file.

| Goal | Send in chat |
| --- | --- |
| See issues and reasons | `$yaya review --domain tech --file README.md` |
| Get a revised draft and leave the file unchanged | `$yaya polish --domain tech --file README.md` |
| Edit just the introduction in place | `$yaya polish --domain tech --file README.md --write -- Edit only the introduction. Keep commands and links intact.` |

`--file` selects the input. `--write` requests an edit in place. Before a batch edit, Yaya keeps a copy of the current files, including uncommitted changes. See [file handling and permissions](docs/usage.md#files) in Chinese.

## Pick a task

| Goal | Command | What you get |
| --- | --- | --- |
| Cut filler | [`human`](docs/usage.md#human) | Tighter prose with less repetition. Use [`--focus direct`](core/yaya/references/humanize.md) for unnecessary rebuttals and qualifications |
| Polish a draft | [`polish`](docs/usage.md#polish) | Wording and structure tailored to the audience, tone and subject |
| Review without editing | [`review`](docs/usage.md#review) | Specific passages, the issues they raise and suggested changes |
| Check claims | [`verify`](docs/usage.md#verify) | Evidence from code or named sources, with unresolved claims identified |
| Edit code comments | [`comment`](docs/usage.md#comment) | Ordinary comments checked against nearby code. Select docstrings explicitly |
| Improve a prompt | [`prompt`](docs/usage.md#prompt) | Clearer wording or a change to the style of answers the prompt requests |
| Learn from a sample | [`style`](docs/usage.md#style) | A reusable style card that you can revise and save as a new version |
| Assess authorship | [`origin`](docs/usage.md#origin) | A read-only review of the text, its history and the limits of the evidence |
| Scan wording | [`scan`](docs/usage.md#scan) | Local rule matches and their locations for review |
| Compare drafts | [`check`](docs/usage.md#check) | Differences in protected content or changes outside Python comment boundaries |
| Check installation | [`doctor`](docs/usage.md#doctor) | A report on local files, syntax and resources |

Use `$yaya --help` to list commands or `$yaya help origin` for one task. Help and the [full manual](docs/usage.md) are in Chinese. See the [English reference](core/yaya/references/commands.md) for options. Each command selects one task. To combine tasks, ask “Use Yaya to check the deployment guide against config.py, then polish the passages you could verify.”

### Reuse a team's writing style

Extract a style card from a sample and apply it to another draft. When you have feedback, use `--base` to revise the card. Replace the example paths with your own and choose a new file for `--save`.

```text
$yaya style --file sample.md --save team-style.md
$yaya polish --style team-style.md --file draft.md
$yaya style --base team-style.md --file feedback.md --save team-style-v2.md
```

The card describes sentence length, rhythm and narrative choices. Facts, opinions and experiences come from the target material. To keep your own voice, just ask.

### Can Yaya tell whether AI wrote something?

```text
$yaya origin --file article.md --file revision-history.md -- The first file is the article. The second is its revision history.
```

If you only have the article, omit the second file and the explanation. Text alone usually leaves authorship unclear. Drafts, revision histories and generation records can help distinguish human writing, AI proofreading and AI generation. Yaya assesses authorship only on request. It explains whether the evidence **leans AI-generated**, **leans human-written** or **is inconclusive**. It gives no AI percentage. A phrase flagged by `scan` cannot establish authorship. See [authorship guidance](core/yaya/references/authorship.md).

## How Yaya chooses review depth

| Automatic mode | When it applies | What it does |
| --- | --- | --- |
| Lite | Messages, notices and short updates | Trims filler while keeping conditions and consequences clear |
| Professional | Files, specialist writing, complex prose, code comments and prompts | Loads task guidance and chooses a compact or full review for prose that needs a second pass |
| Style | Learning from samples or applying a style card | Transfers writing habits while preserving the target's facts and document constraints |

Both reviews compare the complete source and draft. A **compact review** checks facts, figures and whether readers can follow the steps. A **full review** also traces responsibilities, prerequisites, exceptions and comparisons across sections. It applies to multiple files, financial or data analysis, documents with many numbers and overlapping responsibilities. See the [review criteria](core/yaya/references/documents.md). The [selection rules](docs/usage.md#modes) and [five-article evaluation](tests/evals/professional-1.3.0-final.md) are in Chinese.

## Domains and languages

Choose the audience, tone, language and domain independently. All five [domain guides](core/yaya/references/domains.md) are experimental.

| Domain | Examples | What Yaya checks |
| --- | --- | --- |
| `tech` | READMEs, APIs, runbooks | Prerequisites, interfaces, defaults and actual configuration |
| `finance` | Earnings reports, operating metrics | Currency, reporting period, comparisons, forecasts and risk |
| `data` | Surveys, experiments, analysis | Samples, denominators, time windows, association and causation |
| `academic` | Abstracts, methods, literature reviews | Study design, attribution, evidence strength and limitations |
| `business` | Emails, proposals, customer notices | Owners, approvals, prices and delivery commitments |

```text
$yaya domains
$yaya domains finance
$yaya polish --domain finance --audience "general readers" --tone concise --file report.md
```

The core includes Simplified Chinese `zh-Hans` and English `en`. Local `scan` rules cover these two languages. [Install additional language packs](INSTALL.md#3-add-a-requested-language) as needed.

| Language | ID | Language | ID |
| --- | --- | --- | --- |
| Traditional Chinese (Taiwan) | `zh-Hant-TW` | Spanish | `es` |
| Traditional Chinese (Hong Kong) | `zh-Hant-HK` | Brazilian Portuguese | `pt-BR` |
| Japanese | `ja` | Russian | `ru` |
| Korean | `ko` | Arabic (right to left) | `ar` |
| French | `fr` | | |

All language packs offer experimental guidance. Taiwan and Hong Kong have separate packs for local vocabulary and usage. Neither substitutes for the other. `zh-MO` uses the Hong Kong pack.

## Local tools and development

`$yaya` and `yaya` are chat commands. Installation adds nothing to your shell's PATH. From the repository root, run these commands to see help, run the tests and build release files.

```text
python core/yaya/scripts/yaya.py --help
python -m unittest discover -s tests -v
python scripts/build_release.py
```

The build writes to `dist/`. From an installed `yaya/` directory, use `python scripts/yaya.py --help`. Editing commands in the terminal print a task plan for the assistant to carry out. Mechanical checks flag differences. Read the result for meaning and flow before delivery.

The [writing evaluations](tests/README.md) include 24 core cases and 8 extended cases. Unit tests run without calling a model to grade the writing.

[Workflows](docs/workflows.md) · [Local tools](docs/local-tools.md) · [Design](docs/design.md) · [Language pack format](docs/language-pack-spec.md) · [Contributing](CONTRIBUTING.md) · [Changelog](CHANGELOG.md) · [MIT License](LICENSE)
