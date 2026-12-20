"""Export blind writing requests or summarize independent human ratings. Offline."""
import argparse
from collections import Counter
import json
from pathlib import Path
import sys

SCRIPTS = Path(__file__).resolve().parents[2] / "core/yaya/scripts"
sys.path.insert(0, str(SCRIPTS))
from runtime_io import strict_json

SUITES = {"core": "cases.json", "extended": "extended.json"}


def requests(cases):
    return [{key: case[key] for key in ("id", "request", "input")} for case in cases]


def summarize(cases, ratings):
    by_id = {case["id"]: case for case in cases}
    if not isinstance(ratings, dict) or set(ratings) - by_id.keys():
        raise ValueError("Use a JSON object keyed by selected case IDs")
    counts = Counter()
    preferences = Counter()
    for key, row in ratings.items():
        required = {"meaning", "task"}
        if by_id[key].get("voice"):
            required.add("voice")
        if by_id[key].get("control") == "keep":
            required.add("overedited")
        if (not isinstance(row, dict) or set(row) - required - {"preference"}
                or any(type(row.get(name)) is not bool for name in required)):
            raise ValueError(f"{key} requires booleans for {sorted(required)}")
        for name in required:
            counts[name + "_rated"] += 1
            counts[name] += row[name]
        if "preference" in row:
            if row["preference"] not in ("skill", "baseline", "tie"):
                raise ValueError(f"{key} has invalid preference")
            preferences[row["preference"]] += 1
    return {"total": len(cases), "rated": len(ratings),
            "missing": [key for key in by_id if key not in ratings],
            "metrics": {name: {"yes": counts[name], "rated": counts[name + "_rated"]}
                        for name in ("meaning", "task", "overedited", "voice")},
            "preference": dict(preferences)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--suite", choices=SUITES, default="core",
                        help="Keep the 24-case baseline separate from longer transfer cases.")
    parser.add_argument("--case", action="append", help="Select a case ID. Repeat to select several.")
    parser.add_argument("--ratings", type=Path, help="Summarize reviewer JSON instead of printing prompts.")
    args = parser.parse_args()
    try:
        cases = strict_json(Path(__file__).with_name(SUITES[args.suite]))
        if args.case:
            cases = [case for case in cases if case["id"] in args.case]
            if len(cases) != len(args.case):
                raise ValueError("Unknown or duplicate case ID")
        result = summarize(cases, strict_json(args.ratings)) if args.ratings else requests(cases)
    except (ValueError, OSError) as exc:
        parser.error(str(exc))
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return int(bool(args.ratings and result["missing"]))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    raise SystemExit(main())
