#!/usr/bin/env python3
"""Zero-dependency CLI helper for Antigravity and portable agent skills."""

from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Iterable
from urllib.parse import quote_plus

SKILL_NAME_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
MD_LINK_RE = re.compile(r"!?\[[^\]]*\]\(([^)]+)\)")
CODE_FENCE_RE = re.compile(r"```.*?```", re.DOTALL)

DEFAULT_GLOBAL_SKILLS_DIR = Path.home() / ".gemini" / "config" / "skills"
SCRIPT_DIR = Path(__file__).resolve().parent
TEMPLATE_PATH = SCRIPT_DIR.parent / "examples" / "skill-template.md"

AUDIT_EXTENSIONS = {".md", ".py", ".sh", ".ps1", ".js", ".mjs", ".ts", ".json"}
AUDIT_RULES: tuple[tuple[str, re.Pattern[str]], ...] = (
    (
        "pipe-to-shell",
        re.compile(r"(?:curl|wget|irm)\b[^\n|]*\|\s*(?:ba|z)?sh\b|\|\s*(?:iex|Invoke-Expression)\b", re.I),
    ),
    (
        "powershell-iex",
        re.compile(r"\b(?:Invoke-Expression|iex)\s*\(", re.I),
    ),
    (
        "dynamic-eval-exec",
        re.compile(r"(?<![.\w])(?:eval|exec|new\s+Function)\s*\("),
    ),
    (
        "base64-decode-exec",
        re.compile(r"(?:base64\s+-d|FromBase64String|atob\s*\().*(?:sh|bash|iex|exec|eval)", re.I),
    ),
    (
        "potential-hardcoded-secret",
        re.compile(r"(?:" + "sk-" + r"[A-Za-z0-9]{20,}|" + "ghp_" + r"[A-Za-z0-9]{30,}|" + "AK" + r"IA[0-9A-Z]{16})"),
    ),
)


def parse_frontmatter(text: str) -> tuple[dict[str, str], str]:
    """Parse YAML frontmatter block into a flat string dict and remaining body."""
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return {}, text

    end_idx = None
    for idx in range(1, len(lines)):
        if lines[idx].strip() == "---":
            end_idx = idx
            break
    if end_idx is None:
        return {}, text

    meta: dict[str, str] = {}
    fm_lines = lines[1:end_idx]
    i = 0
    while i < len(fm_lines):
        line = fm_lines[i]
        if not line.strip() or line.lstrip().startswith("#"):
            i += 1
            continue
        match = re.match(r"^([A-Za-z0-9_-]+)\s*:\s*(.*)$", line)
        if not match:
            i += 1
            continue
        key, raw_val = match.group(1), match.group(2).strip()
        if raw_val in (">", ">-", "|", "|-"):
            block: list[str] = []
            i += 1
            while i < len(fm_lines) and (fm_lines[i].startswith((" ", "\t")) or not fm_lines[i].strip()):
                block.append(fm_lines[i].strip())
                i += 1
            joiner = "\n" if raw_val.startswith("|") else " "
            meta[key] = joiner.join(part for part in block if part).strip()
            continue
        meta[key] = raw_val.strip("'\"")
        i += 1

    body = "\n".join(lines[end_idx + 1 :])
    return meta, body


def extract_relative_links(markdown: str) -> list[str]:
    """Extract non-external relative markdown link targets outside fenced code blocks."""
    cleaned = CODE_FENCE_RE.sub("", markdown)
    targets: list[str] = []
    for raw in MD_LINK_RE.findall(cleaned):
        target = raw.strip().split()[0].strip("<>")
        if not target or target.startswith("#"):
            continue
        if re.match(r"^[a-zA-Z][a-zA-Z0-9+.-]*:", target):
            continue
        targets.append(target.split("#", 1)[0].split("?", 1)[0])
    return targets


def discover_skill_dirs(root: Path) -> list[Path]:
    """Return sorted skill directories containing SKILL.md directly under root."""
    if not root.is_dir():
        return []
    return sorted(
        p for p in root.iterdir() if p.is_dir() and (p / "SKILL.md").is_file()
    )


