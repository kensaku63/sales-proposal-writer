#!/usr/bin/env node
/**
 * slide_validator.mjs — PostToolUse hook for sales-proposal-writer slide outputs.
 *
 * Runs AFTER a write to slide/**\/*.html. PostToolUse cannot block the write
 * itself (the file is already on disk), so this hook only emits warnings
 * (exit code 1) that Claude is expected to read and fix on the next turn.
 *
 * Stdin: JSON payload from Claude Code.
 * Exit:
 *   0 — passed all checks
 *   1 — warning(s); Claude should fix on the next turn
 *   2 — reserved for catastrophic input errors (not used here, since we
 *       cannot meaningfully block after the write completed)
 */
import { readFileSync } from "node:fs";

function readStdin() {
  const buf = readFileSync(0, "utf8");
  return buf;
}

function check(text, filePath) {
  const issues = [];

  if (!/@page\s*\{[^}]*size\s*:\s*1920px\s+1080px/i.test(text)) {
    issues.push("missing @page { size: 1920px 1080px } — required for 1-slide-per-PDF-page layout");
  }
  if (!/<section[^>]*class\s*=\s*["'][^"']*\bslide\b[^"']*["']/i.test(text)) {
    issues.push("no <section class=\"slide ...\"> blocks found — slide structure expected");
  }
  if (!/page-break-after\s*:\s*always/i.test(text)) {
    issues.push("missing page-break-after: always — PDF pagination may collapse");
  }
  if (/\$\{[^}]+\}/.test(text) || /<\s*placeholder\s*>/i.test(text) || /\bTODO\b|\bFIXME\b|\bXXX\b/.test(text)) {
    issues.push("placeholders remain in slide HTML (${...}, <placeholder>, TODO/FIXME/XXX)");
  }
  if (/linear-gradient\(/i.test(text) && !/@media\s+print[\s\S]*?background\s*:\s*(?!linear-gradient)/i.test(text)) {
    issues.push("uses linear-gradient but no @media print solid-color fallback — covers will print muddy");
  }

  return issues;
}

function main() {
  let payload;
  try {
    payload = JSON.parse(readStdin());
  } catch {
    process.stderr.write("slide_validator: stdin JSON parse failed\n");
    return 1;
  }

  const ti = payload.tool_input ?? {};
  const filePath = (ti.file_path ?? ti.path ?? "").replace(/\\/g, "/");
  if (!filePath.startsWith("slide/") || !filePath.endsWith(".html")) {
    return 0;
  }

  // PostToolUse: the file should already exist on disk. Read it.
  let text = "";
  try {
    text = readFileSync(filePath, "utf8");
  } catch {
    process.stderr.write(`slide_validator: could not read ${filePath} after write\n`);
    return 1;
  }

  const issues = check(text, filePath);
  if (issues.length === 0) return 0;

  process.stderr.write(
    `slide_validator: ${filePath} — fix on next turn:\n  - ${issues.join("\n  - ")}\n`,
  );
  return 1;
}

process.exit(main());
