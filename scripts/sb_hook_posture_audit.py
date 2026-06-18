"""Read-only audit for Single Brain hook posture."""

from __future__ import annotations

import argparse
import json
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any


@dataclass(frozen=True)
class HookPosture:
    status: str
    codex_hooks_configured: list[str]
    codex_hooks_enabled: list[str]
    adr_0008_status: str
    claude_hookless_line_present: bool
    issues: list[str]


def _load_json(path: Path) -> dict[str, Any]:
    if not path.exists():
        return {}
    return json.loads(path.read_text(encoding="utf-8"))


def audit(root: Path) -> HookPosture:
    root = root.resolve()
    hooks_json = _load_json(root / ".codex" / "hooks.json")
    hooks_config = _load_json(root / ".codex" / "hooks" / "config" / "hooks-config.json")
    configured = sorted((hooks_json.get("hooks") or {}).keys())
    enabled: list[str] = []
    for name in configured:
        disable_key = f"disable{name}Hook"
        if hooks_config.get(disable_key) is False:
            enabled.append(name)

    adr = root / "docs" / "adr" / "0008-hook-reenablement-deferred-pre-build-gate-fail.md"
    adr_text = adr.read_text(encoding="utf-8", errors="replace") if adr.exists() else ""
    adr_status = "ACCEPTED" if "**Status:** Accepted" in adr_text else "UNKNOWN"
    claude = root / "CLAUDE.md"
    claude_text = claude.read_text(encoding="utf-8", errors="replace") if claude.exists() else ""
    hookless_line = "Hooks deliberately not installed" in claude_text and "ADR-0008" in claude_text

    issues: list[str] = []
    if adr_status == "ACCEPTED" and enabled:
        issues.append("CODEX_HOOKS_ENABLED_WHILE_ADR_0008_DEFERS_CLAUDE_HOOK_REENABLEMENT")
    if not hookless_line:
        issues.append("CLAUDE_HOOKLESS_DISCOVERABILITY_LINE_MISSING")

    status = "DRIFT" if issues else "PASS"
    return HookPosture(status, configured, enabled, adr_status, hookless_line, issues)


def main() -> int:
    parser = argparse.ArgumentParser(description="Audit local hook posture without changing hooks.")
    parser.add_argument("--root", default=".")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()

    result = audit(Path(args.root))
    if args.json:
        print(json.dumps(asdict(result), indent=2, sort_keys=True))
    else:
        print(f"status: {result.status}")
        print(f"codex_hooks_configured: {', '.join(result.codex_hooks_configured) or 'none'}")
        print(f"codex_hooks_enabled: {', '.join(result.codex_hooks_enabled) or 'none'}")
        for issue in result.issues:
            print(f"ISSUE: {issue}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
