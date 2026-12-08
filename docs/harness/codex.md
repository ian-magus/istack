# istack in OpenAI Codex

Use this adapter when running istack (pstack) skills inside OpenAI Codex CLI or Codex desktop. Read it once per session before following any skill that uses Cursor or generic harness terms. Never pass a field or model slug that the tool schema rejects.

`<istack>` means the directory containing `skills/`, `agents/`, and `docs/` (for example `~/.codex/istack`, `~/.agents/skills`, or the cloned repo).

## Tools

| Skill term / Cursor name | OpenAI Codex |
| --- | --- |
| `Task` / subagent tool | `spawn_agent`, one call per subagent, each with a unique `task_name` and the brief in `message`. Pass `fork_turns: "none"` and put all absolute paths, constraints, and skill paths in `message` so the child starts clean. |
| `Await` | `wait_agent` with a generous `timeout_ms`. Final outputs arrive as `FINAL_ANSWER` messages. Never busy-poll. |
| Spawn N subagents in one message | Issue the N `spawn_agent` calls in one turn, then call `wait_agent`. Respect the session's concurrency limit; batch larger panels. |
| Stop a runaway subagent | `interrupt_agent`. Use `list_agents` to inspect active children. |
| `AskQuestion` / structured-question tool | `request_user_input` when available (Plan mode, max 3 questions, 2-3 options each), else `request_user_input_async`, or ask in plain text with numbered options (`codex exec` is non-interactive — ask in plain text and stop only on irreversible decisions). |
| Todolist (`TodoWrite`, `todolist`) | `update_plan` when offered; otherwise maintain the phase checklist in your reply. |
| Run another skill (`/name` or "the **name** skill") | Read `<istack>/skills/<name>/SKILL.md` (or invoke `$<name>` when installed in `~/.agents/skills/` / `<repo>/.agents/skills/`). |
| `Read`, `Grep`, `Glob` | Shell commands (`sed -n`, `rg`, `rg --files`) via `exec_command` (or built-in file tools if exposed). |
| `Shell` / terminal command | `exec_command`. |
| `StrReplace` / file edit | `apply_patch`. |
| `WebFetch`, `WebSearch` | Built-in web search tool when enabled; otherwise `curl` when sandbox network allows. |
| `create-skill` | Built-in `$skill-creator` or Agent Skills format (`agentskills.io`). |
| `control-ui` / `control-cli` | Drive web UIs via Playwright/CDP scripts; drive CLIs/TUIs via `exec_command` (tmux/PTY). |
| `/deslop` | Inspect `git diff` directly before committing and remove AI slop, dead paths, and redundant wrappers. |
| `/loop` | Iterate inside the turn while the predicate moves. For long unattended hunts, use a scheduled Codex task or re-invoke `codex exec` with the plan/decision log. |

## Subagents

| Skill term / Cursor name | OpenAI Codex |
| --- | --- |
| Nesting | `agents.max_depth` defaults to 1 (children cannot spawn children). The parent chat owns all spawns. |
| Reasoning level | Pass `reasoning_effort` on `spawn_agent` (with `fork_turns: "none"`). |
| `subagent_type: generalPurpose` | Plain `spawn_agent` call. |
| `subagent_type: "poteto-agent"` | `spawn_agent` whose `message` starts with `Read <istack>/skills/poteto-mode/worker.md before anything else.`, then `Read <istack>/agents/poteto-agent.md and <istack>/skills/poteto-mode/SKILL.md in full before any work.` |
| `subagent_type: "comment-sicko"` | `spawn_agent` whose `message` starts with `Read <istack>/skills/no-comments/references/comment-sicko.md (or <istack>/agents/comment-sicko.md) and follow it verbatim.` |
| `readonly: true` | `spawn_agent` whose `message` says `Read-only: do not edit, create, or delete files, and do not commit.` Verify `git status --porcelain` afterward and revert any stray edits. |
| `environment: "cloud"` / Project worker | All agents share one working directory by default. Create a dedicated git worktree (`git worktree add <path> -b <branch> <base>`) per parallel writer and constrain each worker to `<path>`. Remove the worktree afterward. If sandbox blocks `.git` writes, request escalation or use `git archive <base> \| tar -x -C <path>`. |
| `run_in_background: true` / `is_background` | Omit; spawned agents run asynchronously until `wait_agent`. |
| `resume` | `followup_task` / `send_input` if still active; otherwise spawn a fresh agent with prior results pasted into `message`. |
| Inspecting child diff | Before spawning a writer in a shared checkout, snapshot with `git status --porcelain` and `git stash create`. Review `git diff` directly after the child finishes. |

