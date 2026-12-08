# istack in Hermes Agent

Use this adapter when running istack (pstack) skills inside Hermes Agent. Read it once per session before following any skill that uses Cursor or generic harness terms, then map each name with the tables below. Never pass a parameter or model slug that a tool schema rejects.

`<istack>` means the folder that holds `skills/`, `agents/`, and `docs/` (for example, the cloned repo, `~/.hermes/plugins/istack`, or the parent of the active skill directory reported by `skill_view`).

## Tools

| Skill term / Cursor name | Hermes Agent |
| --- | --- |
| `Task` / subagent tool | `delegate_task`. Pass one entry in `tasks` per subagent; multiple entries run in parallel. Children know nothing of this conversation, so put every absolute path, constraint, and skill path to read in `context`. |
| `AskQuestion` / structured-question tool | `clarify`. One call holds up to 5 independent questions. When `clarify` is absent (cron, one-shot CLI), ask in plain text and stop. |
| Todolist (`TodoWrite`, `todolist`) | `todo_list` (load schema via `tool_describe` first, invoke via `tool_call`). Otherwise track the checklist in your reply and update it at each phase. |
| Run another skill (`/name` or "the **name** skill") | If installed as a Hermes plugin (`hermes plugins install`), call `skill_view(name="istack:<name>")`. If installed in `~/.hermes/skills/` or `<repo>/.hermes/skills/`, call `skill_view(name="<name>")`. Otherwise `read_file` `<istack>/skills/<name>/SKILL.md` directly. |
| `Read` | `read_file` |
| `Grep`, `Glob` | `search_files` (`target="content"` for grep, `target="files"` for glob). |
| `Shell` / terminal command | `terminal`. Long runs: `background=true, notify=true`. |
| `StrReplace` / file edit | `patch`. Full writes or new files: `write_file` (read existing files first). |
| `WebFetch`, `WebSearch` | `web_extract`, `web_search`. JS/login/interactive web UI: `browser_exec`. |
| `Await` | Background `delegate_task` results re-enter as a new message between turns. End the turn with a one-line status; never poll transcripts or files. |
| `create-skill` | `skill_manage` (or follow the Agent Skills format at `agentskills.io`). |
| `control-ui` | `browser_exec` (Playwright/CDP) for web/Electron UIs, or `computer-use` skill for desktop apps. |
| `control-cli` | `terminal` (with `pty=true` + `process_manage`, or `tmux` for interactive TUIs). |
| `/deslop` | Inspect `git diff` directly before committing and remove AI-generated slop, dead code, and unnecessary wrappers. |
| `/loop` | Keep iterating within the turn while checks move. For multi-turn or unattended schedules, use `cronjob_manage` (load via `tool_describe` + `tool_call`), asking the user first before creating a cron job. |

## Subagents

| Skill term / Cursor name | Hermes Agent |
| --- | --- |
| Nesting | Children cannot call `delegate_task`, `clarify`, `memory`, or `cronjob_manage`. The parent chat owns every spawn. If a skill tells a delegate to spawn subagents, return to the parent so the parent spawns them; if the delegate runs the step itself, state plainly that it was not an independent pass. |
| `subagent_type: generalPurpose` | Plain `delegate_task` entry. |
| `subagent_type: "poteto-agent"` | `delegate_task` entry whose `context` starts with `Read <istack>/skills/poteto-mode/worker.md before anything else.`, then `Read <istack>/agents/poteto-agent.md and <istack>/skills/poteto-mode/SKILL.md in full before any work.` Use absolute paths. |
| `subagent_type: "comment-sicko"` | `delegate_task` entry whose `context` starts with `Read <istack>/skills/no-comments/references/comment-sicko.md (or <istack>/agents/comment-sicko.md) and follow it verbatim.` |
| `readonly: true` | Normal `delegate_task` entry whose `context` states: `Read-only: do not edit, create, or delete files, and do not commit.` Run `git status --porcelain` afterward and revert any unintended edits. |
| `readonly: false` / agent mode | Normal `delegate_task` entry (inherits session tools and MCP servers). |
| `environment: "cloud"` / Project worker | Isolated git worktree on this host: `git worktree add <path> -b <branch> <base>`. Pass `<path>` in `context`. Clean up the worktree when done. |
| `environment: "local"` | Omit. |
| `cloud_base_branch: <b>` | Create the worktree from `<b>`, or instruct the child to check out `<b>` first. |
| `run_in_background: true` / `is_background` | Omit; `delegate_task` handles concurrency automatically. |
| `resume` | If running: `delegate_task(action="steer", subagent_id=...)`. If finished: `delegate_task(action="continue", subagent_id=..., message=...)` or spawn a fresh child with the prior output in `context` (fresh is the default). |
| `file_attachments` | Pass absolute paths in `context`. Pass local image paths or URLs in `images`. |
| Inspecting child diff | `delegate_task` returns a summary, not a diff. Always run `git status` and `git diff` in the child's checkout/worktree yourself to verify claims. |

