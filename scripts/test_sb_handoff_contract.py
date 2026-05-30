from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import sb_handoff_contract


FULL_HANDOFF = """# SingleBrain Handoff 2026-05-29 - Test

**Supersedes:** `docs/SingleBrain_Handoff_2026_05_28.md`
**Outcome:** test outcome

## Read First
## One-Line Summary
## Session Work
## Current State Dashboard
## Live / Production State
## Next Session Should Focus On
## Human Attention
## Session-End State
## Next Wake-Up Action
"""


class HandoffContractTests(unittest.TestCase):
    def test_full_handoff_contract_passes(self) -> None:
        with tempfile.NamedTemporaryFile(delete=False, suffix=".md", mode="w", encoding="utf-8") as tmp:
            tmp.write(FULL_HANDOFF)
            path = Path(tmp.name)

        result = sb_handoff_contract.validate_handoff(path)

        self.assertEqual(result.status, "PASS")
        self.assertEqual(result.missing_sections, [])

    def test_partial_handoff_reports_drift_without_blocking_discovery(self) -> None:
        with tempfile.NamedTemporaryFile(delete=False, suffix=".md", mode="w", encoding="utf-8") as tmp:
            tmp.write("# Handoff\n\n**Supersedes:** `prior.md`\n**Outcome:** follow-up\n\n## Current State\n")
            path = Path(tmp.name)

        result = sb_handoff_contract.validate_handoff(path)

        self.assertEqual(result.status, "DRIFT")
        self.assertIn("Read First", result.missing_sections)
        self.assertIn("PARTIAL_HANDOFF_SHAPE", result.notes)


if __name__ == "__main__":
    unittest.main()
