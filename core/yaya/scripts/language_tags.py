"""Canonical language IDs and fallback candidates for the local pack format."""
import re

# CLDR parentLocales entries that differ from plain subtag truncation.
PARENT_LOCALES = {"zh-Hant-MO": "zh-Hant-HK"}


class PackError(ValueError):
    pass


def canonical_tag(value: str) -> str:
    """BCP 47 subset; no registry, extensions, private-use or grandfathered tags."""
    parts = value.split("-")
    if not re.fullmatch(r"[A-Za-z]{2,3}", parts[0]):
        raise PackError("Expected a language tag such as fr, sr-Latn or es-419")
    out = [parts.pop(0).lower()]
    if parts and re.fullmatch(r"[A-Za-z]{4}", parts[0]):
        out.append(parts.pop(0).title())
    if parts and re.fullmatch(r"[A-Za-z]{2}|[0-9]{3}", parts[0]):
        out.append(parts.pop(0).upper())
    seen = set()
    for part in parts:
        if not re.fullmatch(r"[A-Za-z0-9]{5,8}|[0-9][A-Za-z0-9]{3}", part) or part.lower() in seen:
            raise PackError("Unsupported or duplicate BCP 47 subtag")
        seen.add(part.lower())
        out.append(part.lower())
    return "-".join(out)


def pack_id(value: str) -> str:
    if canonical_tag(value) != value:
        raise PackError("Pack IDs must use canonical language-Script-REGION casing")
    return value


def candidates(value: str) -> list[str]:
    parts = canonical_tag(value).split("-")
    result = ["-".join(parts)]
    if parts[0] == "zh" and len(parts) > 1 and parts[1] in {"CN", "SG", "TW", "HK", "MO"}:
        script = "Hans" if parts[1] in {"CN", "SG"} else "Hant"
        parts.insert(1, script)
    while parts:
        tag = "-".join(parts)
        for item in (tag, PARENT_LOCALES.get(tag)):
            if item and item not in result:
                result.append(item)
        parts.pop()
    return result