## Models and Per-Role Routing

Check the `delegate_task` tool schema before spawning:

1. **Routed mode (`advanced-delegation` plugin with `delegation.backend: model_map`).** Task items include an `option` enum of configured routes (recommended naming: `<family>-<effort>`, e.g. `opus-xhigh`, `opus-high`, `fable-high`, `gemini-xhigh`, `gpt-xhigh`). Map role slugs to matching `<family>-<effort>` routes (nearest lower effort within the same family if exact effort is absent; never cross families silently). Pass the route in `option`.
2. **Default single-model mode (no `option` property).** Every `delegate_task` child runs on `delegation.model` or the session model.
   - Omit model parameters; put effort guidance in `context` (e.g., `Work at xhigh effort: verify every claim against live execution`).
   - For multi-vendor review panels (`arena`, `interrogate`), still spawn N parallel children with distinct adversarial framings in `context` (for example: correctness/edge cases, architecture/simplicity, operator/user impact) and explicitly report that the panel ran single-vendor.
   - For `arena` Phase C (cross-vendor judge), skip the cross-vendor claim unless distinct providers actually ran; note this in the synthesis and still score candidates criterion-by-criterion in Phase D.
   - Alternative for true cross-model review in Hermes: invoke another CLI harness via `terminal` (such as `codex exec` or `claude -p`) when installed and authenticated, and record which model/CLI produced each output.

Model settings file in Hermes: `~/.hermes/istack-models.md` (falls back to `~/.hermes/pstack-models.md` or `~/.agents/pstack-models.md` if present). Read it at task start if it exists. Do not modify `~/.hermes/config.yaml` (`delegation.*`) without asking the user first.

## Paths

| Cursor / generic path | Hermes Agent |
| --- | --- |
| `.cursor/skills/` (project skills) | `<repo>/.hermes/skills/` or `<repo>/.agents/skills/` (loaded only when the repo is trusted via `hermes skills trust`). |
| `~/.cursor/skills/` (user skills) | `$HERMES_HOME/skills/` (default `~/.hermes/skills/`), managed via `skill_manage` or `hermes skills`. |
| `~/.cursor/plugins/`, `.cursor-plugin/plugin.json` | `$HERMES_HOME/plugins/istack/` (`plugin.json` at repo root). |
| `.cursor/rules/*.mdc` | Repo `AGENTS.md` or `.hermes.md`. Hermes never reads `.mdc` files. |
| Model settings (`pstack-models.mdc`) | `$HERMES_HOME/istack-models.md` (or `$HERMES_HOME/pstack-models.md`). |
| Transcripts (`~/.cursor/projects/<slug>/agent-transcripts/`) | Use `session_search` (load via `tool_describe` + `tool_call`) for past sessions. Raw stores live at `$HERMES_HOME/state.db` and `$HERMES_HOME/sessions/*.jsonl`. Filter to the active workspace; never read unrelated projects' private transcripts. |
| Scratch/temp files (`/tmp/...`) | Prefer `$TMPDIR` (`$HERMES_HOME/cache/scratch`), which Hermes auto-prunes. |

## Cursor-only features

When a step requires a Cursor-only feature with no Hermes equivalent, log `Skipped in Hermes: <step>. <reason>.` and proceed:

- **Cursor Automations (`update_state`, `api2.cursor.sh/automations`, `SendToUser`)**: Map recurring jobs to `cronjob_manage` or Hermes webhooks only after user confirmation. Skip Cursor secret-request cards.
- **Bugbot**: Triage existing Bugbot PR comments as ordinary GitHub review threads via `gh`. Skip steps that trigger or configure Bugbot directly.
- **Cursor Cloud Agents**: Use local git worktrees (`git worktree add`) and `delegate_task`. Skip Cursor cloud dashboard steps.
- **Built-in PR tool**: Use `gh` CLI (`gh pr create`, `gh pr view`, `gh pr checks`, `gh pr merge`).

## Hermes house rules

- Always pause for irreversible actions: force-pushing shared branches, deploying, deleting user data, messaging external people, or commenting on repositories the user does not own.
- Never paste or type secrets/tokens/passwords into chat or files.
- Ask before creating recurring cron jobs or changing `$HERMES_HOME/config.yaml`.
