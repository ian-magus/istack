---
name: self-review
description: "Run a lensed, multi-harness PR self-review (subagents plus at least one Codex pass and one Claude pass), verify and fix real findings, push to the PR branch, and run a slip-through postmortem to prevent recurrence. Use for /self-review, 'self-review PR X', or 'lensed review and fix'."
disable-model-invocation: true
---

# Self-review

Run a lensed, multi-harness review of a PR before (or alongside) human review, fix verified issues directly on the PR branch, push, and analyze how those bugs slipped through so our tests and development process catch that class earlier next time.

Open a checklist with one entry per phase before launching reviewers:

1. Frame
2. Allocate lenses
3. Fan out (subagents + Codex + Claude)
4. Triage and verify
5. Fix and push
6. Slip-through postmortem

## Phase 1: Frame

1. Resolve the target PR or branch (`gh pr view <X> --json number,title,url,baseRefName,headRefName,headRefOid,body,files`, or the current branch against its base).
2. Restate the PR's intent in your own words per the **in-your-own-words** skill from the PR description, commits, and diff. Ask only if the intent is genuinely ambiguous.
3. Ensure a clean checkout on the PR's head branch (prefer a dedicated git worktree off the PR head so parallel read-only passes stay isolated from later edits). Record the starting head SHA.

## Phase 2: Allocate lenses

Read the diffstat and changed files first, then pick **3–5 distinct, non-overlapping lenses** that match what this PR actually touches. Skip lenses that have no real surface in the diff. Common lenses to choose from:

- **Correctness & edge cases:** state transitions, error paths, retries, boundary values, empty/null inputs, off-by-one logic.
- **Security & trust boundaries:** authn/authz, injection, untrusted input handling, secrets, path/URL validation, privilege boundaries.
- **Concurrency, lifecycle & state:** races, idempotency, cleanup/teardown, resource leaks, ordering assumptions.
- **Contracts & blast radius:** public APIs, wire/JSON/DB schemas, migrations, backwards compatibility, hidden downstream callers (apply **blast-radius** thinking).
- **Tests & verification gaps:** assertions that test mocks instead of behavior, missing negative/failure-mode coverage, flaky timing assumptions.
- **Architecture & reader load:** unnecessary indirection, dead code, leaky abstractions, domain modeling, duplicated sources of truth.
- **Performance & hot paths:** N+1 calls, unbounded loops/memory, blocking I/O, unnecessary recomputation.

### Multi-harness allocation (Codex + Claude required)

Ensure **at least one Codex pass and at least one Claude pass** run alongside any additional lensed subagents. Assign lenses to reviewers based on fit rather than duplicating the same generic prompt everywhere (for example: correctness, concurrency, edge cases, and test gaps to Codex; security, contracts, architecture, and nuance to Claude; additional focused lenses to native subagents or extra passes).

How to dispatch each pass cleanly across harnesses (see **Harness** in **poteto-mode** and `docs/harness/`):

- **Native subagents:** spawn read-only subagents (`delegate_task` in Hermes, `spawn_agent` with `fork_turns: "none"` in Codex, `Agent` with `subagent_type: "Explore"` in Claude Code, `Task` with `readonly: true` in Cursor). Pass the exact PR head SHA, worktree path, assigned lens, and explicit read-only instructions.
- **Codex pass (when outside Codex):** if the `codex` CLI is installed and authenticated, run a read-only pass against a clean worktree at the PR head (for example, `codex exec --sandbox read-only "<brief>"` or `codex review --base <base>`). If the host environment blocks bubblewrap sandboxing, run inside a disposable worktree with strict read-only instructions and verify `git status --porcelain` is clean afterward.
- **Claude pass (when outside Claude Code):** if the `claude` CLI is installed and authenticated, run a read-only print pass (for example, `claude -p --permission-mode plan "<brief>"`) in the PR worktree.
- **When a CLI is unavailable or unauthenticated:** never fake a pass and never silently drop the lens. Prefer a distinct vendor model route if your harness supports multi-model subagents (such as Hermes `advanced-delegation` routes or Cursor multi-model `Task`), otherwise run the lens on a fresh native subagent and state plainly in the report which harness was unavailable and what substituted for it.

