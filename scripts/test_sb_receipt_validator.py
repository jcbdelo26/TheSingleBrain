from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import sb_receipt_validator


class ReceiptValidatorTests(unittest.TestCase):
    def _write_json(self, payload: object) -> Path:
        tmp = tempfile.NamedTemporaryFile(delete=False, suffix=".json", mode="w", encoding="utf-8")
        with tmp:
            json.dump(payload, tmp)
        return Path(tmp.name)

    def test_fail_outranks_blocked(self) -> None:
        path = self._write_json(
            {
                "receipts": [
                    {"id": 1, "verdict": "BLOCKED_TOOL_UNAVAILABLE"},
                    {"id": 2, "verdict": "FAIL_SCHEMA_DRIFT"},
                ],
                "overall_verdict": "FAIL",
            }
        )

        result = sb_receipt_validator.validate_receipt(path)

        self.assertEqual(result.computed_status, "FAIL")
        self.assertEqual(result.issues, [])

    def test_a1_no_go_receipt_does_not_look_green(self) -> None:
        path = self._write_json(
            {
                "verdict": "A1_APPLY_RESULT_NOT_FOUND_NO_GO_FOR_A4_FIRE",
                "a4_impact": {"can_fire_a4": False},
            }
        )

        result = sb_receipt_validator.validate_receipt(path)

        self.assertEqual(result.computed_status, "NO-GO")

    def test_pass_with_no_go_text_is_flagged(self) -> None:
        path = self._write_json(
            {
                "overall_verdict": "PASS",
                "summary": "Hermes Phase 1 remains NO-GO until populate-pass exists.",
            }
        )

        result = sb_receipt_validator.validate_receipt(path)

        self.assertEqual(result.computed_status, "PASS")
        self.assertIn("NO_GO_TEXT_PRESENT_BUT_NOT_CLASSIFIED", result.issues)

    def test_missing_verdicts_are_unknown(self) -> None:
        path = self._write_json({"artifact": "receipt-without-verdict"})

        result = sb_receipt_validator.validate_receipt(path)

        self.assertEqual(result.computed_status, "UNKNOWN")
        self.assertIn("NO_VERDICT_FACTS_FOUND", result.issues)


if __name__ == "__main__":
    unittest.main()
