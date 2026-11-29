# Custom Skill Creation & Validation (`skill-creator`)

Use this workflow when designing, scaffolding, refactoring, testing, or packaging a new skill.

## 1. Choose Scope & Folder Location

- **Global Antigravity skill** (available in all workspaces on this machine):
  `~/.gemini/config/skills/<skill-name>/`
- **Project / team workspace skill** (checked into version control):
  `<workspace>/.agents/skills/<skill-name>/`
- **Portable repository skill** (publishable for `npx skills add` / `skills.sh`):
  `skills/<skill-name>/` or `.agents/skills/<skill-name>/`

Always create a dedicated folder named with **lowercase letters, digits, and hyphens** matching the `name` field in `SKILL.md`.

## 2. Standard Directory Layout

```text
<skill-name>/
├── SKILL.md          # Required: YAML frontmatter + concise core instructions
├── references/       # Optional: deep guides loaded on demand
├── scripts/          # Optional: deterministic CLI/automation helpers
├── examples/         # Optional: templates or worked examples
└── resources/        # Optional: static assets, schemas, or configs
```

## 3. Authoring Rules (`SKILL.md`)

1. **YAML Frontmatter (Required):**
   - `name`: lowercase hyphenated identifier matching the folder name (`my-skill`).
   - `description`: third-person summary stating **what** the skill does AND **when** the agent should trigger it. This is the only metadata loaded before activation, so make triggers explicit and unambiguous.
2. **Progressive Disclosure:**
   - Keep `SKILL.md` concise (ideally **under 200 lines**).
   - Move detailed checklists, schemas, and domain playbooks into `references/*.md` and link them cleanly using relative markdown links.
3. **Actionable Steps & Verification:**
   - State exact inputs, steps, failure modes, and how to verify success.
   - Avoid restating generic programming advice the agent already knows.

## 4. Scaffold, Test & Validate

1. **Scaffold the new folder** using [examples/skill-template.md](../examples/skill-template.md) or the helper script:
   ```powershell
   python "<skill-dir>/scripts/skill_tool.py" init <skill-name>
   ```
2. **Test any bundled scripts directly** on realistic sample inputs before declaring the skill finished.
3. **Validate structure, frontmatter, and links:**
   ```powershell
   python "<skill-dir>/scripts/skill_tool.py" validate "<path-to-skill-folder>"
   ```
4. **Security-audit** if sharing or adapting external scripts:
   ```powershell
   python "<skill-dir>/scripts/skill_tool.py" audit "<path-to-skill-folder>"
   ```
