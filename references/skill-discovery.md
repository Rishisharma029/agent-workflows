# Skill Discovery & Vetting (`find-skills`)

Use this workflow whenever a user wants to discover, evaluate, or install capabilities from the open agent skills ecosystem (`skills.sh`, GitHub skill packs, or community registries).

## 1. Identify Domain & Search Intent

Translate the user's request ("how do I do X", "can you do X", "find a skill for X") into 1–3 concise domain keywords (for example: `react`, `testing`, `browser`, `debugging`, `deployment`, `pdf`, `design`).

## 2. Check Leaderboard & CLI Sources

1. **Check the `skills.sh` leaderboard first** (`https://www.skills.sh/`) for battle-tested, high-adoption skills in that topic (such as `Agent workflows`).
2. **Search via the Skills CLI** (`npx skills`) or helper wrapper:
   ```powershell
   npx skills find [query]
   # or via the local helper:
   python "<skill-dir>/scripts/skill_tool.py" find "[query]"
   ```
3. **Inspect before adopting** when pulling from GitHub or registries:
   - Read the skill's `SKILL.md` and check any scripts under `scripts/`.
   - Run a local hygiene scan on downloaded folders:
     ```powershell
     python "<skill-dir>/scripts/skill_tool.py" audit "<downloaded-skill-dir>"
     ```

## 3. Quality, Reputation & Security Rubric

Before recommending any external skill to the user, verify and report:

| Criterion | What to Prefer | Why It Matters |
| :--- | :--- | :--- |
| **Install Count** | **1K+ installs** (higher is stronger proof of real-world usage) | Filters out untested one-off experiments |
| **Source Reputation** | Official / well-known maintainers (`vercel-labs`, `anthropics`, `obra`, `mattpocock`, `remotion-dev`, `browser-use`) | Reduces maintenance abandonment and prompt-injection risk |
| **GitHub Stars & Recency** | Active repository with verifiable star count and clear license | Indicates community vetting |
| **Security Audits** | Passing status on **Gen Agent Trust Hub**, **Socket**, and **Snyk** (listed on `skills.sh` skill pages) | Flags supply-chain, exfiltration, or unsafe command patterns |

## 4. Installing Skills Safely

- **Interactive / Skills CLI install:**
  ```powershell
  npx skills add <owner/repo> --skill <skill-name>
  # Example:
  npx skills add https://github.com/vercel-labs/skills --skill find-skills
  ```
- **Global Antigravity install target:** Place verified standalone skill folders under `~/.gemini/config/skills/<skill-name>/` (for all workspaces) or `<workspace>/.agents/skills/<skill-name>/` (project-scoped).
- Always present **2–3 best options** with: skill name, repository/publisher, approximate installs/stars, audit status, what it enables, and the exact install command.
