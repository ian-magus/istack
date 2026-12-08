---
name: swarm
description: "Fan out N parallel workers, drain them, and return one report. Use for /swarm, 'swarm this', or parallel coverage, races, gauntlets, and exploration."
disable-model-invocation: true
---

# Swarm

## Start

Open a todolist with one entry per phase before launching anything.

1. Frame
2. Fan out
3. Aggregate
4. Report

## Phase A: Frame

1. State the done predicate and the artifact or report the swarm must return.
2. Choose the shape. Partition into slices, race N workers on identical briefs, or mix both. For a race or mixed shape, declare `first pass`, `rank all`, or `best-of` before spawning.
3. Pick the worker model from the `swarm workers` line in the model settings file (`~/.hermes/istack-models.md` in Hermes, `~/.claude/rules/istack-models.md` in Claude Code, `~/.cursor/rules/pstack-models.mdc` in Cursor, `~/.agents/istack-models.md` in Codex and other harnesses). If the file or that line is missing, use `claude-opus-5-5-high-fast` (mapped to your harness's native model/route ID per **poteto-mode** → **Harness**). For `auto` or `inherit-parent`, omit `model` so the workers run on the parent model. If your subagent tool rejects a slug, use the default and say so. If it rejects the default, use the closest valid slug of the same family from its error message, or omit `model`. For a model race, name each arm's model up front. Pick each subagent's reasoning level for the job, per the Subagents section of the **poteto-mode** skill.
4. Give each worker its own writable output when it writes. When workers verify or measure commits, each brief names the exact SHAs. A measurement brief also names the method (sample count, what one sample is, order). The worker records both in its result.

## Phase B: Fan out

Spawn all N workers in one message (`subagent_type: generalPurpose`, `environment: "cloud"`, `run_in_background: true` in Cursor, and the step 3 model, left unset for `auto` or `inherit-parent`). Use `environment: "local"` only when the worker needs access to something on the user's computer.

When a worker must start from a non-default pushed branch, pass `cloud_base_branch`.

**Other harnesses (Hermes, Codex, Claude Code, OpenCode, Pi).** Map to your harness's subagent tool (`delegate_task` in Hermes, `spawn_agent` + `wait_agent` in Codex, `Agent` in Claude Code with `subagent_type: "general-purpose"`, `task` in OpenCode) and drop parameters your tool lacks (`environment`, `cloud_base_branch`, `run_in_background`). Isolate each writing worker in its own git worktree (`git worktree add <path> -b <branch> <base>`, or `isolation: "worktree"` in Claude Code) or dedicated output directory. If your harness has no subagent tool, execute the slices sequentially yourself.

Every brief stands alone. Include the goal, scope, exact slice or race arm, how to verify, and what to report. Reports use `PASS`, `ISSUES`, or `BLOCKED` with evidence. A worker that can prove a defect reports `ISSUES` and lists every issue it can prove, not only the first.

If a worker drops out, proceed with N-1 and note it.

## Phase C: Aggregate

Read the terminal results. Drop a result that does not record the SHAs and method its brief names, and respawn that worker once. After a second miss, record a gap. A gap does not count as a pass. For coverage, every required slice needs a result. For a race, apply the selection rule declared up front. Use first pass, rank all, or best-of. Do not paste raw worker dumps.

## Phase D: Report

Return one consolidated in-chat report with a result table, issue one-liners, gaps or dropouts, and the race rule when used.