## Models

Codex runs OpenAI models. Per-spawn `model` and `reasoning_effort` are supported, so roles keep their effort levels and panels can mix available OpenAI models, though not external vendors unless calling another CLI.

| Skill term / Cursor slug | OpenAI Codex |
| --- | --- |
| `claude-*`, `gemini-*`, `grok-*` | Omit `model` (inherit the session model) and pass the slug's effort as `reasoning_effort`. Drop `-fast`. |
| `gpt-*` | Pass as `model` only if listed by `spawn_agent` / `codex debug models`; otherwise omit `model` and keep `reasoning_effort`. |
| `auto` or `inherit-parent` | Omit `model` and `reasoning_effort`. |
| Multi-vendor panels (`arena`, `interrogate`) | Spawn N children (mixing available Codex models if multiple exist, plus distinct adversarial framings in `message`). State plainly that the panel ran single-vendor. For `arena` Phase C, use a fresh read-only `spawn_agent` (`fork_turns: "none"`) and note that it shares a vendor with the runners. |
| Model settings (`pstack-models.mdc`) | `~/.agents/istack-models.md` (falls back to `~/.codex/pstack-models.md` or `~/.agents/pstack-models.md`). Codex does not auto-load it; read it at task start if present. |
| Role value `<model> <effort>` | Pass `model` and `reasoning_effort` with `fork_turns: "none"`. |
| Role value `inherit-parent <effort>` | Omit `model`; pass `reasoning_effort`. |

## Explicit-only skills (`agents/openai.yaml`)

Codex ignores `disable-model-invocation: true` in `SKILL.md` frontmatter and reads `agents/openai.yaml` (`policy.allow_implicit_invocation: false`) instead. Every explicit-only skill in istack ships with `agents/openai.yaml` generated by `scripts/sync-codex-policy.py`, so installing `skills/` into `~/.agents/skills/` or `<repo>/.agents/skills/` keeps startup context clean while `$<skill-name>` invokes any skill on demand.

## Paths

| Cursor / generic path | OpenAI Codex |
| --- | --- |
| `.cursor/skills/` (project skills) | `<repo>/.agents/skills/<name>/` |
| `~/.cursor/skills/` (user skills) | `~/.agents/skills/<name>/` (or `~/.codex/skills/<name>/`) |
| `.cursor/rules/*.mdc` | `AGENTS.md` at the repo root (and `~/.codex/AGENTS.md` for personal rules). Codex never reads `.mdc` files. |
| Transcripts (`~/.cursor/projects/<slug>/agent-transcripts/`) | `~/.codex/sessions/YYYY/MM/DD/rollout-*.jsonl` (`$CODEX_HOME` if set). Filter strictly to files whose first line `payload.cwd` matches the active workspace path. |

## Cursor-only features & Sandbox

- Skip Cursor Automations, `SendToUser`, `update_state`, and Cursor cloud dashboards with `Skipped in Codex: <step>. <reason>.`.
- Triage Bugbot comments as ordinary GitHub review threads via `gh`. Use `codex review` for an extra automated review pass when helpful.
- Never work around Codex's sandbox or approval policy; request escalation cleanly or report the action as an open item.
- Never edit `~/.codex/config.toml` without asking the user.
