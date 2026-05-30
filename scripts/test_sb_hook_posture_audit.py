from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import sb_hook_posture_audit


class HookPostureAuditTests(unittest.TestCase):
    def test_enabled_codex_hooks_surface_drift_against_adr_0008(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / ".codex" / "hooks" / "config").mkdir(parents=True)
            (root / "docs" / "adr").mkdir(parents=True)
            (root / ".codex" / "hooks.json").write_text(
                json.dumps({"hooks": {"Stop": [{"hooks": []}]}}),
                encoding="utf-8",
            )
            (root / ".codex" / "hooks" / "config" / "hooks-config.json").write_text(
                json.dumps({"disableStopHook": False}),
                encoding="utf-8",
            )
            (root / "docs" / "adr" / "0008-hook-reenablement-deferred-pre-build-gate-fail.md").write_text(
                "**Status:** Accepted\n",
                encoding="utf-8",
            )
            (root / "CLAUDE.md").write_text("Hooks deliberately not installed pending ADR-0008\n", encoding="utf-8")

            result = sb_hook_posture_audit.audit(root)

            self.assertEqual(result.status, "DRIFT")
            self.assertIn("Stop", result.codex_hooks_enabled)


if __name__ == "__main__":
    unittest.main()
