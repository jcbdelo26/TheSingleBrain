"""Fail-closed A4 and Hermes gate evaluator for local Single Brain evidence."""

from __future__ import annotations

import argparse
import json
import sys
from dataclasses import asdict, dataclass
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import sb_receipt_validator
import sb_sot_reader


PASS_STATUSES = {"PASS", "GREEN", "GO_DOCS_ONLY", "SHIPPED", "SATISFIED"}
BLOCKING_STATUSES = {"FAIL", "NO-GO", "BLOCKED", "UNKNOWN"}


@dataclass(frozen=True)
class GateEvidence:
    gate: str
    status: str
    source: str
    evidence: str


@dataclass(frozen=True)
class A4GateEvaluation:
    a4_fire_status: str
    hermes_phase1_status: str
    gates: list[GateEvidence]
    stop_lines: list[str]


def _latest(root: Path, pattern: str) -> Path | None:
    matches = sorted(root.glob(pattern), key=lambda path: path.stat().st_mtime)
    return matches[-1] if matches else None


def _receipt_gate(root: Path, gate: str, pattern: str, missing_status: str, missing_evidence: str) -> GateEvidence:
    path = _latest(root, pattern)
    if path is None:
        return GateEvidence(gate, missing_status, pattern, missing_evidence)
    validation = sb_receipt_validator.validate_receipt(path)
    return GateEvidence(gate, validation.computed_status, path.as_posix(), "; ".join(validation.issues) or "receipt parsed")


def evaluate(root: Path) -> A4GateEvaluation:
    root = root.resolve()
    sot = sb_sot_reader.snapshot(root)
    gates = [
        GateEvidence(gate.gate, gate.status, gate.source, gate.evidence)
        for gate in sot.gates
        if gate.gate in {"A1_APPLY_PROOF", "A4_FIRE", "CLIENT_SLUG_POPULATE_PASS", "HERMES_PHASE_1"}
    ]
    gates.append(
        _receipt_gate(
            root,
            "A1_REAL_APPLY_RECEIPT",
            "active/verification/brisk-clover-fjord-apply-result-*.json",
            "UNKNOWN",
            "no A1 real apply-result receipt found",
        )
    )
    gates.append(
        _receipt_gate(
            root,
            "A1_EVIDENCE_RECOVERY_RECEIPT",
            "active/verification/brisk-clover-fjord-a1-evidence-recovery-*.json",
            "UNKNOWN",
            "no A1 evidence-recovery receipt found",
        )
    )
    gates.append(
        _receipt_gate(
            root,
            "CLIENT_SLUG_POPULATE_PASS_RECEIPT",
            "active/verification/client-slug-populate-pass-runtime-*.json",
            "UNKNOWN",
            "no live populate-pass runtime receipt found",
        )
    )

    real_a1_apply_passed = any(
        gate.gate == "A1_REAL_APPLY_RECEIPT" and gate.status in PASS_STATUSES
        for gate in gates
    )

    stop_lines: list[str] = []
    for gate in gates:
        if real_a1_apply_passed and gate.gate in {"A1_APPLY_PROOF", "A1_EVIDENCE_RECOVERY_RECEIPT"}:
            continue
        if gate.status in BLOCKING_STATUSES:
            stop_lines.append(f"{gate.gate}:{gate.status}")

    a4_blockers = [
        gate
        for gate in gates
        if gate.gate
        in {
            "A1_APPLY_PROOF",
            "A4_FIRE",
            "A1_REAL_APPLY_RECEIPT",
        }
        and not (real_a1_apply_passed and gate.gate == "A1_APPLY_PROOF")
        and gate.status in BLOCKING_STATUSES
    ]
    populate_blockers = [
        gate
        for gate in gates
        if gate.gate in {"CLIENT_SLUG_POPULATE_PASS", "CLIENT_SLUG_POPULATE_PASS_RECEIPT", "HERMES_PHASE_1"}
        and gate.status in BLOCKING_STATUSES
    ]

    a4_status = "NO-GO" if a4_blockers else "READY_FOR_REVIEW"
    hermes_status = "NO-GO" if a4_blockers or populate_blockers else "READY_FOR_REVIEW"
    return A4GateEvaluation(a4_status, hermes_status, gates, stop_lines)


def main() -> int:
    parser = argparse.ArgumentParser(description="Evaluate A4/Hermes gates from local evidence.")
    parser.add_argument("--root", default=".")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()

    result = evaluate(Path(args.root))
    if args.json:
        print(json.dumps(asdict(result), indent=2, sort_keys=True))
    else:
        print(f"A4_FIRE: {result.a4_fire_status}")
        print(f"HERMES_PHASE_1: {result.hermes_phase1_status}")
        for stop_line in result.stop_lines:
            print(f"STOP: {stop_line}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
