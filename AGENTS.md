# Project Development Guidelines (`AGENTS.md`)

## 1. Project Commands & Toolchain

- **Build (Full Pipeline):** `uv run cz-toponymy all`
- **Build (Web App):** `npm.cmd --prefix web run build` (on Linux/macOS/CI: `npm --prefix web run build`)
- **Test:** `uv run pytest`
- **Lint & Format:** `uv run ruff check --fix . && uv run ruff format .`
- **Type Check (Web):** `npm.cmd --prefix web run typecheck` (on Linux/macOS/CI: `npm --prefix web run typecheck`)

---

## 2. Core Operating Principles
- **Read Before Write**: Inspect existing project files, types, and dependencies before modifying code. Never guess API signatures or parameters.
- **Scope Discipline (YAGNI)**: Keep diffs minimal. Only touch files required for the task. Preserve existing docstrings, comments, and architecture.
- **Secrets Safety**: NEVER commit `.env`, credentials, or private keys. Always check `.gitignore`.
- **Self-Correction**: Never suppress or delete failing tests. After 3 failed fix attempts, stop and ask the user for guidance.

---

## 3. Git Workflow & Quality Gates
- **Branch Protection**: NEVER commit, merge, or push directly to `main` or `master`. Work on dedicated branches (`feature/<slug>`, `fix/<slug>`, `chore/<slug>`).
- **Agent Commit Identity**: NEVER commit under the human's personal name/email. In Antigravity, `safety-guard` injects the agent identity automatically; in other editors, pass `-c "user.name=Antigravity Agent" -c "user.email=antigravity-agent@users.noreply.github.com"` to `git commit`.
- **Commit Standards**: Conventional Commits (`feat:`, `fix:`, `refactor:`, `test:`, `chore:`). Commits must be atomic and pass builds.
- **Pre-Commit Gate**: Verify linters, type checks, and tests pass before staging or opening a PR. Remove temporary debug statements.

---

## 4. Key Workflows (On-Demand Skills)
- **Opening a Pull Request**: Follow the `git-pr` skill. Run verification gate, push feature branch, open a **Draft** PR, run independent `pr-reviewer` review/rework loop (max 3 rounds), and promote to *Ready for review*.
- **Strict Human-Only PR Gate**: NEVER approve (`gh pr review --approve`) or merge (`gh pr merge`) Pull Requests, nor delete remote branches. Approving and merging PRs is strictly reserved for humans.
