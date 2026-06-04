from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import sb_a4_gate_evaluator


class A4GateEvaluatorTests(unittest.TestCase):
    def _base_root(self) -> Path:
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name)
        (root / "docs").mkdir()
        (root / "reports").mkdir()
        (root / "active" / "verification").mkdir(parents=True)
        (root / "docs" / "SingleBrain_Handoff_2026_05_29_a1_evidence_a4_prep.md").write_text(
            "| A1 `brisk-clover-fjord` | NO-GO |\n",
            encoding="utf-8",
        )
        (root / "reports" / "velvet-harbor-falcon.md").write_text(
            "**Status**: prep-only / NO-GO for fire\n",
            encoding="utf-8",
        )
        (root / "reports" / "client-slug-populate-pass-runtime-receipt-criteria-2026-05-29.md").write_text(
            "Hermes Phase 1 historical K2 retrieval remains NO-GO until a downstream launch ledger references receipt.\n",
            encoding="utf-8",
        )
        (root / "reports" / "hermes-phase0-hitl-ops-task-packet-2026-05-29.md").write_text(
            "| Hermes Phase 0 | GO for docs, fixtures, helper contract, and launch-ledger scaffold only |\n"
            "| Hermes Phase 1 | NO-GO |\n",
            encoding="utf-8",
        )
        return root

    def test_current_a4_and_hermes_shape_fail_closed(self) -> None:
        root = self._base_root()
        (root / "active" / "verification" / "brisk-clover-fjord-a1-evidence-recovery-2026-05-29.json").write_text(
            json.dumps({"verdict": "A1_APPLY_RESULT_NOT_FOUND_NO_GO_FOR_A4_FIRE"}),
            encoding="utf-8",
        )

        result = sb_a4_gate_evaluator.evaluate(root)

        self.assertEqual(result.a4_fire_status, "NO-GO")
        self.assertEqual(result.hermes_phase1_status, "NO-GO")
        self.assertIn("A1_REAL_APPLY_RECEIPT:UNKNOWN", result.stop_lines)

    def test_missing_populate_receipt_keeps_hermes_no_go(self) -> None:
        root = self._base_root()

        result = sb_a4_gate_evaluator.evaluate(root)

        self.assertEqual(result.hermes_phase1_status, "NO-GO")
        self.assertIn("CLIENT_SLUG_POPULATE_PASS_RECEIPT:UNKNOWN", result.stop_lines)

    def test_populate_runtime_receipt_clears_populate_stop_line(self) -> None:
        root = self._base_root()
        (root / "active" / "verification" / "client-slug-populate-pass-runtime-2026-06-04.json").write_text(
            json.dumps({"overall_verdict": "PASS", "runtime_verdict": "PASS"}),
            encoding="utf-8",
        )

        result = sb_a4_gate_evaluator.evaluate(root)

        self.assertEqual(result.hermes_phase1_status, "NO-GO")
        self.assertNotIn("CLIENT_SLUG_POPULATE_PASS:NO-GO", result.stop_lines)
        self.assertNotIn("CLIENT_SLUG_POPULATE_PASS:BLOCKED", result.stop_lines)
        self.assertNotIn("CLIENT_SLUG_POPULATE_PASS_RECEIPT:UNKNOWN", result.stop_lines)
        self.assertIn("HERMES_PHASE_1:NO-GO", result.stop_lines)

    def test_real_a1_apply_receipt_supersedes_failed_equivalent_proof(self) -> None:
        root = self._base_root()
        handoff = root / "docs" / "SingleBrain_Handoff_2026_05_29_a1_applied.md"
        handoff.write_text(
            "| A1 `brisk-clover-fjord` | SHIPPED | receipt |\n"
            "| A4 `velvet-harbor-falcon` | PREP-ONLY / NO-GO for fire | gates open |\n",
            encoding="utf-8",
        )
        (root / "active" / "verification" / "brisk-clover-fjord-apply-result-2026-05-29.json").write_text(
            json.dumps({"final_verdict": "A1_APPLY_PASS", "a1_state": "SHIPPED"}),
            encoding="utf-8",
        )
        (root / "active" / "verification" / "brisk-clover-fjord-a1-evidence-recovery-2026-05-29.json").write_text(
            json.dumps({"verdict": "A1_APPLY_RESULT_NOT_FOUND_NO_GO_FOR_A4_FIRE"}),
            encoding="utf-8",
        )

        result = sb_a4_gate_evaluator.evaluate(root)

        self.assertNotIn("A1_REAL_APPLY_RECEIPT:UNKNOWN", result.stop_lines)
        self.assertNotIn("A1_EVIDENCE_RECOVERY_RECEIPT:NO-GO", result.stop_lines)
        self.assertIn("A4_FIRE:NO-GO", result.stop_lines)

    def test_real_a1_apply_receipt_supersedes_missing_latest_handoff_a1_status(self) -> None:
        root = self._base_root()
        handoff = root / "docs" / "SingleBrain_Handoff_2026_06_01_client_slug_disposition.md"
        handoff.write_text(
            "**Outcome:** client_slug disposition captured.\n"
            "| Historical `client_slug` no-write preview | NEXT |\n"
            "| A4 fire | NO-GO |\n",
            encoding="utf-8",
        )
        (root / "active" / "verification" / "brisk-clover-fjord-apply-result-2026-05-29.json").write_text(
            json.dumps({"final_verdict": "A1_APPLY_PASS", "result": "SHIPPED"}),
            encoding="utf-8",
        )

        result = sb_a4_gate_evaluator.evaluate(root)

        self.assertNotIn("A1_APPLY_PROOF:UNKNOWN", result.stop_lines)
        self.assertIn("A4_FIRE:NO-GO", result.stop_lines)


if __name__ == "__main__":
    unittest.main()
