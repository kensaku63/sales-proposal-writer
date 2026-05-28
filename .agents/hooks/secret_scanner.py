#!/usr/bin/env python3
"""Secret scanner hook for sales-proposal-writer.

Reads Claude Code hook payload from stdin (JSON), inspects the write target,
and returns:

- exit 0: pass
- exit 1: warn but allow
- exit 2: block (writes a stderr message Claude must show)

Path policy:
- slide/**, qa/**, competition/**: strict block on detected secrets / PII
- hearing/**, proposal/**: warn only (context-dependent, may contain real customer info)
- knowledge/**: warn only

Detected patterns (initial set, refine in pilot):
- OpenAI / Anthropic style API keys (sk-..., sk-proj-...)
- AWS access key ID (AKIA[0-9A-Z]{16})
- JWT (eyJ...)
- emails
- phone numbers (Japanese mobile / landline)
"""
import json
import re
import sys
from pathlib import Path

STRICT_PATHS = ("slide/", "qa/", "competition/")
WARN_PATHS = ("hearing/", "proposal/", "knowledge/")

PATTERNS = [
    ("openai_or_anthropic_key", re.compile(r"sk-(?:proj-)?[A-Za-z0-9_-]{20,}")),
    ("aws_access_key", re.compile(r"AKIA[0-9A-Z]{16}")),
    ("jwt", re.compile(r"eyJ[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+")),
    ("email", re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")),
    ("phone_jp", re.compile(r"(?<![0-9])(0[5789]0[-\s]?\d{4}[-\s]?\d{4})(?![0-9])")),
]


def detect(text: str):
    hits = []
    for name, pat in PATTERNS:
        for m in pat.finditer(text or ""):
            hits.append((name, m.group(0)))
    return hits


def main() -> int:
    try:
        payload = json.load(sys.stdin)
    except json.JSONDecodeError:
        # If we can't parse, fail-open (warn only). Do not block legit work
        # on a malformed payload.
        print("secret_scanner: stdin JSON parse failed", file=sys.stderr)
        return 1

    tool_input = payload.get("tool_input") or {}
    # Write / Edit / MultiEdit all carry file_path
    file_path = tool_input.get("file_path") or tool_input.get("path") or ""
    # Collect the candidate content from Write / Edit / MultiEdit shapes
    chunks = []
    if "content" in tool_input:
        chunks.append(tool_input["content"] or "")
    if "new_string" in tool_input:
        chunks.append(tool_input["new_string"] or "")
    for edit in tool_input.get("edits") or []:
        if isinstance(edit, dict) and "new_string" in edit:
            chunks.append(edit["new_string"] or "")
    text = "\n".join(chunks)

    if not text:
        return 0

    hits = detect(text)
    if not hits:
        return 0

    p = file_path.replace("\\", "/")
    strict = any(seg in p for seg in STRICT_PATHS)
    warn = any(seg in p for seg in WARN_PATHS)

    summary = ", ".join(sorted({name for name, _ in hits}))
    if strict:
        print(
            f"secret_scanner: blocking write to {file_path} — detected: {summary}. "
            "Replace real values with placeholders or move to ~/aachat/.state/env.toml.",
            file=sys.stderr,
        )
        return 2
    if warn:
        print(
            f"secret_scanner: warning on {file_path} — detected: {summary}. "
            "Acceptable inside hearing/ proposal/ if it is the customer's own info, "
            "but never copy to slide/ qa/ competition/.",
            file=sys.stderr,
        )
        return 1
    # Outside the known paths — warn, do not block.
    print(
        f"secret_scanner: warning on {file_path} — detected: {summary}.",
        file=sys.stderr,
    )
    return 1


if __name__ == "__main__":
    sys.exit(main())
