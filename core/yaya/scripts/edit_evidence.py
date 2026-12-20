#!/usr/bin/env python3
"""Content-bound check evidence and task-start snapshots (standard library only)."""

from __future__ import annotations

import argparse
import json
from pathlib import Path, PurePosixPath
import re
import subprocess
import sys
import uuid

from check_evidence import bound_check, content_info, digest, now, tool_identity
from runtime_io import is_link, loads_unique, strict_json, write_json

KINDS = ("comments", "docstrings", "prose", "manual")


def safe_file(root, relative):
    relative_path = PurePosixPath(relative)
    if (not relative or "\\" in relative or ":" in relative or relative_path.is_absolute()
            or any(part in {"", ".", ".."} for part in relative.split("/"))):
        raise ValueError("Use a safe root-relative file path with forward slashes.")
    path = root / relative
    for part in (path, *path.parents):
        if part == root.parent:
            break
        if is_link(part):
            raise ValueError("Linked paths are not supported for snapshots.")
    if not path.resolve().is_relative_to(root.resolve()):
        raise ValueError("Path escaped the task root.")
    return path


def target(value):
    if not isinstance(value, str) or ":" not in value:
        raise ValueError("Target syntax: relative/path:comments|docstrings|prose|manual")
    name, kind = value.rsplit(":", 1)
    if not name or kind not in KINDS:
        raise ValueError("Target syntax: relative/path:comments|docstrings|prose|manual")
    return {"path": name, "kind": kind}


def start(root, out, targets):
    started = now()
    root, out = Path(root).resolve(), Path(out).resolve()
    parsed = [target(item) for item in targets]
    if not parsed or len({(x["path"], x["kind"]) for x in parsed}) != len(parsed):
        raise ValueError("Plan unique nonempty targets before editing.")
    names = dict.fromkeys(item["path"] for item in parsed)
    content = {name: safe_file(root, name).read_bytes() for name in names}
    git_error = None
    def git(*args):
        nonlocal git_error
        if git_error:
            return None
        try:
            process = subprocess.run(["git", "-C", str(root), *args], capture_output=True, check=False, timeout=10)
        except (OSError, subprocess.TimeoutExpired) as exc:
            git_error = f"Git metadata unavailable: {type(exc).__name__}; selected-file snapshots remain available."
            return None
        return process.stdout if process.returncode == 0 else None
    head, status = git("rev-parse", "HEAD"), git("status", "--porcelain=v1")
    baseline = {"head": head.decode().strip() if head else None,
                "status": status.decode("utf-8", errors="replace") if status is not None else None}
    if out.exists() or any(out == safe_file(root, name) for name in content):
        raise ValueError("Use a new snapshot directory outside the selected files.")
    out.mkdir(parents=True, exist_ok=False)
    files = {}
    for name, data in content.items():
        path = out / "before" / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
        files[name] = content_info(data)
    for label, args in (("unstaged", ("diff", "--binary")), ("staged", ("diff", "--cached", "--binary"))):
        patch = git(*args)
        if patch is not None:
            (out / f"git-{label}.patch").write_bytes(patch)
            baseline[label + "_sha256"] = digest(patch)
    baseline["error"] = git_error
    if any(safe_file(root, name).read_bytes() != data for name, data in content.items()):
        raise ValueError("A selected file changed while snapshotting; keep this partial snapshot and start a fresh task.")
    manifest = {"schema": 1, "started_utc": started, "snapshot_finished_utc": now(), "root": str(root), "files": files,
                "targets": parsed, "git_baseline": baseline,
                "scope": "Selected existing files only; no reset, checkout, or business-code changes."}
    write_json(out / "manifest.json", manifest)
    return manifest


