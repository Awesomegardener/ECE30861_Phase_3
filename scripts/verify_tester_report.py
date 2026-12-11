"""Verify a saved Team 2 tester response against the course schema and pinned suite."""

import argparse
import json
import sys
from collections import Counter
from pathlib import Path

import yaml
from jsonschema import Draft202012Validator, FormatChecker, ValidationError
from referencing import Registry
from referencing.jsonschema import DRAFT202012

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "cra-service"))
from autograder.reporting import suite_plan  # noqa: E402


def verify(report, session_id, target):
    spec = yaml.safe_load((ROOT / "docs/autograder-openapi.yaml").read_text())
    registry = Registry().with_resource("urn:tester", DRAFT202012.create_resource(spec))
    Draft202012Validator(
        {"$ref": "urn:tester#/components/schemas/CrossTeamReport"},
        registry=registry,
        format_checker=FormatChecker(),
    ).validate(report)
    if report["session_id"] != session_id or report["target_url"] != target:
        raise ValueError("Report belongs to a different session or target")
    results = report["results"]
    if Counter(row["test_id"] for row in results) != Counter(suite_plan(ROOT)):
        raise ValueError("Report test IDs differ from the pinned suite or occur more than once")
    for category in ("code", "component", "system"):
        measure = report["coverage"][category]
        if measure["covered"] is not None and measure["covered"] > measure["total"]:
            raise ValueError(f"{category} coverage exceeds its denominator")
    counts = Counter(row["outcome"] for row in results)
    return {key: counts[key] for key in ("pass", "fail", "error", "skip")}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("report", type=Path)
    parser.add_argument("--session-id", required=True)
    parser.add_argument("--target", required=True)
    args = parser.parse_args()
    try:
        counts = verify(json.loads(args.report.read_text()), args.session_id, args.target)
    except (OSError, ValueError, ValidationError) as exc:
        parser.exit(2, f"Invalid report: {exc}\n")
    print(json.dumps(counts))
    return int(any(counts[key] for key in ("fail", "error", "skip")))


if __name__ == "__main__":
    raise SystemExit(main())
