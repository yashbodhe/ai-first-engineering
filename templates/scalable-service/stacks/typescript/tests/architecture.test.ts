// Architecture rules, enforced as tests (see docs/ARCHITECTURE.md).
// 1. A module imports another module only through its public API (`../<other>/index.ts`).
// 2. Domain code imports nothing with side effects and never reads the clock or randomness.
// The test fails if it scans nothing: a check that checks nothing must not pass.
import assert from "node:assert/strict";
import { readdirSync, readFileSync } from "node:fs";
import { dirname, join, relative, resolve, sep } from "node:path";
import { test } from "node:test";
import { fileURLToPath } from "node:url";

const MODULES_ROOT = resolve(dirname(fileURLToPath(import.meta.url)), "../src/modules");
const IMPORT_RE = /(?:import|export)\s[^'"]*?from\s+["']([^"']+)["']|import\(\s*["']([^"']+)["']\s*\)/g;
const SIDE_EFFECTS = /^(node:)?(fs|net|http|https|child_process|dgram|dns|tls|worker_threads|crypto)(\/|$)/;
const IMPURE_CALLS = /\b(Date\.now|new Date\(\s*\)|Math\.random|process\.env|fetch)\b/;

function sourceFiles(dir: string): string[] {
  return readdirSync(dir, { withFileTypes: true }).flatMap((entry) => {
    const full = join(dir, entry.name);
    if (entry.isDirectory()) return sourceFiles(full);
    return entry.name.endsWith(".ts") && !entry.name.endsWith(".test.ts") ? [full] : [];
  });
}

function moduleOf(file: string): string {
  return relative(MODULES_ROOT, file).split(sep)[0] ?? "";
}

function importsOf(file: string): Array<{ line: number; target: string }> {
  return readFileSync(file, "utf8")
    .split("\n")
    .flatMap((text, i) =>
      [...text.matchAll(IMPORT_RE)].map((m) => ({ line: i + 1, target: m[1] ?? m[2] ?? "" })),
    );
}

const files = sourceFiles(MODULES_ROOT);

test("architecture test found modules to check", () => {
  assert.ok(new Set(files.map(moduleOf)).size >= 1, `no modules found under ${MODULES_ROOT}`);
});

test("modules import each other only through their public index.ts", () => {
  const violations: string[] = [];
  for (const file of files) {
    for (const { line, target } of importsOf(file)) {
      if (!target.startsWith(".")) continue;
      const resolved = resolve(dirname(file), target);
      const rel = relative(MODULES_ROOT, resolved);
      if (rel.startsWith("..")) continue;
      const [targetModule, ...rest] = rel.split(sep);
      if (targetModule !== moduleOf(file) && !(rest.length === 1 && rest[0] === "index.ts")) {
        violations.push(`${relative(MODULES_ROOT, file)}:${line} imports ${target}`);
      }
    }
  }
  assert.deepEqual(violations, [], "import other modules via ../<name>/index.ts only");
});

test("domain code is free of side effects", () => {
  const domainFiles = files.filter((f) => relative(MODULES_ROOT, f).split(sep).includes("domain"));
  assert.ok(domainFiles.length > 0, "no domain/ files found: check the path");
  const violations: string[] = [];
  for (const file of domainFiles) {
    for (const { line, target } of importsOf(file)) {
      if (SIDE_EFFECTS.test(target)) violations.push(`${relative(MODULES_ROOT, file)}:${line} imports ${target}`);
    }
    readFileSync(file, "utf8")
      .split("\n")
      .forEach((text, i) => {
        if (IMPURE_CALLS.test(text)) violations.push(`${relative(MODULES_ROOT, file)}:${i + 1} calls ${text.trim()}`);
      });
  }
  assert.deepEqual(violations, [], "domain/ must stay pure; inject I/O, clock and randomness");
});