def validate_skill_dir(target: Path) -> tuple[list[str], list[str], dict[str, str]]:
    """Validate skill structure, frontmatter, line count, and relative links."""
    skill_dir = target.parent if target.is_file() and target.name == "SKILL.md" else target
    skill_md = skill_dir / "SKILL.md"
    errors: list[str] = []
    warnings: list[str] = []

    if not skill_dir.is_dir():
        return [f"Directory does not exist: {skill_dir}"], warnings, {}
    if not skill_md.is_file():
        return [f"Missing required SKILL.md in {skill_dir}"], warnings, {}

    text = skill_md.read_text(encoding="utf-8")
    meta, body = parse_frontmatter(text)
    if not meta:
        errors.append("Missing or invalid YAML frontmatter block (`--- ... ---`).")

    name = meta.get("name", "").strip()
    desc = meta.get("description", "").strip()
    if not name:
        errors.append("Frontmatter missing required `name` field.")
    elif not SKILL_NAME_RE.match(name):
        errors.append(f"Invalid skill `name` '{name}': must be lowercase alphanumeric with hyphens.")
    elif name != skill_dir.name:
        warnings.append(f"Frontmatter `name` ('{name}') differs from folder name ('{skill_dir.name}').")

    if not desc:
        errors.append("Frontmatter missing required `description` field.")
    elif len(desc) < 25:
        warnings.append("`description` is very short; include both what it does and when to trigger it.")

    line_count = len(text.splitlines())
    if line_count > 200:
        warnings.append(f"SKILL.md is {line_count} lines (>200); consider moving details to references/.")

    for rel in extract_relative_links(body):
        resolved = (skill_dir / rel).resolve()
        if not resolved.exists():
            errors.append(f"Broken relative link in SKILL.md: '{rel}'")

    return errors, warnings, {"name": name, "description": desc, "lines": str(line_count)}


def audit_skill_dir(target: Path) -> list[dict[str, object]]:
    """Scan text files in a skill directory for risky shell or execution patterns."""
    root = target.parent if target.is_file() and target.name == "SKILL.md" else target
    if not root.exists():
        raise FileNotFoundError(f"Path not found: {root}")

    findings: list[dict[str, object]] = []
    files: Iterable[Path] = [root] if root.is_file() else sorted(root.rglob("*"))
    self_path = Path(__file__).resolve()

    for path in files:
        if not path.is_file() or path.suffix.lower() not in AUDIT_EXTENSIONS:
            continue
        if path.resolve() == self_path:
            continue
        try:
            lines = path.read_text(encoding="utf-8", errors="replace").splitlines()
        except OSError:
            continue
        for lineno, line in enumerate(lines, start=1):
            for rule_name, pattern in AUDIT_RULES:
                if pattern.search(line):
                    findings.append(
                        {
                            "file": str(path.relative_to(root) if root.is_dir() else path.name),
                            "line": lineno,
                            "rule": rule_name,
                            "snippet": line.strip()[:120],
                        }
                    )
    return findings


def cmd_list(args: argparse.Namespace) -> int:
    roots = [Path(args.dir).expanduser().resolve()]
    if args.workspace:
        roots.insert(0, Path(args.workspace).expanduser().resolve() / ".agents" / "skills")

    records: list[dict[str, str]] = []
    for root in roots:
        for skill_dir in discover_skill_dirs(root):
            text = (skill_dir / "SKILL.md").read_text(encoding="utf-8", errors="replace")
            meta, _ = parse_frontmatter(text)
            records.append(
                {
                    "name": meta.get("name", skill_dir.name),
                    "description": meta.get("description", ""),
                    "path": str(skill_dir),
                }
            )

    if args.json:
        print(json.dumps(records, indent=2))
        return 0

    if not records:
        print("No skills found.")
        return 0

    for item in records:
        desc = item["description"]
        short = (desc[:110] + "...") if len(desc) > 113 else desc
        print(f"- {item['name']} ({item['path']})")
        if short:
            print(f"  {short}")
    return 0


def cmd_init(args: argparse.Namespace) -> int:
    name = args.name.strip()
    if not SKILL_NAME_RE.match(name):
        print(f"Error: '{name}' must be lowercase alphanumeric with single hyphens.", file=sys.stderr)
        return 1

    base_dir = Path(args.dir).expanduser().resolve()
    skill_dir = base_dir / name
    if skill_dir.exists() and not args.force:
        print(f"Error: destination already exists: {skill_dir} (use --force to overwrite)", file=sys.stderr)
        return 1

    for sub in ("references", "scripts", "examples"):
        (skill_dir / sub).mkdir(parents=True, exist_ok=True)

    title = " ".join(part.capitalize() for part in name.split("-"))
    if TEMPLATE_PATH.is_file():
        template = TEMPLATE_PATH.read_text(encoding="utf-8")
        content = template.replace("replace-with-skill-name", name).replace("Replace With Skill Title", title)
    else:
        content = f"---\nname: {name}\ndescription: Describe what {name} does and when to trigger it.\n---\n\n# {title}\n"

    guide_path = skill_dir / "references" / "guide.md"
    if not guide_path.exists():
        guide_path.write_text(f"# {title} Reference Guide\n\nAdd detailed rules, schemas, and checklists here.\n", encoding="utf-8")

    (skill_dir / "SKILL.md").write_text(content, encoding="utf-8")
    print(f"Initialized skill '{name}' at {skill_dir}")
    return 0


