#!/usr/bin/env python3
"""
JSON Validator Hook — PostToolUse
==================================
After any Edit or Write to a config/*.json file, validates the resulting
file is valid JSON. Outputs a warning to stderr if validation fails.

This runs as PostToolUse — it cannot block the edit (it already happened),
but it immediately alerts Claude that the JSON is broken so it can fix it
before moving on.
"""

import sys
import json
from pathlib import Path


def main():
    try:
        stdin_content = sys.stdin.read().strip()
        if not stdin_content:
            sys.exit(0)

        data = json.loads(stdin_content)

        tool_name = data.get("tool_name", "")
        tool_input = data.get("tool_input", {})

        # Only validate after Edit and Write
        if tool_name not in ("Edit", "Write"):
            sys.exit(0)

        # Get the file path that was edited
        file_path = tool_input.get("file_path", "")
        normalized = file_path.replace("\\", "/")

        # Only validate config/*.json files
        if "/config/" not in normalized or not normalized.endswith(".json"):
            sys.exit(0)

        # Validate the file is valid JSON
        target = Path(file_path)
        if not target.exists():
            sys.exit(0)

        try:
            with open(target, "r", encoding="utf-8") as f:
                json.load(f)
        except json.JSONDecodeError as e:
            # Output structured error so Claude sees it
            result = {
                "error": f"JSON VALIDATION FAILED: {target.name} has invalid JSON after edit. Error: {e}. Please fix immediately — n8n workflows consume this file."
            }
            print(json.dumps(result))
            sys.exit(1)

        sys.exit(0)

    except Exception:
        # Never crash on hook errors
        sys.exit(0)


if __name__ == "__main__":
    main()
