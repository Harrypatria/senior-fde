#!/usr/bin/env node
// senior-fde installer — copies the 11 Agent Skills + harness context files
// into the current working directory. Zero dependencies, stdlib Node only.
//
//   npx github:Harrypatria/senior-fde            # install
//   npx github:Harrypatria/senior-fde install    # install (explicit)
//   npx github:Harrypatria/senior-fde --help

import { readFileSync, writeFileSync, mkdirSync, readdirSync, statSync, lstatSync, existsSync, symlinkSync, realpathSync, unlinkSync } from "node:fs";
import { join, dirname, resolve, relative } from "node:path";
import { fileURLToPath } from "node:url";

const HERE = dirname(fileURLToPath(import.meta.url));
const DEFAULT_SOURCE = resolve(HERE, "..");
const USAGE = `senior-fde installer

Usage:
  npx github:Harrypatria/senior-fde [install] [--target DIR] [--source DIR] [--force]
  npx github:Harrypatria/senior-fde --help
  npx github:Harrypatria/senior-fde --version

Installs into the current working directory (or --target):
  skills/              11 Agent Skills (SKILL.md + scripts + references)
  .claude/skills/      mirror for Claude Code
  .agents/skills/      mirror for Codex / Cursor / OpenCode / Copilot
  AGENTS.md, GEMINI.md, .claude-plugin/, .codex-plugin/, .cursor-plugin/, gemini-extension.json

Flags:
  --target DIR    install destination (default: current working directory)
  --source DIR    source repo (default: the directory this script ships from)
  --force         overwrite any existing files at the destination
  --help          print this help
  --version       print installer version
`;

function parseArgs(argv) {
  const args = { command: "install", target: process.cwd(), source: DEFAULT_SOURCE, force: false };
  for (let i = 0; i < argv.length; i++) {
    const a = argv[i];
    if (a === "--help" || a === "-h") args.command = "help";
    else if (a === "--version" || a === "-v") args.command = "version";
    else if (a === "--force") args.force = true;
    else if (a === "--target") args.target = resolve(argv[++i]);
    else if (a === "--source") args.source = resolve(argv[++i]);
    else if (!a.startsWith("--")) args.command = a;
  }
  return args;
}

function copyTree(src, dst, force) {
  const st = statSync(src);
  if (st.isDirectory()) {
    mkdirSync(dst, { recursive: true });
    for (const entry of readdirSync(src)) {
      if (entry === "node_modules" || entry === "__pycache__" || entry === ".git") continue;
      copyTree(join(src, entry), join(dst, entry), force);
    }
  } else {
    if (existsSync(dst) && !force) return 0;
    writeFileSync(dst, readFileSync(src));
    return 1;
  }
  return 0;
}

function countFiles(dir) {
  let n = 0;
  for (const entry of readdirSync(dir)) {
    const p = join(dir, entry);
    const st = statSync(p);
    if (st.isDirectory()) n += countFiles(p);
    else n += 1;
  }
  return n;
}

function mirror(target, srcSkills, force) {
  for (const dir of [".claude/skills", ".agents/skills"]) {
    const mirrorPath = join(target, dir);
    mkdirSync(dirname(mirrorPath), { recursive: true });
    if (existsSync(mirrorPath)) {
      // Already our symlink: nothing to do. Otherwise it holds the user's own skills: add ours beside them.
      if (realpathSync(mirrorPath) !== realpathSync(srcSkills)) copyTree(srcSkills, mirrorPath, force);
      continue;
    }
    // A broken link left by an install in a folder that was later moved.
    try {
      if (lstatSync(mirrorPath).isSymbolicLink()) unlinkSync(mirrorPath);
    } catch {}
    try {
      symlinkSync(relative(dirname(mirrorPath), srcSkills), mirrorPath, "dir");
    } catch {
      copyTree(srcSkills, mirrorPath, true);
    }
  }
}

function install(args) {
  const { source, target, force } = args;
  if (!existsSync(join(source, "skills"))) {
    console.error(`[FAIL] source has no skills/ at ${source}`);
    process.exit(1);
  }
  const items = [
    "skills",
    "AGENTS.md",
    "GEMINI.md",
    ".claude-plugin",
    ".codex-plugin",
    ".cursor-plugin",
    "gemini-extension.json",
  ];
  let copied = 0;
  for (const item of items) {
    const srcPath = join(source, item);
    if (!existsSync(srcPath)) continue;
    const dstPath = join(target, item);
    copyTree(srcPath, dstPath, force);
    const st = statSync(srcPath);
    copied += st.isDirectory() ? countFiles(srcPath) : 1;
  }
  mirror(target, join(target, "skills"), force);
  console.log(`[OK] senior-fde installed into ${target}`);
  console.log(`     skills=${readdirSync(join(target, "skills")).filter(d => d.startsWith("senior-fde") || d === "using-senior-fde").length}  files_touched=${copied}`);
  console.log(`     mirrors: .claude/skills, .agents/skills`);
  console.log(`\nNext: open your agent harness and ask it to invoke \`using-senior-fde\`.`);
}

function version(source) {
  try {
    const pkg = JSON.parse(readFileSync(join(source, "package.json"), "utf8"));
    console.log(pkg.version);
  } catch {
    console.log("unknown");
  }
}

const args = parseArgs(process.argv.slice(2));
if (args.command === "help") process.stdout.write(USAGE);
else if (args.command === "version") version(args.source);
else if (args.command === "install") install(args);
else { console.error(`Unknown command: ${args.command}\n`); process.stdout.write(USAGE); process.exit(1); }