def load_task(directory, *, verify_snapshots=True):
    directory = Path(directory).resolve()
    raw_manifest = (directory / "manifest.json").read_bytes()
    manifest = loads_unique(raw_manifest.decode("utf-8-sig"))
    if (not isinstance(manifest, dict) or type(manifest.get("schema")) is not int or manifest["schema"] != 1
            or not isinstance(manifest.get("root"), str) or not Path(manifest["root"]).is_absolute()
            or not isinstance(manifest.get("files"), dict) or not manifest["files"]
            or not isinstance(manifest.get("targets"), list) or not manifest["targets"]):
        raise ValueError("Invalid task manifest: expected schema 1, absolute root and nonempty files/targets.")
    selected = set()
    for item in manifest["targets"]:
        if (not isinstance(item, dict) or set(item) != {"path", "kind"}
                or not isinstance(item["path"], str) or not isinstance(item["kind"], str)
                or item["kind"] not in KINDS or item["path"] not in manifest["files"]):
            raise ValueError("Invalid task target or missing snapshot file.")
        key = (item["path"], item["kind"])
        if key in selected:
            raise ValueError("Duplicate task target.")
        selected.add(key)
    if {path for path, _ in selected} != set(manifest["files"]):
        raise ValueError("Snapshot files and task targets disagree.")
    for name, info in manifest["files"].items():
        if (not isinstance(info, dict) or not isinstance(info.get("sha256"), str)
                or not re.fullmatch(r"[0-9a-f]{64}", info["sha256"])
                or type(info.get("bytes")) is not int or info["bytes"] < 0):
            raise ValueError("Invalid snapshot file metadata.")
        if verify_snapshots:
            raw = safe_file(directory / "before", name).read_bytes()
            if digest(raw) != info["sha256"] or len(raw) != info["bytes"]:
                raise ValueError("Task-start snapshot changed.")
    return directory, manifest, digest(raw_manifest)


def record(directory, selected, grant=None, disposition=None, note=None):
    return record_many(directory, [selected], grant, disposition, note)[0]


def record_many(directory, selections, grant=None, disposition=None, note=None):
    """Plan all checks before appending any records. Grants and notes cover one target."""
    items = [target(selection) for selection in selections]
    if not items or len({(item["path"], item["kind"]) for item in items}) != len(items):
        raise ValueError("Select one or more unique targets.")
    if len(items) > 1 and (any(value is not None for value in (grant, disposition, note))
                           or any(item["kind"] == "manual" for item in items)):
        raise ValueError("Use a single target for grants, notes and manual checks.")
    if disposition is not None and grant is not None:
        raise ValueError("Choose a checker grant or a manual disposition, not both.")
    if disposition is None and note is not None:
        raise ValueError("A note requires a manual disposition.")
    directory, manifest, manifest_hash = load_task(directory, verify_snapshots=False)
    planned = {(item["path"], item["kind"]) for item in manifest["targets"]}
    if any((item["path"], item["kind"]) not in planned for item in items):
        raise ValueError("Target was not planned in the task-start manifest.")
    records_dir = directory / "records"
    seq = sum(1 for _ in records_dir.glob("*.json"))
    entries = []
    for index, item in enumerate(items, seq):
        result = _run_check(directory, manifest, item, grant, disposition, note)
        # Use the checker's bound bytes. A separate pre-read could disagree with them.
        info = manifest["files"][item["path"]]
        bound = result.get("evidence", {}).get("before")
        if bound is None:
            # A missing candidate still needs a record if its snapshot is intact.
            bound = content_info(safe_file(directory / "before", item["path"]).read_bytes())
        if any(bound[key] != info[key] for key in ("sha256", "bytes")):
            raise ValueError("Task-start snapshot changed.")
        entry = {"target": item, "manifest_sha256": manifest_hash,
                 "recorded_utc": now(), "result": result}
        write_json(records_dir / f"{index:06d}-{uuid.uuid4().hex}.json", entry)
        entries.append(entry)
    return entries


def _run_check(directory, manifest, item, grant, disposition, note):
    before = safe_file(directory / "before", item["path"])
    after = safe_file(Path(manifest["root"]), item["path"])
    if disposition is not None:
        if disposition not in {"accepted", "excluded", "unresolved"} or not note or not note.strip():
            raise ValueError("Manual review/exclusion requires disposition and concrete evidence/reason.")
        result = bound_check(before, after, __file__,
                             lambda old, new: {"status": "manual_review", "disposition": disposition, "note": note})
    elif item["kind"] == "comments":
        if grant is not None:
            raise ValueError("Ordinary-comment mode has no bypass.")
        from check_comments import check_files
        result = check_files(before, after)
    elif item["kind"] == "docstrings":
        from check_docstrings import check_files
        result = check_files(before, after, grant)
    elif item["kind"] == "prose":
        from check_rewrite import check_files
        result = check_files(before, after, allow=grant)
    else:
        raise ValueError("Manual targets require --disposition and --note.")
    return result


