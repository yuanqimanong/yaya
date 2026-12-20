"""Bind local checker output and exact grants to files and helper versions."""
from datetime import datetime, timezone
import hashlib
from pathlib import Path
import sys

VERSION = "1.0"


def now():
    return datetime.now(timezone.utc).isoformat()


def digest(data):
    return hashlib.sha256(data).hexdigest()


def content_info(data):
    bom = data.startswith(b"\xef\xbb\xbf")
    try:
        data.decode("utf-8-sig")
        encoding = "utf-8-bom" if bom else "utf-8"
    except UnicodeError:
        encoding = "non-utf-8 (see checker language-specific support)"
    return {"sha256": digest(data), "bytes": len(data), "encoding": encoding,
            "bom": bom, "crlf": data.count(b"\r\n"),
            "lf": data.count(b"\n") - data.count(b"\r\n"),
            "lone_cr": data.count(b"\r") - data.count(b"\r\n")}


def tool_identity(tool):
    tool = Path(tool).resolve()
    names = {tool.name, "check_evidence.py", "runtime_io.py"}
    if tool.name in {"check_comments.py", "check_docstrings.py"}:
        names.add("python_source.py")
    if tool.name == "check_rewrite.py":
        names.update(("prose_scan.py", "prose_quantities.py"))
    hashes = {name: digest((tool.parent / name).read_bytes()) for name in sorted(names)}
    return {"name": tool.name, "version": "sha256:" + hashes[tool.name], "evidence_version": VERSION,
            "sha256": hashes,
            "python": sys.version, "executable": sys.executable}


def bound_check(before, after, tool, operation, options=None, *, max_bytes=None):
    """Run operation(before_bytes, candidate_bytes) on the exact bytes named in the report."""
    started = now()
    evidence = {"started_utc": started, "tool": tool_identity(tool),
                "command": [sys.executable, *sys.argv], "options": options or {},
                "invocation": "CLI or Python API; command records the host process"}
    paths = {"before": Path(before), "candidate": Path(after)}
    def read(path):
        if max_bytes is None:
            return path.read_bytes()
        with path.open("rb") as stream:
            data = stream.read(max_bytes + 1)
        if len(data) > max_bytes:
            raise ValueError(f"Input exceeds {max_bytes} bytes.")
        return data
    try:
        raw = {key: read(path) for key, path in paths.items()}
    except OSError as exc:
        return {"status": "unsupported", "reason": f"Cannot read inputs: {type(exc).__name__}: {exc}",
                "evidence": {**evidence, "finished_utc": now()}}
    evidence.update({key: {"path": str(paths[key].resolve()), **content_info(data)}
                     for key, data in raw.items()})
    result = operation(raw["before"], raw["candidate"])
    try:
        stable = all(read(path) == raw[key] for key, path in paths.items())
    except (OSError, ValueError):
        stable = False
    if not stable:
        result = {"status": "failed", "reason": "Input changed while checking; discard this result.",
                  "superseded_result": result}
    result["evidence"] = {**evidence, "finished_utc": now(), "inputs_stable": stable}
    return result


def exact_grant(grant, before, after, key):
    """Reject broad, stale, malformed, or extra authorization fields."""
    if (not isinstance(grant, dict)
            or set(grant) != {"schema", "before_sha256", "after_sha256", key}
            or type(grant["schema"]) is not int or grant["schema"] != 1
            or grant["before_sha256"] != digest(before)
            or grant["after_sha256"] != digest(after)
            or not isinstance(grant[key], list)):
        raise ValueError("Grant must bind exact BEFORE/AFTER SHA-256 and enumerated differences (schema 1).")
    return grant[key]
