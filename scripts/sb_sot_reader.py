"""Read-only Source-of-Truth resolver for Single Brain control-plane checks.

This module intentionally does not call live n8n, BigQuery, Pinecone, Drive, or
Slack surfaces. It concentrates local source resolution and fail-closed gate
summaries for Codex/Claude skills that need the same startup facts.
"""

from __future__ import annotations

import argparse
import json
import re
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Iterable

import sb_receipt_validator


HANDOFF_RE = re.compile(r"SingleBrain_Handoff_(\d{4})_(\d{2})_(\d{2})(?:_.*)?\.md$")
SUPERSEDES_LINE_RE = re.compile(r"^\*\*Supersedes:\*\*.*$", re.MULTILINE)
HANDOFF_NAME_RE = re.compile(r"SingleBrain_Handoff_[A-Za-z0-9_.-]+\.md")


@dataclass(frozen=True)
class SourceRef:
    path: str
    exists: bool


@dataclass(frozen=True)
class HandoffResolution:
    selected: str | None
    candidates: list[str]
    superseded: list[str]
    warnings: list[str]


@dataclass(frozen=True)
class GateStatus:
    gate: str
    status: str
    evidence: str
    source: str


@dataclass(frozen=True)
class SotSnapshot:
    root: str
    handoff: HandoffResolution
    sources: list[SourceRef]
    gates: list[GateStatus]
    warnings: list[str]


def _display(path: Path, root: Path) -> str:
    try:
        return path.relative_to(root).as_posix()
    except ValueError:
        return path.as_posix()


def _read_text(path: Path) -> str:
    return path.read_text(encoding="utf-8", errors="replace")


def _handoff_sort_key(path: Path) -> tuple[str, float, str]:
    match = HANDOFF_RE.search(path.name)
    date_key = "".join(match.groups()) if match else "00000000"
    return (date_key, path.stat().st_mtime, path.name)


def _extract_superseded_paths(path: Path, root: Path) -> set[Path]:
    text = _read_text(path)
    superseded: set[Path] = set()
    for line in SUPERSEDES_LINE_RE.findall(text):
        for name in HANDOFF_NAME_RE.findall(line):
            candidate = root / "docs" / Path(name).name
            if candidate.exists() and candidate.resolve() != path.resolve():
                superseded.add(candidate.resolve())
    return superseded


def resolve_latest_handoff(root: Path) -> HandoffResolution:
    """Resolve the current handoff while surfacing same-date ambiguity.

    Supersedes links outrank filename sorting because Single Brain can have
    multiple same-day handoffs whose filenames do not encode causal order.
    """

    docs = root / "docs"
    handoffs = sorted(docs.glob("SingleBrain_Handoff_*.md"), key=_handoff_sort_key)
    if not handoffs:
        return HandoffResolution(None, [], [], ["NO_HANDOFF_FOUND"])

    superseded: set[Path] = set()
    warnings: list[str] = []
    for handoff in handoffs:
        try:
            superseded.update(_extract_superseded_paths(handoff, root))
        except OSError as exc:
            warnings.append(f"HANDOFF_READ_FAILED:{_display(handoff, root)}:{exc}")

    live_candidates = [p for p in handoffs if p.resolve() not in superseded]
    if not live_candidates:
        warnings.append("ALL_HANDOFFS_SUPERSEDED")
        selected = handoffs[-1]
    else:
        live_candidates = sorted(live_candidates, key=_handoff_sort_key)
        selected = live_candidates[-1]
        latest_date = _handoff_sort_key(selected)[0]
        same_date = [p for p in live_candidates if _handoff_sort_key(p)[0] == latest_date]
        if len(same_date) > 1:
            warnings.append(
                "AMBIGUOUS_LATEST_HANDOFF:"
                + ",".join(_display(p, root) for p in same_date)
            )

    return HandoffResolution(
        selected=_display(selected, root),
        candidates=[_display(p, root) for p in live_candidates],
        superseded=sorted(_display(p, root) for p in superseded),
        warnings=warnings,
    )


def required_sources(root: Path) -> list[SourceRef]:
    paths = [
        "CLAUDE.md",
        "CONTEXT.md",
        "docs/SingleBrain_DecisionActionTracker.md",
        "docs/adr/README.md",
        "reports/INDEX.md",
        "reports/hermes-phase0-hitl-ops-task-packet-2026-05-29.md",
        "reports/client-slug-populate-pass-runtime-receipt-criteria-2026-05-29.md",
        "reports/velvet-harbor-falcon.md",
    ]
    return [SourceRef(path=p, exists=(root / p).exists()) for p in paths]


def _first_matching_line(text: str, patterns: Iterable[str]) -> str | None:
    compiled = [re.compile(pattern, re.IGNORECASE) for pattern in patterns]
    for line in text.splitlines():
        if all(pattern.search(line) for pattern in compiled):
            return line.strip()
    return None


