# istack

Rigorous agent engineering skills adapted from Lauren Tan's ([`@poteto`](https://x.com/poteto)) [`pstack`](https://github.com/cursor/plugins/tree/main/pstack) (MIT) to run natively in **Hermes Agent**, **OpenAI Codex**, **Claude Code**, **Cursor**, and any [Agent Skills](https://agentskills.io)–compatible harness.

`istack` is a living personal/team skill stack seeded from upstream `pstack v0.15.51` (`faa9c56`) and built to evolve as our workflows grow.

## What's adapted vs upstream `pstack`

1. **Multi-harness native execution.** Core orchestration skills (`poteto-mode`, `setup-pstack`, `arena`, `swarm`, `interrogate`, `how`, `no-comments`, `recall`, `reflect`, `automate-me`, `show-me-your-work`, `create-verification-skill`, `maintain-verification-skill`, `no-prose`, `ketchup`, `poteto-help`) and playbooks (`authoring-a-skill`, `autonomous-run`, `autopilot-full`, `bug-fix`, `eval`, `opening-a-pr`, `session-pickup`, `shipping`) now map subagents, structured questions, model routing, worktrees, transcript paths, and missing Cursor-only tools cleanly across harnesses.
2. **Dedicated harness adapters** under [`docs/harness/`](./docs/harness/):
   - [Hermes Agent](./docs/harness/hermes.md) (`delegate_task`, `clarify`, `todo_list`, `skill_view`, `skill_manage`, `session_search`, `cronjob_manage`, `advanced-delegation` model routes, local worktrees).
   - [OpenAI Codex](./docs/harness/codex.md) (`spawn_agent` / `wait_agent`, `request_user_input`, `update_plan`, `reasoning_effort`, `~/.agents/skills/`, rollout transcript filtering).
   - [Claude Code](./docs/harness/claude-code.md) (`Agent`, `AskUserQuestion`, `TodoWrite`, `isolation: "worktree"`, `~/.claude/rules/istack-models.md`).
   - [General harnesses](./docs/harness/general.md) (OpenCode, Pi, Cursor, and custom Agent Skills runners).
3. **Hermes Agent Plugin + Skills Hub ready.** Ships a valid Agent Plugins v1 [`plugin.json`](./plugin.json) and passes `hermes plugins validate` with a clean security scan.
4. **Codex explicit-invocation support.** Ships `agents/openai.yaml` (`allow_implicit_invocation: false`) for every explicit-only skill (synced via [`scripts/sync-codex-policy.py`](./scripts/sync-codex-policy.py)), keeping Codex's startup prompt lean while `$<skill>` invokes any skill on demand.
5. **Claude Code & Cursor plugin manifests.** Ships [`.claude-plugin/plugin.json`](./.claude-plugin/plugin.json), [`.claude-plugin/marketplace.json`](./.claude-plugin/marketplace.json), and [`.cursor-plugin/plugin.json`](./.cursor-plugin/plugin.json).
6. **Self-contained subagent prompts & security hygiene.** Bundles `comment-sicko.md` inside `skills/no-comments/references/` for harnesses without custom agent registries, strips Cursor-only model slugs from `agents/poteto-agent.md`, omits the 443-file `statechart` test corpus, and includes community hardening fixes for `watch-pr` (fork-PR stack isolation + terminal control-character sanitization) and `no-comments` (`REVIEW` keep for unverifiable external rules).

## Install

### Hermes Agent

**Option A — Portable Hermes Plugin (recommended):**

```bash
hermes plugins install https://github.com/ian-magus/istack.git
hermes plugins enable istack
```

All skills load under the `istack:` namespace (`skill_view(name="istack:poteto-mode")`, `istack:how`, `istack:interrogate`, etc.).

**Option B — Hermes Skills Hub (install individual skills):**

```bash
hermes skills tap add ian-magus/istack
hermes skills install ian-magus/istack/skills/poteto-mode --category istack
```

