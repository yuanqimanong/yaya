"""Choose editing guidance from trusted selectors and non-executable text shape."""
from __future__ import annotations

import re
from itertools import islice


PROSE = frozenset({"polish", "human"})
_STRUCTURE = re.compile(r"(?m)^[ \t]{0,3}(?:~{3,}|`{3,}|\|?[ \t]*:?-{3,}:?[ \t]*\|[ \t]*:?-{3,})")
_FIGURE = re.compile(r"\d+(?:[.,]\d+)*")
_OBLIGATION = re.compile(
    r"负责|牵头|协同|分工|主管部门|应当|不得|除非|仅限|前提是|有条件的|须经|配合|共同承担"
    r"|\b(?:must|unless|only if|required to|responsible for|subject to|in coordination with)\b",
    re.IGNORECASE,
)


def _at_least(pattern, text, count):
    return len(list(islice(pattern.finditer(text), count))) == count


def review_policy(material: str, *, domain=None, file_count=0) -> tuple[str, str]:
    """Choose depth for a review already requested. Never infer permissions or domain."""
    if file_count > 1:
        return "full", "multiple-files"
    if domain in ("finance", "data"):
        return "full", "quantitative-domain"

    # Count prose and table cells, not numbers or imperatives in code examples.
    from prose_scan import InputError, Unsupported, snapshot
    try:
        scan = snapshot(material)
    except (Unsupported, InputError):
        return "full", "unparsed-structure"
    tables = (item.value for item in scan.spans if item.category == "tables")
    text = "\n".join((scan.masked, *tables))
    if _at_least(_FIGURE, text, 16):
        return "full", "dense-figures"
    if _at_least(_OBLIGATION, text, 3):
        return "full", "obligations"
    return "compact", "standard"


def _complexity(material: str) -> str | None:
    """Shape can request a closer read, never a different task or permission."""
    if len(material.strip()) >= 1000:
        return "long-text"
    if _STRUCTURE.search(material):
        return "structured-text"
    if _at_least(_FIGURE, material, 8):
        return "figures"
    return None


def writing_policy(command, options, material=""):
    """The host owns intent. This helper never opens a selected file or interprets prose."""
    if command not in PROSE | {"style", "prompt", "comment"}:
        return {}
    files = options.get("file") or []
    shape = _complexity(material) if command in PROSE else None
    if command == "style" or options.get("style"):
        mode, reason = "style", "sample" if command == "style" else "style-card"
    elif command in {"comment", "prompt"}:
        mode, reason = "professional", command
    elif shape or files or options.get("domain"):
        mode, reason = "professional", shape or ("file" if files else "domain")
    else:
        mode, reason = "lite", "short-prose"
    # Even a styled rewrite must preserve its document boundaries. Keep short
    # domain messages on a single pass and retain specialized code checks.
    second_pass = command in PROSE and bool(shape or len(files) > 1)
    policy = {
        "mode": mode,
        "mode_reason": reason,
        "document": command in PROSE and bool(shape or files),
        "second_pass": second_pass,
        "language_guidance": "read" if (
            mode == "style" or options.get("lang") or command in {"comment", "prompt"}
        ) else "on-demand",
    }
    if second_pass and mode == "professional":
        policy["review_strategy"], policy["review_reason"] = review_policy(
            material, domain=options.get("domain"), file_count=len(files)
        )
    return policy
