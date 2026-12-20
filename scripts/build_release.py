#!/usr/bin/env python3
"""Build reproducible local release assets; never upload or publish."""
from __future__ import annotations
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import zipfile

ROOT = Path(__file__).resolve().parents[1]
CORE = ROOT / "core" / "yaya"
sys.path.insert(0, str(CORE / "scripts"))


def verify_runtime(archive_path: Path, temporary: Path) -> None:
    """Exercise the exact packaged files, isolated from the source tree and user modules."""
    with zipfile.ZipFile(archive_path) as archive:
        archive.extractall(temporary)
    core = temporary / "yaya"

    def run(script, *args):
        result = subprocess.run(
            [sys.executable, "-E", "-s", "-B", str(core / "scripts" / script), *args],
            cwd=temporary, capture_output=True, timeout=20,
        )
        if result.returncode:
            detail = (result.stdout or result.stderr).decode("utf-8", errors="replace")
            raise ValueError(f"Packaged {script} {args} failed: {detail.strip()}")
        return json.loads(result.stdout)

    if run("yaya.py", "doctor", "--json").get("status") != "ready":
        raise ValueError("Packaged runtime is not ready")
    plan = run("yaya.py", "human", "--file", "sample.md", "--write")
    if not plan.get("write_requested") or plan.get("mode") != "professional" or plan.get("command") != "human":
        raise ValueError("Packaged human --write plan is incomplete")
    if run("yaya.py", "polish").get("mode") != "lite" or run("yaya.py", "style").get("mode") != "style":
        raise ValueError("Packaged writing mode selection failed")
    batch = run("yaya.py", "polish", "--file", "a.md", "--file", "b.md")
    if not batch.get("second_pass") or batch.get("review_strategy") != "full":
        raise ValueError("Packaged Professional review plan is incomplete")
    if run("yaya.py", "polish", "--", "x" * 1000).get("review_strategy") != "compact":
        raise ValueError("Packaged compact review plan is incomplete")
    sample = temporary / "sample.md"
    sample.write_bytes(b"Read the instructions in 50 ms.\n")
    if run("check_rewrite.py", sample.name, sample.name).get("status") != "passed":
        raise ValueError("Packaged prose checker failed")
    if run("detect_tells.py", sample.name, "--language", "en").get("status") != "ok":
        raise ValueError("Packaged scanner failed")


def zip_files(destination: Path, items: list[tuple[str, Path]]) -> dict:
    import packs
    packs.no_links(destination)
    with zipfile.ZipFile(destination, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as archive:
        for name, path in sorted(items):
            packs.no_links(path)
            info = zipfile.ZipInfo(name, date_time=(1980, 1, 1, 0, 0, 0))
            info.create_system = 3
            info.external_attr = 0o100644 << 16
            info.compress_type = zipfile.ZIP_DEFLATED
            archive.writestr(info, path.read_bytes(), compresslevel=9)
    raw = destination.read_bytes()
    return {"file": destination.name, "sha256": hashlib.sha256(raw).hexdigest(), "bytes": len(raw)}


def build(output: Path) -> dict:
    from doctor import BUNDLED, REQUIRED_FILES, skill_version
    from yaya import version_info
    for name in REQUIRED_FILES:
        if not (CORE / name).is_file():
            raise ValueError(f"Required runtime file missing: {name}")
    import packs
    output = output.absolute()
    packs.no_links(output)
    output = output.resolve()
    # Never mix generated assets into source directories.
    if output == ROOT or any(output.is_relative_to(ROOT / p) for p in ("core", "language-packs", "templates", "scripts", "schemas", "tests", "docs")):
        raise ValueError("Choose a separate output directory, normally dist/")
    version_path = CORE / "version.json"
    packs.no_links(version_path)
    version = version_info(CORE)
    packs.no_links(CORE / "SKILL.md")
    if skill_version(CORE / "SKILL.md") != version["version"]:
        raise ValueError("SKILL.md metadata.version and version.json disagree")
    bundled = sorted((CORE / "languages").iterdir())
    if tuple(p.name for p in bundled) != BUNDLED:
        raise ValueError("Core must bundle exactly en and zh-Hans")
    optional = sorted((ROOT / "language-packs").iterdir())
    metadata = {}
    for directory in bundled + optional:
        meta = packs.validate(directory)
        if meta["id"] != directory.name:
            raise ValueError("Pack directory must equal its ID")
        metadata[directory] = meta
    source_files = {CORE / name for name in REQUIRED_FILES}
    source_files.update((CORE / "references").rglob("*.md"))
    for directory in bundled:
        source_files.update(directory.iterdir())
    core_name = f"yaya-core-{version['version']}.zip"
    language_names = {p: f"yaya-lang-{p.name}-{metadata[p]['version']}.zip" for p in optional}
    filenames = [core_name, *language_names.values(), "catalog.json", "SHA256SUMS"]
    for name in filenames:
        destination = output / name
        packs.no_links(destination)
        if destination.exists() and not destination.is_file():
            raise ValueError(f"Output must be a regular file: {destination}")
    # Validate every asset before exposing new files or replacing a previous catalog.
    with tempfile.TemporaryDirectory(prefix="yaya-build-") as temporary:
        stage = Path(temporary)
        items = [("yaya/" + p.relative_to(CORE).as_posix(), p) for p in source_files]
        core = {"version": version["version"], "bundled_languages": list(BUNDLED),
                **zip_files(stage / core_name, items)}
        verify_runtime(stage / core_name, stage / "relocated runtime")
        language_assets = []
        for directory, name in language_names.items():
            asset = zip_files(stage / name, [(p.name, p) for p in directory.iterdir()])
            language_assets.append({**metadata[directory], **asset})
        catalog = {"catalog_version": 1, "core": core, "language_packs": language_assets}
        (stage / "catalog.json").write_text(json.dumps(catalog, ensure_ascii=False, indent=2) + "\n",
                                           encoding="utf-8", newline="\n")
        checksums = "".join(f"{a['sha256']}  {a['file']}\n" for a in [core, *language_assets])
        (stage / "SHA256SUMS").write_text(checksums, encoding="utf-8", newline="\n")
        output.mkdir(parents=True, exist_ok=True)
        for name in filenames:
            destination = output / name
            packs.no_links(destination)
            destination.write_bytes((stage / name).read_bytes())
    return catalog


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=ROOT / "dist")
    args = parser.parse_args()
    try:
        print(json.dumps(build(args.output), ensure_ascii=True, indent=2))
    except (ValueError, OSError, ImportError, SyntaxError, subprocess.TimeoutExpired, zipfile.BadZipFile) as error:
        print(str(error), file=sys.stderr)
        raise SystemExit(1)