**Option C — Local git clone (best when actively editing and evolving workflows):**

```bash
git clone https://github.com/ian-magus/istack.git ~/istack
cd ~/istack
./scripts/install.sh --target hermes
# Or keep only the single router skill in the index:
./scripts/install.sh --target hermes --router-only
```

### OpenAI Codex (and OpenCode / general Agent Skills harnesses)

**Option A — `skills` CLI:**

```bash
npx skills add ian-magus/istack
```

**Option B — Local git clone:**

```bash
git clone https://github.com/ian-magus/istack.git ~/istack
cd ~/istack
./scripts/install.sh --target codex   # symlinks into ~/.agents/skills/
```

Invoke skills with `$poteto-mode`, `$istack`, `$how`, `$interrogate`, `$setup-pstack`, etc.

### Claude Code

**Option A — Plugin marketplace:**

```text
/plugin marketplace add ian-magus/istack
/plugin install istack@istack
```

Commands are prefixed as `/istack:poteto-mode`, `/istack:setup-pstack`, `/istack:interrogate`, etc.

**Option B — Standalone skills (`skills` CLI or local clone):**

```bash
npx skills add ian-magus/istack
# or:
./scripts/install.sh --target claude  # symlinks into ~/.claude/skills/
```

### Cursor

```bash
npx skills add ian-magus/istack
# or:
./scripts/install.sh --target cursor  # symlinks into ~/.cursor/skills/
```

### Install into all local harnesses at once

```bash
./scripts/install.sh --target all
```

## Quick start

