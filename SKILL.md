---
name: agent-workflows
description: >-
  Unified agent workflow toolkit combining skill discovery and trust vetting
  (find-skills), custom skill authoring and validation (skill-creator), structured
  ideation and problem decomposition (brainstorming), hypothesis-driven root-cause
  debugging (systematic-debugging), and visual/DOM browser automation and UI
  verification (agent-browser / browser-use). Use when the user asks "how do I do X",
  "find a skill for X", "can you do X", wants to extend agent capabilities, build
  or validate a custom skill, plan an architecture or feature, debug an issue
  methodically, or test and inspect a live web page in a browser.
---

# Agent Workflows

A modular workflow toolkit that integrates open-ecosystem skill discovery with structured planning, skill authoring, root-cause debugging, and browser verification.

## When to Use This Skill

Activate the relevant workflow mode when the user:

- Asks **"how do I do X"**, **"find a skill for X"**, or **"is there a skill for X"**
- Asks **"can you do X"** for a specialized domain (design, testing, deployment, docs, security)
- Wants to **extend agent capabilities** or browse tools, templates, and workflows
- Wants to **create, package, validate, or audit** their own `SKILL.md` skill
- Needs **structured ideation and decomposition** before implementing a complex feature
- Hits a bug or regression requiring **hypothesis-driven debugging** instead of trial-and-error edits
- Needs **live browser automation, scraping, form interaction, or visual UI verification**

## Workflow Router

Pick the workflow mode matching the task and read its reference guide before acting:

| Mode | Purpose | Reference | Helper Command |
| :--- | :--- | :--- | :--- |
| **1. Skill Discovery** (`find-skills`) | Search `skills.sh` / CLI, vet popularity & security audits, recommend/install | [references/skill-discovery.md](references/skill-discovery.md) | `python "<skill-dir>/scripts/skill_tool.py" find "<query>"` |
| **2. Skill Creation** (`skill-creator`) | Scaffold, author, validate, and test portable or Antigravity skills | [references/skill-creation.md](references/skill-creation.md) | `python "<skill-dir>/scripts/skill_tool.py" init <name>` |
| **3. Brainstorming** (`brainstorming`) | Clarify constraints, compare options, decompose into atomic steps | [references/brainstorming-and-debugging.md](references/brainstorming-and-debugging.md) | — |
| **4. Systematic Debugging** (`systematic-debugging`) | Observe → hypothesize → test one change → verify & prevent regression | [references/brainstorming-and-debugging.md](references/brainstorming-and-debugging.md) | — |
| **5. Browser Automation** (`agent-browser` / `browser-use`) | Navigate, interact visually/via DOM, capture screenshots, verify UI | [references/browser-automation.md](references/browser-automation.md) | — |

## Core Guardrails

1. **Vet before installing third-party skills:** Check `skills.sh` leaderboard metrics first (prefer **1K+ installs**, strong GitHub stars, and official or well-known publishers such as Vercel, Anthropic, obra, or mattpocock), confirm security audit status (e.g., Gen Agent Trust Hub, Socket, Snyk), and inspect downloaded files with `skill_tool.py audit <dir>` before trusting scripts.
2. **Keep skills lean (progressive disclosure):** Keep `SKILL.md` focused on triggers, core workflow, and links; place detailed procedures in `references/` and deterministic steps in `scripts/`.
3. **Never patch blindly when debugging:** Reproduce the failure, inspect actual logs/state, state a falsifiable hypothesis, test one change, and verify the full fix.
4. **Never guess live UI state:** Open and verify web apps visually and structurally in a browser rather than assuming a layout or flow works.

## Local Helper CLI (`scripts/skill_tool.py`)

Zero-dependency Python 3 utility for managing and verifying skills:

```powershell
# List globally installed Antigravity skills
python "<skill-dir>/scripts/skill_tool.py" list

# Scaffold a new skill folder (defaults to ~/.gemini/config/skills/<name>)
python "<skill-dir>/scripts/skill_tool.py" init my-new-skill

# Validate frontmatter, structure, line budget, and relative links
python "<skill-dir>/scripts/skill_tool.py" validate "<skill-folder>"

# Audit a third-party skill folder for risky shell/code patterns before use
python "<skill-dir>/scripts/skill_tool.py" audit "<skill-folder>"

# Search skills.sh via the Skills CLI (npx skills find)
python "<skill-dir>/scripts/skill_tool.py" find "browser testing"
```

## Reference & Example Index

- **Skill discovery, quality scoring & `npx skills` CLI:** [references/skill-discovery.md](references/skill-discovery.md)
- **Skill scaffolding, frontmatter spec & validation:** [references/skill-creation.md](references/skill-creation.md)
- **Brainstorming & systematic debugging loops:** [references/brainstorming-and-debugging.md](references/brainstorming-and-debugging.md)
- **Browser automation & visual verification guide:** [references/browser-automation.md](references/browser-automation.md)
- **Starter `SKILL.md` template:** [examples/skill-template.md](examples/skill-template.md)
