---
name: istack
description: "Rigorous engineering workflow stack adapted from pstack for Hermes, Codex, Claude Code, and general Agent Skills harnesses. Routes to poteto-mode, playbooks, review/verification skills, and 24 engineering principles."
---

# istack

`istack` is a multi-harness engineering skill pack adapted from Lauren Tan's ([`@poteto`](https://x.com/poteto)) [`pstack`](https://github.com/cursor/plugins/tree/main/pstack) (MIT). It works natively across **Hermes Agent**, **OpenAI Codex**, **Claude Code**, **Cursor**, **OpenCode**, **Pi**, and other Agent Skills–compatible harnesses.

## Quick routing

1. **Read your harness adapter once per session** before running workflow skills that spawn subagents, ask structured questions, or read transcripts:
   - Hermes Agent: [`../../docs/harness/hermes.md`](../../docs/harness/hermes.md)
   - OpenAI Codex: [`../../docs/harness/codex.md`](../../docs/harness/codex.md)
   - Claude Code: [`../../docs/harness/claude-code.md`](../../docs/harness/claude-code.md)
   - Any other harness: [`../../docs/harness/general.md`](../../docs/harness/general.md)
   (If this skill was installed standalone without `docs/`, follow the **Harness** section inside [`../poteto-mode/SKILL.md`](../poteto-mode/SKILL.md).)
2. **Default entry point:** for any non-trivial engineering task, load [`../poteto-mode/SKILL.md`](../poteto-mode/SKILL.md) (or `skill_view(name="istack:poteto-mode")` in Hermes plugin mode). It matches the task to one of 22 playbooks, opens a checklist, applies the 24 principles, and invokes supporting skills as needed.
3. **Configure models/budget:** run [`../setup-pstack/SKILL.md`](../setup-pstack/SKILL.md).
4. **Need help picking a skill:** run [`../poteto-help/SKILL.md`](../poteto-help/SKILL.md).

## Direct workflow skills

| Skill | Use when |
| --- | --- |
| `poteto-mode` | Default entry point for rigorous engineering tasks (routes across 22 playbooks). |
| `poteto-help` | You want guidance on which skill, playbook, or principle fits. |
| `setup-pstack` | Configure per-role models and reasoning budget for your harness. |
| `how` | Trace and explain how a subsystem works (read-only). |
| `why` | Explain why code was built a certain way from git/PR/issue history. |
| `teach` | Weave `how` + `why` into a plain-English, diagram-driven explanation. |
| `recall` | Rebuild working context from recent workspace sessions + live repo/PR state. |
| `ketchup` / `ketchup-video` | Plain-English catch-up of changes since the user's last message + waiting decisions. |
| `in-your-own-words` | Play back the user's goal and problem before starting. |
| `sharpen` | Rewrite a prompt deeper (not bigger) before running it. |
| `reframe` | Find expert terminology and neighbor-field analogies for an unnamed problem. |
| `architect` | Settle data shapes, types, and boundaries before writing cross-boundary code. |
| `design-round` | Chat-first UI review: three distinct screen concepts, shared fictional data, and plain-language feedback before implementation. |
| `design-tradeoff` | Compare two options for one UI decision with other choices held fixed. |
| `design-copy` | Compare two or three complete UI-copy versions with precise status semantics. |
| `design-motion` | Timed state-transition storyboards with interruption and reduced-motion behavior. |
| `design-from-sketch` | Preserve observed/locked sketch relationships and compare two alternatives for the unlocked region. |
| `design-mockups` | Same-scale side-by-side mockups in one offline HTML/CSS file; no scripts, remote assets, server, or installs. |
| `arena` | Run N parallel attempts at the same brief, pick a base, graft the best parts. |
| `swarm` | Fan out N parallel workers across slices or races, return one consolidated report. |
| `interrogate` | Adversarial multi-perspective diff/design review; only run-proven findings survive (read-only). |
| `self-review` | Lensed PR self-review with subagents + Codex + Claude passes, direct fix & push, and slip-through postmortem. |
| `security-review` | Read-only security audit of a host, repo, PR, or service (exposure, firewalls, Docker, Tailscale, auth, secrets). |
| `lockdown-baremetal` | Safely lock down a bare-metal Linux host without lockout (UFW default-deny, Tailscale-only ingress, SSH hardening, Docker loopback audit). |
| `hardware-identity-setup` | Lockout-proof rollout of hardware-backed SSH (FIDO2 ED25519-SK) and VPN (PIV/X.509) with primary + recovery tokens and revocation checks. |
| `backup-and-restore-drill` | Audit backup separation/immutability and run an isolated point-in-time restore drill with measured RPO/RTO proof. |
| `security-telemetry-setup` | Set up and verify off-box log forwarding (SIEM), alert triage with human approval gates, and silent-source telemetry health checks. |
| `security-architecture-review` | Trust-domain architecture review, assume-breach blast-radius walkthrough, honest control inventory, and rollout roadmap. |
| `opsec-and-access-lifecycle` | External identity compartmentalization (OPSEC), individual attributable accounts, token onboarding/offboarding revocation, and home/workstation perimeter hygiene. |
| `blast-radius` | Check what a small diff could break outside itself and prove safety by running code. |
| `tdd` | Failing-test-first workflow when a cheap local test path exists. |
| `no-comments` | Strip unnecessary comments via Comment Sicko and fix/encode root constraints. |
| `unslop` | Remove AI writing tells from prose. |
| `ui-unslop` | Strip AI-generated UI clutter using 10 strict rules (no left borders, plain copy, single modals, exception-only badges, clickable rows, one skeleton). |
| `bro` | Restate the last message in plain human language. |
| `technical-writing` | Layered doc standard for READMEs, RFCs, PR descriptions, and commit messages. |
| `typescript-best-practices` | Ground `type-system-discipline` in concrete TypeScript patterns. |
| `benchmark-checklist` | Vet measured performance numbers before reporting or acting on them. |
| `create-verification-skill` / `maintain-verification-skill` | Generate and keep up to date a project-local live verification skill + feature map. |
| `create-formal-verification-skill` / `maintain-formal-verification-skill` | Generate and maintain model-checking / formal proof verification skills. |
| `statechart` | Render TLA+ models or Lean 4 proofs as Mermaid statecharts with shortest failure paths. |
| `figure-it-out` | Design a rigorous, auditable playbook when no bundled playbook fits. |
| `show-me-your-work` | Keep an append-only TSV decision trail (`decisions.tsv`) for long/unattended runs. |
| `automate-me` | Draft a personal `<handle>-mode` skill from recent workspace history. |
| `reflect` | Mine a finished session for durable skill improvements. |
| `correct` | Mine history for repeated agent mistakes and encode structural fixes (architecture → types/lint/CI → tests → docs). |
| `no-prose` | Audit and prune agent-facing markdown bloat via structural encoding + blinded ablation. |
| `make-bot-ui` | Build a local webhook-backed UI page for waking a bot over Tailscale. |

All 24 `principle-*` skills live alongside these under `skills/principle-*/SKILL.md` and are indexed inline inside `poteto-mode`.