def cmd_validate(args: argparse.Namespace) -> int:
    target = Path(args.path).expanduser().resolve()
    errors, warnings, info = validate_skill_dir(target)
    if args.json:
        print(json.dumps({"valid": not errors, "errors": errors, "warnings": warnings, "info": info}, indent=2))
        return 1 if errors else 0

    status = "VALID" if not errors else "INVALID"
    print(f"[{status}] {target} (lines: {info.get('lines', '?')})")
    for warn in warnings:
        print(f"  WARN: {warn}")
    for err in errors:
        print(f"  ERROR: {err}")
    return 1 if errors else 0


def cmd_audit(args: argparse.Namespace) -> int:
    target = Path(args.path).expanduser().resolve()
    try:
        findings = audit_skill_dir(target)
    except FileNotFoundError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    if args.json:
        print(json.dumps({"findings": findings, "clean": not findings}, indent=2))
        return 1 if (args.strict and findings) else 0

    if not findings:
        print(f"[CLEAN] No risky patterns detected in {target}")
        return 0

    print(f"[REVIEW] Found {len(findings)} potential pattern(s) in {target}:")
    for f in findings:
        print(f"  - {f['file']}:{f['line']} [{f['rule']}] {f['snippet']}")
    return 1 if args.strict else 0


def cmd_find(args: argparse.Namespace) -> int:
    query = " ".join(args.query).strip()
    if not query:
        print("Error: query cannot be empty.", file=sys.stderr)
        return 1

    search_url = f"https://www.skills.sh/?q={quote_plus(query)}"
    npx_path = shutil.which("npx")
    if args.url_only or not npx_path:
        print(f"skills.sh search: {search_url}")
        print(f"CLI command:      npx skills find {query}")
        return 0

    proc = subprocess.run([npx_path, "--yes", "skills", "find", query], check=False)
    if proc.returncode != 0:
        print(f"\nFallback search URL: {search_url}")
    return proc.returncode


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Manage, validate, audit, and discover agent skills.")
    sub = parser.add_subparsers(dest="command", required=True)

    p_list = sub.add_parser("list", help="List installed Antigravity skills.")
    p_list.add_argument("--dir", default=str(DEFAULT_GLOBAL_SKILLS_DIR), help="Global skills directory.")
    p_list.add_argument("--workspace", help="Optional workspace root containing .agents/skills.")
    p_list.add_argument("--json", action="store_true", help="Output JSON.")
    p_list.set_defaults(func=cmd_list)

    p_init = sub.add_parser("init", help="Scaffold a new skill folder.")
    p_init.add_argument("name", help="Lowercase hyphenated skill name.")
    p_init.add_argument("--dir", default=str(DEFAULT_GLOBAL_SKILLS_DIR), help="Target skills root directory.")
    p_init.add_argument("--force", action="store_true", help="Overwrite if folder already exists.")
    p_init.set_defaults(func=cmd_init)

    p_val = sub.add_parser("validate", help="Validate a skill directory and SKILL.md links.")
    p_val.add_argument("path", help="Path to skill folder or SKILL.md.")
    p_val.add_argument("--json", action="store_true", help="Output JSON.")
    p_val.set_defaults(func=cmd_validate)

    p_audit = sub.add_parser("audit", help="Scan a skill folder for risky shell/code patterns.")
    p_audit.add_argument("path", help="Path to skill folder.")
    p_audit.add_argument("--strict", action="store_true", help="Exit 1 if any findings are detected.")
    p_audit.add_argument("--json", action="store_true", help="Output JSON.")
    p_audit.set_defaults(func=cmd_audit)

    p_find = sub.add_parser("find", help="Search the open agent skills ecosystem via npx skills find.")
    p_find.add_argument("query", nargs="+", help="Search keywords.")
    p_find.add_argument("--url-only", action="store_true", help="Print search URL and CLI command without invoking npx.")
    p_find.set_defaults(func=cmd_find)

    return parser


def main() -> int:
    os.environ.setdefault("PYTHONIOENCODING", "utf-8")
    parser = build_parser()
    args = parser.parse_args()
    return int(args.func(args))


if __name__ == "__main__":
    raise SystemExit(main())