def _gate_from_source(
    gate: str,
    root: Path,
    rel_path: str,
    status_patterns: list[tuple[str, list[str]]],
    unknown_evidence: str,
) -> GateStatus:
    path = root / rel_path
    if not rel_path or not path.is_file():
        return GateStatus(gate, "UNKNOWN", "source missing", rel_path)

    text = _read_text(path)
    for status, patterns in status_patterns:
        line = _first_matching_line(text, patterns)
        if line:
            return GateStatus(gate, status, line, rel_path)
    return GateStatus(gate, "UNKNOWN", unknown_evidence, rel_path)


def _latest(root: Path, pattern: str) -> Path | None:
    matches = sorted(root.glob(pattern), key=lambda path: path.stat().st_mtime)
    return matches[-1] if matches else None


def _client_slug_populate_gate(root: Path) -> GateStatus:
    receipt = _latest(root, "active/verification/client-slug-populate-pass-runtime-*.json")
    if receipt is not None:
        validation = sb_receipt_validator.validate_receipt(receipt)
        return GateStatus(
            "CLIENT_SLUG_POPULATE_PASS",
            validation.computed_status,
            "; ".join(validation.issues) or "runtime receipt parsed",
            _display(receipt, root),
        )

    return _gate_from_source(
        "CLIENT_SLUG_POPULATE_PASS",
        root,
        "reports/client-slug-populate-pass-runtime-receipt-criteria-2026-05-29.md",
        [
            ("NO-GO", ["Hermes Phase 1", "NO-GO"]),
            ("BLOCKED", ["BLOCKED_AUTHORIZATION_MISSING"]),
        ],
        "no populate-pass receipt gate found",
    )


def collect_gates(root: Path, handoff: HandoffResolution) -> list[GateStatus]:
    gates: list[GateStatus] = []

    handoff_path = handoff.selected or ""
    gates.append(
        _gate_from_source(
            "A1_APPLY_PROOF",
            root,
            handoff_path,
            [
                ("SHIPPED", ["A1", "SHIPPED"]),
                ("SATISFIED", ["A1", "SATISFIED"]),
                ("PASS", ["A1", "PASS"]),
                ("NO-GO", ["A1", "NO-GO"]),
                ("UNKNOWN", ["A1", "missing"]),
            ],
            "no explicit A1 status found in selected handoff",
        )
    )
    gates.append(
        _gate_from_source(
            "A4_FIRE",
            root,
            "reports/velvet-harbor-falcon.md",
            [
                ("NO-GO", ["NO-GO"]),
                ("PREP_ONLY", ["prep-only"]),
            ],
            "no explicit A4 fire status found",
        )
    )
    gates.append(_client_slug_populate_gate(root))
    gates.append(
        _gate_from_source(
            "HERMES_PHASE_0",
            root,
            "reports/hermes-phase0-hitl-ops-task-packet-2026-05-29.md",
            [
                ("GO_DOCS_ONLY", ["Hermes Phase 0", "GO", "docs"]),
                ("UNKNOWN", ["Hermes Phase 0"]),
            ],
            "no Hermes Phase 0 status found",
        )
    )
    gates.append(
        _gate_from_source(
            "HERMES_PHASE_1",
            root,
            "reports/hermes-phase0-hitl-ops-task-packet-2026-05-29.md",
            [
                ("NO-GO", ["Hermes Phase 1", "NO-GO"]),
            ],
            "no Hermes Phase 1 status found",
        )
    )
    return gates


def snapshot(root: Path) -> SotSnapshot:
    root = root.resolve()
    handoff = resolve_latest_handoff(root)
    sources = required_sources(root)
    gates = collect_gates(root, handoff)
    warnings = list(handoff.warnings)
    warnings.extend(f"MISSING_SOURCE:{source.path}" for source in sources if not source.exists)
    return SotSnapshot(
        root=root.as_posix(),
        handoff=handoff,
        sources=sources,
        gates=gates,
        warnings=warnings,
    )


def main() -> int:
    parser = argparse.ArgumentParser(description="Read Single Brain local SoT state.")
    parser.add_argument("--root", default=".", help="Single Brain repo root")
    parser.add_argument("--json", action="store_true", help="emit JSON")
    args = parser.parse_args()

    result = snapshot(Path(args.root))
    payload = asdict(result)
    if args.json:
        print(json.dumps(payload, indent=2, sort_keys=True))
    else:
        print(f"root: {result.root}")
        print(f"latest_handoff: {result.handoff.selected or 'UNKNOWN'}")
        for gate in result.gates:
            print(f"{gate.gate}: {gate.status} ({gate.source})")
        for warning in result.warnings:
            print(f"WARNING: {warning}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
