# istack in Claude Code

Use this adapter when running istack (pstack) skills inside Claude Code. Read it once per session before following any skill that uses Cursor or generic harness terms. Never pass a field or value the tool schema rejects.

`<istack>` means the folder that holds `skills/`, `agents/`, and `docs/`.

## Tools

| Skill term / Cursor name | Claude Code |
| --- | --- |
| `Task` / subagent tool | `Agent` |
| `AskQuestion` / structured-question tool | `AskUserQuestion`. In `-p` (print) mode it is absent, so ask in plain text. |
| Todolist (`TodoWrite`, `todolist`) | `TodoWrite` if the session offers it; otherwise keep the phase checklist in your reply and update it at each phase. |
| Run another skill (`/name` or "the **name** skill") | `Read` `<istack>/skills/<name>/SKILL.md` and follow it. The `Skill` tool refuses skills with `disable-model-invocation: true`. When installed as a plugin, tell the user to type `/istack:<name>`; when installed as standalone skills, `/<name>`. |
| `Grep`, `Glob` | Built-in `Grep` / `Glob`, or `Bash` with `rg` when absent. |
| `create-skill` | Anthropic's `skill-creator`, or follow the Agent Skills format at `agentskills.io`. |
| `control-ui` / `control-cli` | Playwright/CDP or Chrome integration (`--chrome`) for web UIs; `Bash` + tmux/PTY for CLIs/TUIs. |
| `/deslop` | Inspect `git diff` before commit and strip AI slop directly. |
| `/loop` | Claude Code's built-in `/loop` command (interactive mode). In `-p` mode, iterate inside the run or use an external cron/watcher. |

## Subagents

| Skill term / Cursor name | Claude Code |
| --- | --- |
| `subagent_type: generalPurpose` | `subagent_type: "general-purpose"` |
| `poteto-agent`, `comment-sicko` | When installed as a plugin: `istack:poteto-agent`, `istack:comment-sicko`. When installed as standalone skills: spawn `subagent_type: "general-purpose"` and instruct it to read `worker.md` + `poteto-mode/SKILL.md` (or `skills/no-comments/references/comment-sicko.md`) verbatim. |
| `model:` line in `poteto-agent.md` | Pass explicit `model` and `effort` mapped via the Models table on every `Agent` call so no Cursor slug reaches the API. |
| `readonly: true` | `subagent_type: "Explore"`. It still has `Bash`, so state `do not edit files` in the brief and check `git status` afterward. |
| `readonly: false` | `subagent_type: "general-purpose"` (keeps MCP servers). |
| `environment: "cloud"` | `isolation: "worktree"`. Name the branch or commit the worker checks out. |
| `environment: "local"` | Omit. |
| `cloud_base_branch: <b>` | Tell the worker to check out `<b>` first. |
| `run_in_background: true` / `is_background` | Omit; subagents run in the background by default and notify on completion. |
| `resume` | Spawn a fresh agent and paste the earlier result into its brief (or resume via agent ID if supported). |
| `file_attachments` | List absolute paths in the brief. |

## Models

| Skill term / Cursor slug | Claude Code |
| --- | --- |
| `claude-<family>-<version>-<effort>[-fast]`, e.g. `claude-opus-5-5-xhigh-fast` | `model: "opus"` and `effort: "xhigh"` (`model` takes Claude aliases supported by your `Agent` schema: `opus`, `sonnet`, `haiku`, `fable`, etc.; drop `-fast`). |
| `gemini-*`, `gpt-*`, `grok-*`, or other non-Claude slug | Omit `model` so the agent runs on the session model, and state plainly that the panel ran single-vendor (or invoke another CLI like `codex exec` via `Bash` when true cross-vendor review is needed). |
| `auto` or `inherit-parent` | Omit `model`. |
| Model settings (`pstack-models.mdc`) | `~/.claude/rules/istack-models.md` (also check `~/.claude/rules/pstack-models.md` and `~/.agents/istack-models.md`). Claude Code auto-loads every `.md` file in `~/.claude/rules/` into new sessions. |
| Role value `<model> <effort>`, e.g. `opus high` | `model: "opus"` and `effort: "high"`. |

## setup-pstack in Claude Code

- Detect models from the `Agent` tool schema's `model` and `effort` values. Write real models as `<model> <effort>` (e.g. `opus xhigh`).
- Map default Cursor slugs to Claude aliases (e.g. `opus xhigh`, `opus high`, `fable high` if available, `inherit-parent` for non-Claude seats).
- Write `~/.claude/rules/istack-models.md` with no frontmatter (start with the `#` comment header). Overwrite the whole file. Never write role lines into `CLAUDE.md` or `AGENTS.md`.

## Paths

| Cursor / generic path | Claude Code |
| --- | --- |
| `.cursor/skills/`, `~/.cursor/skills/` | `.claude/skills/`, `~/.claude/skills/` |
| `~/.cursor/plugins/`, `.cursor-plugin/plugin.json` | `~/.claude/plugins/`, `.claude-plugin/plugin.json` |
| `.cursor/rules/*.mdc` | `CLAUDE.md` (or `AGENTS.md` when no `CLAUDE.md` exists). Model config lives in `~/.claude/rules/istack-models.md`. |
| Transcripts (`~/.cursor/projects/<slug>/agent-transcripts/`) | `~/.claude/projects/<slug>/<session>.jsonl`, where `<slug>` replaces every non-alphanumeric character in the workspace path with `-` (e.g. `/Users/you/proj` → `-Users-you-proj`). Subagent transcripts live under `<session>/subagents/`. Read only this workspace's folder. |

## Cursor-only features

Skip Cursor Automations (`update_state`, `api2.cursor.sh/automations`, `SendToUser`), Bugbot triggers, and Cursor Cloud Agent dashboards with `Skipped in Claude Code: <step>. <reason>.` and continue. Triage existing Bugbot PR comments as normal GitHub review threads via `gh`, and use `gh pr create` / `gh pr view` / `gh pr checks` in place of a built-in PR tool.
