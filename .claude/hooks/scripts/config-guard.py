#!/usr/bin/env python3
"""
Config Guard Hook — PreToolUse
===============================
Blocks edits to sensitive config files without explicit confirmation.
Outputs JSON decision to stdout for Claude Code to consume.

Protected files:
  - config/agent_clearance_lookup.json  (agent access control)
  - config/sensitivity_levels.md        (data classification tiers)

When Claude attempts to Edit or Write these files, this hook outputs
{"decision": "block", "reason": "..."} which prevents the tool from executing.
"""

import sys
import json

# Files that require extra caution
PROTECTED_FILES = [
    "config/agent_clearance_lookup.json",
    "config/sensitivity_levels.md",
]

def main():
    try:
        stdin_content = sys.stdin.read().strip()
        if not stdin_content:
            sys.exit(0)

        data = json.loads(stdin_content)

        tool_name = data.get("tool_name", "")
        tool_input = data.get("tool_input", {})

        # Only guard Edit and Write tools
        if tool_name not in ("Edit", "Write"):
            sys.exit(0)

        # Get the file path being edited
        file_path = tool_input.get("file_path", "")

        # Normalize path separators for cross-platform matching
        normalized = file_path.replace("\\", "/")

        # Check if the target file matches any protected path
        for protected in PROTECTED_FILES:
            if normalized.endswith(protected):
                result = {
                    "decision": "block",
                    "reason": (
                        f"SECURITY GUARD: '{protected}' controls agent access tiers "
                        f"and data classification. An accidental edit could grant agents "
                        f"access to restricted data. Please confirm you intend to modify "
                        f"this file by asking the user first."
                    )
                }
                print(json.dumps(result))
                sys.exit(0)

        # Not a protected file — allow
        sys.exit(0)

    except Exception:
        # Never block Claude on hook errors
        sys.exit(0)


if __name__ == "__main__":
    main()
