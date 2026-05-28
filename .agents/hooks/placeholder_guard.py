#!/usr/bin/env python3
"""Placeholder guard for sales-proposal-writer.

Blocks writes that leave placeholder markers behind in artifacts that are
about to be shown to a customer.

Reads Claude Code hook payload from stdin (JSON).

Exit codes:
- 0: pass
- 1: warn but allow
- 2: block

Policy:
- slide/**/*.html  → strict block if placeholders remain
- proposal/**.md with status: final → strict block
- everything else → warn only
"""
import json
import re
import sys

PLACEHOLDER_PATTERNS = [
    re.compile(r"\$\{[^}]+\}"),
    re.compile(r"<\s*placeholder\s*>", re.IGNORECASE),
    re.compile(r"\bTODO\b"),
    re.compile(r"\bFIXME\b"),
    re.compile(r"\bXXX\b"),
    re.compile(r"（要確認）"),
    re.compile(r"（追って）"),
]


def find_placeholders(text: str):
    hits = []
    for pat in PLACEHOLDER_PATTERNS:
        for m in pat.finditer(text or ""):
            hits.append(m.group(0))
    return hits


def looks_final(text: str) -> bool:
    return bool(re.search(r"^\s*status\s*:\s*final\b", text or "", re.MULTILINE))


def main() -> int:
    try:
        payload = json.load(sys.stdin)
    except json.JSONDecodeError:
        print("placeholder_guard: stdin JSON parse failed", file=sys.stderr)
        return 1

    tool_input = payload.get("tool_input") or {}
    file_path = (tool_input.get("file_path") or tool_input.get("path") or "").replace("\\", "/")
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

    hits = find_placeholders(text)
    if not hits:
        return 0

    sample = ", ".join(sorted(set(hits))[:5])
    is_slide_html = file_path.startswith("slide/") and file_path.endswith(".html")
    is_proposal_final = file_path.startswith("proposal/") and looks_final(text)

    if is_slide_html or is_proposal_final:
        print(
            f"placeholder_guard: blocking write to {file_path} — placeholders remain: {sample}. "
            "Replace with real customer values before final.",
            file=sys.stderr,
        )
        return 2

    print(
        f"placeholder_guard: warning on {file_path} — placeholders present: {sample}.",
        file=sys.stderr,
    )
    return 1


if __name__ == "__main__":
    sys.exit(main())
