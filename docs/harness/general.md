# istack in General Agent Harnesses

Use this guide when running istack (pstack) in any Agent Skills–compatible harness (OpenCode, Pi, Antigravity, Cursor, Gemini CLI, Windsurf, or custom harnesses). For detailed tool-by-tool tables, also see:

- [Hermes Agent adapter](./hermes.md)
- [OpenAI Codex adapter](./codex.md)
- [Claude Code adapter](./claude-code.md)

## Quick Mapping Matrix

| Capability | Hermes | Codex | Claude Code | OpenCode | Pi | Cursor |
| --- | --- | --- | --- | --- | --- | --- |
| Subagent tool | `delegate_task` | `spawn_agent` + `wait_agent` | `Agent` | `task` | *(none; run sequentially)* | `Task` |
| General subagent | *(default)* | *(default)* | `general-purpose` | `general` | *(inline)* | `generalPurpose` |
| Read-only subagent | instruction + `git status` check | instruction + `git status` check | `Explore` + `git status` check | `explore` / instruction | *(inline)* | `readonly: true` |
| Structured questions | `clarify` | `request_user_input` / plain text | `AskUserQuestion` | `question` | plain text | `AskQuestion` |
| Checklist / todos | `todo_list` | `update_plan` | `TodoWrite` | `todowrite` | in-reply list | todolist |
| Parallel isolation | `git worktree add` | `git worktree add` | `isolation: "worktree"` | `git worktree add` | `git worktree add` | `environment: "cloud"` / worktree |
| Model settings file | `~/.hermes/istack-models.md` | `~/.agents/istack-models.md` | `~/.claude/rules/istack-models.md` | `~/.agents/istack-models.md` | `~/.agents/istack-models.md` | `~/.cursor/rules/pstack-models.mdc` |
| Project skills dir | `.hermes/skills/` or `.agents/skills/` | `.agents/skills/` | `.claude/skills/` | `.agents/skills/` | `.pi/skills/` | `.cursor/skills/` |
| User skills dir | `~/.hermes/skills/` | `~/.agents/skills/` | `~/.claude/skills/` | `~/.config/opencode/skills/` or `~/.agents/skills/` | `~/.pi/agent/skills/` | `~/.cursor/skills/` |
| Project rules file | `AGENTS.md` / `.hermes.md` | `AGENTS.md` | `CLAUDE.md` / `AGENTS.md` | `AGENTS.md` | `AGENTS.md` | `.cursor/rules/*.mdc` |
| Transcripts | `session_search` / `~/.hermes/sessions/` | `~/.codex/sessions/YYYY/MM/DD/rollout-*.jsonl` (match `payload.cwd`) | `~/.claude/projects/<slug>/*.jsonl` | `~/.local/share/opencode/storage/` | `~/.pi/agent/sessions/--<slug>--/*.jsonl` | `~/.cursor/projects/<slug>/agent-transcripts/` |
| Recurring loop | `cronjob_manage` (ask first) | scheduled task / `codex exec` | `/loop` | external loop / shell wait | external loop / shell wait | `/loop` |

## Rules for any harness

1. **Never pass unknown tool parameters or foreign model slugs.** Drop fields your subagent tool does not accept (`environment`, `cloud_base_branch`, `run_in_background`, `-fast` suffixes) and map models to IDs your harness actually supports.
2. **No subagents? Run phases sequentially.** If a harness lacks a subagent tool, execute each delegated step yourself in order, using fresh worktrees for competing approaches (`arena`) and noting where review separation was not independent.
3. **Never cross workspace boundaries when reading transcripts.** Only inspect sessions belonging to the active repository/workspace.
4. **Substitute missing Cursor-only tools cleanly:**
   - `create-skill` → your harness's skill-creation tool (`skill_manage`, `$skill-creator`, `skill-creator`) or the [Agent Skills spec](https://agentskills.io).
   - `deslop` → review `git diff` directly before committing and remove AI slop, dead paths, and over-engineered wrappers.
   - `control-ui` → Playwright, CDP, `browser_exec`, or app-specific UI test scripts.
   - `control-cli` → shell/PTY/tmux harness.
   - Built-in PR tool → `gh` CLI (`gh pr create`, `gh pr view`, `gh pr checks`, `gh pr merge`).
   - Bugbot / Cursor Automations / Cursor Cloud Agents → triage existing Bugbot PR threads via `gh`; skip Cursor-only triggers with `Skipped in <Harness>: <step>. <reason>.`.
5. **Respect your harness's safety and approval boundaries.** Always confirm irreversible actions (force-pushing shared branches, deploys, deleting user data, external messages/posts).