1. **Configure models & reasoning budget** with `setup-pstack` (`/setup-pstack`, `$setup-pstack`, or `istack:setup-pstack`).
   - Hermes writes `~/.hermes/istack-models.md` (supports per-role routing with the `advanced-delegation` plugin's `model_map`, or single-model + effort guidance out of the box).
   - Claude Code writes `~/.claude/rules/istack-models.md` (auto-loaded in new sessions).
   - Codex and other harnesses write `~/.agents/istack-models.md`.
   - Cursor writes `~/.cursor/rules/pstack-models.mdc`.
2. **Start non-trivial tasks with `poteto-mode`** — state the goal and a checkable done condition:
   ```text
   poteto-mode: the export writes duplicate rows when a retry lands mid-run. repro first, then fix and verify.
   ```
3. **Ask `poteto-help`** whenever you want to know which skill, playbook, or principle fits a situation.

## Contents

- **76 skills** under [`skills/`](./skills/):
  - [`istack`](./skills/istack/SKILL.md) — cross-harness entry/router skill
  - **45 workflow skills** — [`poteto-mode`](./skills/poteto-mode/SKILL.md) (with 22 playbooks), [`poteto-help`](./skills/poteto-help/SKILL.md), [`setup-pstack`](./skills/setup-pstack/SKILL.md), [`how`](./skills/how/SKILL.md), [`why`](./skills/why/SKILL.md), [`teach`](./skills/teach/SKILL.md), [`recall`](./skills/recall/SKILL.md), [`ketchup`](./skills/ketchup/SKILL.md), [`ketchup-video`](./skills/ketchup-video/SKILL.md), [`in-your-own-words`](./skills/in-your-own-words/SKILL.md), [`sharpen`](./skills/sharpen/SKILL.md), [`reframe`](./skills/reframe/SKILL.md), [`architect`](./skills/architect/SKILL.md), [`arena`](./skills/arena/SKILL.md), [`swarm`](./skills/swarm/SKILL.md), [`interrogate`](./skills/interrogate/SKILL.md), [`self-review`](./skills/self-review/SKILL.md), [`security-review`](./skills/security-review/SKILL.md), [`lockdown-baremetal`](./skills/lockdown-baremetal/SKILL.md), [`hardware-identity-setup`](./skills/hardware-identity-setup/SKILL.md), [`backup-and-restore-drill`](./skills/backup-and-restore-drill/SKILL.md), [`security-telemetry-setup`](./skills/security-telemetry-setup/SKILL.md), [`security-architecture-review`](./skills/security-architecture-review/SKILL.md), [`opsec-and-access-lifecycle`](./skills/opsec-and-access-lifecycle/SKILL.md), [`blast-radius`](./skills/blast-radius/SKILL.md), [`tdd`](./skills/tdd/SKILL.md), [`no-comments`](./skills/no-comments/SKILL.md), [`unslop`](./skills/unslop/SKILL.md), [`ui-unslop`](./skills/ui-unslop/SKILL.md), [`bro`](./skills/bro/SKILL.md), [`technical-writing`](./skills/technical-writing/SKILL.md), [`typescript-best-practices`](./skills/typescript-best-practices/SKILL.md), [`benchmark-checklist`](./skills/benchmark-checklist/SKILL.md), [`create-verification-skill`](./skills/create-verification-skill/SKILL.md), [`maintain-verification-skill`](./skills/maintain-verification-skill/SKILL.md), [`create-formal-verification-skill`](./skills/create-formal-verification-skill/SKILL.md), [`maintain-formal-verification-skill`](./skills/maintain-formal-verification-skill/SKILL.md), [`statechart`](./skills/statechart/SKILL.md), [`figure-it-out`](./skills/figure-it-out/SKILL.md), [`show-me-your-work`](./skills/show-me-your-work/SKILL.md), [`automate-me`](./skills/automate-me/SKILL.md), [`reflect`](./skills/reflect/SKILL.md), [`correct`](./skills/correct/SKILL.md), [`no-prose`](./skills/no-prose/SKILL.md), [`make-bot-ui`](./skills/make-bot-ui/SKILL.md)
  - **6 design-review skills** — [`design-round`](./skills/design-round/SKILL.md), [`design-tradeoff`](./skills/design-tradeoff/SKILL.md), [`design-copy`](./skills/design-copy/SKILL.md), [`design-motion`](./skills/design-motion/SKILL.md), [`design-from-sketch`](./skills/design-from-sketch/SKILL.md), [`design-mockups`](./skills/design-mockups/SKILL.md). See the [design-round guide](./docs/design-round.md) for Hermes invocation, feedback, and offline-artifact rules.
  - **24 principle skills** (`skills/principle-*/SKILL.md`), indexed inline in `poteto-mode`
- **22 playbooks** under [`skills/poteto-mode/playbooks/`](./skills/poteto-mode/playbooks/)
- **2 agent definitions** under [`agents/`](./agents/) (`poteto-agent.md`, `comment-sicko.md`)
- **4 harness adapters** under [`docs/harness/`](./docs/harness/) (`hermes.md`, `codex.md`, `claude-code.md`, `general.md`)
- **10-part pstack guide** under [`docs/guide/`](./docs/guide/README.md)
- **Dormant automation reference** under [`automations/benny/`](./automations/benny/README.md)

## Evolving & maintaining `istack`

When adding new skills or editing existing ones:

```bash
python3 scripts/sync-codex-policy.py   # keep agents/openai.yaml in sync with disable-model-invocation
python3 scripts/validate.py            # check manifests, frontmatter, links, adapters, Codex policies
hermes plugins validate .              # verify Hermes Agent Plugins v1 compliance and security scan
```

GitHub Actions (`.github/workflows/validate.yml`) runs `sync-codex-policy.py --check` and `validate.py` on every push and PR.

Upstream origin and pinned commit are tracked in [`UPSTREAM.json`](./UPSTREAM.json).

## Attribution & License

Adapted from [`pstack`](https://github.com/cursor/plugins/tree/main/pstack) by Lauren Tan (`@poteto`), licensed under the [MIT License](./LICENSE).

The Design Round skills adapt the user-supplied prompt cards, which credit PostHog TasteLab as inspiration. See [source and adaptation notes](./skills/design-round/references/provenance.md); no TasteLab application/source code is bundled.
