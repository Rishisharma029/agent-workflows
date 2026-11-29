# Agent Workflows

A modular AI agent skill combining open-ecosystem skill discovery and trust vetting, custom skill authoring and validation, structured brainstorming, systematic root-cause debugging, and browser verification.

## Capabilities

1. **Skill Discovery & Vetting (`find-skills`)** — Discover skills across `skills.sh` and `npx skills find`, prioritize 1K+ install / reputable-publisher packages, and verify security audits before installing.
2. **Custom Skill Authoring (`skill-creator`)** — Scaffold, structure, and validate portable `SKILL.md` packages (`references/`, `scripts/`, `examples/`).
3. **Structured Brainstorming (`brainstorming`)** — Clarify constraints, decompose problems, and compare approaches before writing code.
4. **Systematic Debugging (`systematic-debugging`)** — Observe -> Hypothesize -> Test one variable -> Verify root causes.
5. **Browser Automation & Verification (`agent-browser` / `browser-use`)** — Navigate, inspect live DOM/console health, and visually verify UIs.

## Installation

Install with the Skills CLI:

```bash
npx skills add https://github.com/Rishisharma029/agent-workflows
```

Or copy this folder directly into your global or project skills directory:

- Global Antigravity: `~/.gemini/config/skills/agent-workflows/`
- Project workspace: `<workspace>/.agents/skills/agent-workflows/`

## Helper CLI (`scripts/skill_tool.py`)

Requires Python 3.10+ (zero external pip dependencies):

```bash
python scripts/skill_tool.py list
python scripts/skill_tool.py init my-new-skill
python scripts/skill_tool.py validate ./path/to/skill
python scripts/skill_tool.py audit ./path/to/skill --strict
python scripts/skill_tool.py find "browser testing"
```

## Repository Structure

```text
agent-workflows/
├── SKILL.md
├── examples/
│   └── skill-template.md
├── references/
│   ├── brainstorming-and-debugging.md
│   ├── browser-automation.md
│   ├── skill-creation.md
│   └── skill-discovery.md
└── scripts/
    └── skill_tool.py
```
