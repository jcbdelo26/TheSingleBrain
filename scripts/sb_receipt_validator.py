"""Read-only receipt verdict normalizer for Single Brain audit JSON files.

The module validates local JSON artifacts only. It never rewrites receipts and
never treats missing evidence as green.
"""

from __future__ import annotations

import argparse
import json
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any, Iterable


VERDICT_KEYS = {
    "verdict",
    "overall_verdict",
    "final_verdict",
    "smoke_verdict",
    "runtime_verdict",
    "apply_phase_status",
}

PASS_PREFIXES = ("PASS", "GREEN")
SKIP_PREFIXES = ("SKIP",)
BLOCKED_PREFIXES = ("BLOCKED", "NOT_RUN_BLOCKED")
FAIL_PREFIXES = ("FAIL", "RED")
NO_GO_MARKERS = ("NO_GO", "NO-GO")


@dataclass(frozen=True)
class VerdictFact:
    path: str
    value: str
    status: str


@dataclass(frozen=True)
class ReceiptValidation:
    file: str
    computed_status: str
    declared_overall: str | None
    facts: list[VerdictFact]
    issues: list[str]


def _classify(value: str) -> str:
    normalized = value.strip().upper()
    if not normalized:
        return "UNKNOWN"
    if any(marker in normalized for marker in NO_GO_MARKERS):
        return "NO-GO"
    if normalized.startswith(FAIL_PREFIXES):
        return "FAIL"
    if normalized.startswith(BLOCKED_PREFIXES) or " BLOCKED" in normalized:
        return "BLOCKED"
    if normalized.startswith(PASS_PREFIXES):
        return "PASS"
    if normalized.endswith("_PASS") or normalized.endswith("-PASS"):
        return "PASS"
    if normalized.startswith(SKIP_PREFIXES):
        return "SKIPPED"
    return "UNKNOWN"


def _walk_verdicts(value: Any, path: str = "$") -> Iterable[VerdictFact]:
    if isinstance(value, dict):
        for key, child in value.items():
            child_path = f"{path}.{key}"
            if key in VERDICT_KEYS and isinstance(child, str):
                yield VerdictFact(child_path, child, _classify(child))
            if isinstance(child, (dict, list)):
                yield from _walk_verdicts(child, child_path)
    elif isinstance(value, list):
        for index, child in enumerate(value):
            yield from _walk_verdicts(child, f"{path}[{index}]")


def _computed_status(facts: list[VerdictFact]) -> str:
    statuses = {fact.status for fact in facts}
    if "FAIL" in statuses:
        return "FAIL"
    if "NO-GO" in statuses:
        return "NO-GO"
    if "BLOCKED" in statuses:
        return "BLOCKED"
    if "UNKNOWN" in statuses:
        return "UNKNOWN"
    if statuses and statuses <= {"PASS", "SKIPPED"} and "PASS" in statuses:
        return "PASS"
    return "UNKNOWN"


def validate_receipt(path: Path) -> ReceiptValidation:
    issues: list[str] = []
    try:
        payload = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        return ReceiptValidation(
            file=path.as_posix(),
            computed_status="UNKNOWN",
            declared_overall=None,
            facts=[],
            issues=[f"INVALID_JSON:{exc.msg}:line={exc.lineno}:col={exc.colno}"],
        )

    facts = list(_walk_verdicts(payload))
    computed = _computed_status(facts)
    declared = payload.get("overall_verdict")
    declared_status = _classify(declared) if isinstance(declared, str) else None

    if not facts:
        issues.append("NO_VERDICT_FACTS_FOUND")
    if declared_status and declared_status != computed:
        issues.append(f"DECLARED_OVERALL_MISMATCH:declared={declared_status}:computed={computed}")
    if computed in {"PASS", "UNKNOWN"} and _has_no_go_text(payload):
        issues.append("NO_GO_TEXT_PRESENT_BUT_NOT_CLASSIFIED")

    return ReceiptValidation(
        file=path.as_posix(),
        computed_status=computed,
        declared_overall=declared if isinstance(declared, str) else None,
        facts=facts,
        issues=issues,
    )


def _has_no_go_text(value: Any) -> bool:
    if isinstance(value, str):
        upper = value.upper()
        return any(marker in upper for marker in NO_GO_MARKERS)
    if isinstance(value, dict):
        return any(_has_no_go_text(child) for child in value.values())
    if isinstance(value, list):
        return any(_has_no_go_text(child) for child in value)
    return False


def validate_many(paths: Iterable[Path]) -> list[ReceiptValidation]:
    return [validate_receipt(path) for path in paths]


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate local Single Brain receipt JSON verdicts.")
    parser.add_argument("paths", nargs="+", help="Receipt JSON path(s)")
    parser.add_argument("--json", action="store_true", help="emit JSON")
    args = parser.parse_args()

    results = validate_many(Path(path) for path in args.paths)
    payload = [asdict(result) for result in results]
    if args.json:
        print(json.dumps(payload, indent=2, sort_keys=True))
    else:
        for result in results:
            print(f"{result.file}: {result.computed_status}")
            for issue in result.issues:
                print(f"  ISSUE: {issue}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