def _histories(directory):
    histories = {}
    for path in (directory / "records").glob("*.json"):
        row = strict_json(path)
        item = row.get("target") if isinstance(row, dict) else None
        if not isinstance(item, dict) or set(item) != {"path", "kind"}:
            raise ValueError("Invalid record target.")
        key = (item["path"], item["kind"])
        histories.setdefault(key, []).append((row["recorded_utc"], path.name, row))
    return {key: [row for _, _, row in sorted(entries)] for key, entries in histories.items()}


def summarize(directory):
    directory, manifest, manifest_hash = load_task(directory)
    histories = _histories(directory)
    tools = {}
    counts = dict.fromkeys(("passed", "failed", "unsupported", "manual_review", "unverified"), 0)
    details, open_failures = [], []
    for item in manifest["targets"]:
        history = histories.get((item["path"], item["kind"]), [])
        latest = history[-1] if history else None
        status, reason = "unverified", "No check executed."
        if latest:
            result = latest["result"]
            evidence = result.get("evidence", {})
            try:
                current = safe_file(Path(manifest["root"]), item["path"]).read_bytes()
                tool = evidence["tool"]
                name = tool["name"]
                if name not in tools:
                    tools[name] = tool_identity(Path(__file__).with_name(name))
                valid = (latest["manifest_sha256"] == manifest_hash
                         and evidence.get("inputs_stable") is True
                         and evidence["before"]["sha256"] == manifest["files"][item["path"]]["sha256"]
                         and evidence["candidate"]["sha256"] == digest(current)
                         and tool == tools[name])
            except (OSError, KeyError, ValueError):
                valid = False
            if valid and result["status"] in counts:
                status, reason = result["status"], result.get("reason", "Current content-bound evidence.")
            else:
                reason = "Stale, missing, or incompatible evidence; rerun the actual check."
            failures = [row for row in history if row["result"]["status"] == "failed"]
            excluded = (status == "manual_review" and result.get("disposition") == "excluded")
            if failures and status != "passed" and not excluded:
                open_failures.append(item)
        counts[status] += 1
        details.append({"target": item, "status": status, "reason": reason,
                        "history": len(history), "latest": latest})
    return {"counts": counts, "open_failures": open_failures, "targets": details,
            "complete": (counts["passed"] == len(details) and not open_failures),
            "limitations": ["Manual review and exclusion are never mechanical passes.",
                            "History is retained; stale passes and unexecuted checks are unverified.",
                            "Snapshots cover planned existing files; additions/deletions and mixed-mode chains require explicit review."]}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="action", required=True)
    initial = commands.add_parser("start")
    initial.add_argument("root", type=Path)
    initial.add_argument("out", type=Path)
    initial.add_argument("--target", action="append", required=True)
    check = commands.add_parser("check")
    check.add_argument("directory", type=Path)
    check.add_argument("--target", action="append", required=True)
    check.add_argument("--allow", type=Path)
    check.add_argument("--disposition", choices=("accepted", "excluded", "unresolved"))
    check.add_argument("--note")
    summary = commands.add_parser("summary")
    summary.add_argument("directory", type=Path)
    args = parser.parse_args(argv)
    try:
        if args.action == "start":
            result = start(args.root, args.out, args.target)
        elif args.action == "check":
            rows = record_many(args.directory, args.target,
                               strict_json(args.allow) if args.allow else None, args.disposition, args.note)
            result = rows[0] if len(rows) == 1 else {"records": rows}
        else:
            result = summarize(args.directory)
        print(json.dumps(result, ensure_ascii=True))
        if args.action == "summary":
            return 0 if result["complete"] else 1
        if args.action == "check":
            return max({"passed": 0, "failed": 1}.get(row["result"]["status"], 2) for row in rows)
        return 0
    except (OSError, ValueError, KeyError, TypeError) as exc:
        print(json.dumps({"status": "unsupported", "reason": str(exc)}, ensure_ascii=True))
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
