"""Read-only Single Brain handoff contract validator."""

from __future__ import annotations

import argparse
import json
import re
from dataclasses import asdict, dataclass
from pathlib import Path


REQUIRED_HEADER_FIELDS = ("Supersedes", "Outcome")
REQUIRED_SECTIONS = (
    "Read First",
    "One-Line Summary",
    "Session Work",
    "Current State Dashboard",
    "Live / Production State",
    "Next Session Should Focus On",
    "Human Attention",
    "Session-End State",
    "Next Wake-Up Action",
)


@dataclass(frozen=True)
class HandoffContract:
    file: str
    status: str
    missing_header_fields: list[str]
    missing_sections: list[str]
    notes: list[str]


def _has_header_field(text: str, field: str) -> bool:
    return re.search(rf"^\*\*{re.escape(field)}:\*\*", text, re.MULTILINE) is not None


def _has_section(text: str, section: str) -> bool:
    return re.search(rf"^##\s+{re.escape(section)}\s*$", text, re.MULTILINE) is not None


def validate_handoff(path: Path) -> HandoffContract:
    if not path.exists():
        return HandoffContract(path.as_posix(), "MISSING", list(REQUIRED_HEADER_FIELDS), list(REQUIRED_SECTIONS), [])

    text = path.read_text(encoding="utf-8", errors="replace")
    missing_header = [field for field in REQUIRED_HEADER_FIELDS if not _has_header_field(text, field)]
    missing_sections = [section for section in REQUIRED_SECTIONS if not _has_section(text, section)]
    notes: list[str] = []
    if "Next Wake-Up Action" in missing_sections:
        notes.append("NO_EXACT_RESUME_ACTION")
    if missing_sections:
        notes.append("PARTIAL_HANDOFF_SHAPE")

    status = "PASS" if not missing_header and not missing_sections else "DRIFT"
    return HandoffContract(path.as_posix(), status, missing_header, missing_sections, notes)


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate Single Brain handoff shape.")
    parser.add_argument("paths", nargs="+")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()

    results = [validate_handoff(Path(path)) for path in args.paths]
    if args.json:
        print(json.dumps([asdict(result) for result in results], indent=2, sort_keys=True))
    else:
        for result in results:
            print(f"{result.file}: {result.status}")
            for missing in result.missing_sections:
                print(f"  MISSING SECTION: {missing}")
            for note in result.notes:
                print(f"  NOTE: {note}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