Every reviewer brief stands alone and includes:

> Review PR `<X>` (`<base>..<head>`) strictly through the **`<lens>`** lens. Do not edit files or commit.
>
> Intent: `<restated intent>`
>
> Focus on real bugs, broken invariants, regressions, security flaws, or meaningful test/contract gaps in this lens. For every finding, provide: title, severity (`high` / `medium` / `low`), exact `file:line`, the concrete failure scenario (or repro command/test you ran), and the smallest root-cause fix. Skip pure style nitpicks unless they create a real bug or maintenance trap. "No findings" is a valid result.

## Phase 3: Fan out

Launch all lensed subagents and CLI passes in parallel. Wait for every reviewer to finish before modifying code. If a reviewer errors or drops out, note the gap explicitly rather than pretending the lens was covered.

## Phase 4: Triage and verify

1. Collect every returned report and merge duplicate findings that share a root cause.
2. Verify each non-trivial finding yourself against the actual code before editing. Wherever cheap, prove it with a failing test, repro command, or targeted probe (per **principle-prove-it-works**).
3. Reject speculative findings, false positives, and out-of-scope nitpicks. Keep a short Dropped list stating why each was dismissed.
4. Pause and escalate to the user instead of auto-fixing only for irreversible actions or unsettled product, breaking-API, billing, or security-policy tradeoffs.

## Phase 5: Fix and push

If verified findings exist:

1. Fix each accepted issue at its root cause (per **principle-fix-root-causes** and **principle-laziness-protocol** — smallest real fix, no symptom guards).
2. Add or strengthen behavioral regression tests covering each real bug where a cheap local test path exists (per **principle-test-behavior-not-implementation**).
3. Run the repository's tests, typechecks, and linters covering the touched paths and verify they pass.
4. Review your own `git diff` to ensure clean, focused commits with no leftover scratch files or AI slop.
5. Commit to the PR's head branch and push with normal `git push` (never force-push a shared branch and never push directly to `main`/`master` unless explicitly directed). Verify the remote PR head matches `git rev-parse HEAD`.

If no verified findings survive, make no unnecessary commits and proceed straight to Phase 6.

## Phase 6: Slip-through postmortem

After all lensed reviewers have returned (and any fixes are verified and pushed), step back and ask: **how did these issues make it into the PR, and how do we prevent this class of bug from recurring?**

Group findings by root failure mode (not line-by-line restatements) and evaluate:

1. **Why they slipped through:** missing invariant or type boundary, mocked-out test that missed real behavior, missing negative/edge-case test, unclear module ownership, missing lint/CI check, or workflow blind spot. Also note which lens and harness caught each class.
2. **Preventive improvements**, ranked by the **correct** / **principle-encode-lessons-in-structure** hierarchy (highest leverage first):
   - **Architecture / boundary design:** make the invalid state impossible by construction.
   - **Types, schemas, lints, or CI checks:** fail fast automatically on the bad pattern.
   - **Testing improvements:** add real-surface, integration, property, or contract tests where unit mocks hid the failure.
   - **Process / workflow / skill changes:** last resort, only for irreducible judgment calls.

Keep this honest and proportional: if the PR was clean, do not invent lessons — report that no issues escaped and flag any remaining verification blind spots. Offer `/correct` (for repo-level structural checks) or `/reflect` (for skill updates) if the user wants to land those follow-up improvements.

## Output

- **PR & status:** PR number/link, reviewed SHA → pushed fix SHA (or "no changes needed").
- **Lenses & harnesses:** table of lens, reviewer/harness (`Codex`, `Claude`, native subagent, or noted fallback), and finding count.
- **Fixed & pushed:** each accepted issue (severity, root cause, commit SHA, verification run output).
- **Dropped / escalated:** count and brief reason for dismissed findings or open human decisions.
- **Slip-through postmortem:** why the escaped issues reached review and ranked preventive improvements across architecture, static checks/CI, testing, and workflow.
