from __future__ import annotations

import tempfile
import unittest
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import sb_sot_reader


class SotReaderTests(unittest.TestCase):
    def test_supersedes_chain_wins_over_same_day_filename_sort(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            docs = root / "docs"
            docs.mkdir()
            old = docs / "SingleBrain_Handoff_2026_05_29_a3_post_apply_smoke_green.md"
            new = docs / "SingleBrain_Handoff_2026_05_29_a1_evidence_a4_prep.md"
            old.write_text("# old\n", encoding="utf-8")
            new.write_text(
                "**Supersedes:** [docs/SingleBrain_Handoff_2026_05_29_a3_post_apply_smoke_green.md]"
                "(SingleBrain_Handoff_2026_05_29_a3_post_apply_smoke_green.md)\n",
                encoding="utf-8",
            )

            resolved = sb_sot_reader.resolve_latest_handoff(root)

            self.assertEqual(
                resolved.selected,
                "docs/SingleBrain_Handoff_2026_05_29_a1_evidence_a4_prep.md",
            )
            self.assertEqual(
                resolved.superseded,
                ["docs/SingleBrain_Handoff_2026_05_29_a3_post_apply_smoke_green.md"],
            )
            self.assertEqual(resolved.warnings, [])

    def test_hermes_gates_fail_closed_from_local_sources(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "docs").mkdir()
            (root / "reports").mkdir()
            handoff = root / "docs" / "SingleBrain_Handoff_2026_05_29_a1_evidence_a4_prep.md"
            handoff.write_text("| A1 `brisk-clover-fjord` | NO-GO |\n", encoding="utf-8")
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

            result = sb_sot_reader.snapshot(root)
            gates = {gate.gate: gate.status for gate in result.gates}

            self.assertEqual(gates["A1_APPLY_PROOF"], "NO-GO")
            self.assertEqual(gates["A4_FIRE"], "NO-GO")
            self.assertEqual(gates["CLIENT_SLUG_POPULATE_PASS"], "NO-GO")
            self.assertEqual(gates["HERMES_PHASE_0"], "GO_DOCS_ONLY")
            self.assertEqual(gates["HERMES_PHASE_1"], "NO-GO")

    def test_missing_gate_sources_are_unknown_not_green(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "docs").mkdir()
            (root / "docs" / "SingleBrain_Handoff_2026_05_29_empty.md").write_text(
                "# empty\n",
                encoding="utf-8",
            )

            result = sb_sot_reader.snapshot(root)

            self.assertNotIn("GREEN", {gate.status for gate in result.gates})
            self.assertIn("UNKNOWN", {gate.status for gate in result.gates})

    def test_client_slug_runtime_receipt_overrides_static_criteria_codes(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "docs").mkdir()
            (root / "reports").mkdir()
            (root / "active" / "verification").mkdir(parents=True)
            (root / "docs" / "SingleBrain_Handoff_2026_06_04_path_a.md").write_text(
                "| A1 `brisk-clover-fjord` | SHIPPED | receipt |\n",
                encoding="utf-8",
            )
            (root / "reports" / "client-slug-populate-pass-runtime-receipt-criteria-2026-05-29.md").write_text(
                "| C1 | Operator authorization | Required. | `BLOCKED_AUTHORIZATION_MISSING` |\n",
                encoding="utf-8",
            )
            (root / "active" / "verification" / "client-slug-populate-pass-runtime-2026-06-04.json").write_text(
                '{"overall_verdict":"PASS","runtime_verdict":"PASS"}\n',
                encoding="utf-8",
            )

            result = sb_sot_reader.snapshot(root)
            gates = {gate.gate: gate.status for gate in result.gates}

            self.assertEqual(gates["CLIENT_SLUG_POPULATE_PASS"], "PASS")

    def test_a1_shipped_handoff_row_wins_over_downstream_no_go_text(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "docs").mkdir()
            (root / "reports").mkdir()
            (root / "docs" / "SingleBrain_Handoff_2026_05_29_a1_applied.md").write_text(
                "| A1 `brisk-clover-fjord` | SHIPPED | receipt |\n"
                "| A4 `velvet-harbor-falcon` | PREP-ONLY / NO-GO for fire | gates open |\n",
                encoding="utf-8",
            )
            (root / "reports" / "velvet-harbor-falcon.md").write_text(
                "**Status**: prep-only / NO-GO for fire\n",
                encoding="utf-8",
            )

            result = sb_sot_reader.snapshot(root)
            gates = {gate.gate: gate.status for gate in result.gates}

            self.assertEqual(gates["A1_APPLY_PROOF"], "SHIPPED")

    def test_a1_pass_handoff_row_wins_over_downstream_no_go_text(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "docs").mkdir()
            (root / "reports").mkdir()
            (root / "docs" / "SingleBrain_Handoff_2026_06_01_gatefix.md").write_text(
                "| A1 apply proof | PASS | real receipt |\n"
                "| A4 fire | NO-GO | gates open |\n",
                encoding="utf-8",
            )
            (root / "reports" / "velvet-harbor-falcon.md").write_text(
                "**Status**: prep-only / NO-GO for fire\n",
                encoding="utf-8",
            )

            result = sb_sot_reader.snapshot(root)
            gates = {gate.gate: gate.status for gate in result.gates}

            self.assertEqual(gates["A1_APPLY_PROOF"], "PASS")

    def test_no_handoff_is_unknown_not_file_read_error(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "docs").mkdir()

            result = sb_sot_reader.snapshot(root)
            gates = {gate.gate: gate.status for gate in result.gates}

            self.assertEqual(result.handoff.selected, None)
            self.assertEqual(gates["A1_APPLY_PROOF"], "UNKNOWN")
            self.assertIn("NO_HANDOFF_FOUND", result.warnings)


if __name__ == "__main__":
    unittest.main()
