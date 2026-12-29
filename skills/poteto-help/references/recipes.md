# Prompts worth copying

Swap in the real paths, skills, and done checks. Informal wording works.

## Understand

- `/poteto-mode read <thread>. restate the underlying issue in your own words, in plain english.`
- `/in-your-own-words <long or messy ask>`
- `/sharpen <the prompt you're about to send>`
- `/reframe <what you're building, in your own words>`
- `/poteto-mode investigate why <symptom>. give me what we know, what data you used, and your best hypotheses. don't change any code yet.`
- `use /how to understand <subsystem>. then use /why to find out why it broke recently.`
- `/recall my work on <topic> from last week, then read <issue>.`
- `/teach me why you implemented it this way and not <other way>. what did you trade off?`
- `/poteto-mode take over this branch. read the decision log, find what's done, and continue. don't redo finished work.`

## Build

- Bug: `/poteto-mode <symptom>. repro first, then fix and verify.`
- Bug in an app: `/poteto-mode repro this with /verify-<app>. if it repros on main, fix it and show me a video as proof.`
- Bug with a cheap test: `/poteto-mode repro <bug> first. if there's a cheap test path, /tdd it. then fix and rerun.`
- Feature: `/poteto-mode add <behavior>. <current output> stays byte-identical. verify both.`
- Refactor: `/poteto-mode move <code> into one module, zero behavior change. record the current output first and prove it's unchanged after.`
- Perf: `/poteto-mode <operation> takes <time> on <fixture>. trace it, fix the measured cause, show me before and after.`

## Design and plan

- `/design-round explore three genuinely different counterparties screens with the same fictional ready, approval-needed, and blocked firms. do not implement yet.`
- `/design-tradeoff compare visible metric columns against one private-metrics disclosure. distinguish Private, zero, and Unavailable.`
- `/design-copy give three complete signing sections. one person and one service signed; one signature remains. signed does not mean settled.`
- `/design-motion storyboard three Awaiting signature to Signed transitions with interruption and reduced-motion behavior.`
- `/design-from-sketch inspect this redacted sketch, preserve navigation and primary action, and compare two middle-region options.`
- `/design-mockups show the concepts at the same scale in one standalone offline HTML/CSS file. no scripts, remote assets, server, or installs.`
- `/ui-unslop audit <dir or page> against the 10 rules, list every violation, strip left borders/extra copy/routine badges/nested modals, make full rows clickable, and verify in a real browser.`

- `/poteto-mode prototype a few options for <feature>. take screenshots or videos for me to compare.`
- `/poteto-mode we need <feature>. /architect it first, and answer open questions with prototypes. let me review before proceeding.`
- `/poteto-mode write a tutorial for how i would use <new package> first. then /teach me why it beats the current one.`
- `ask /arena for a second opinion on this thread and our approach.`
- `/poteto-mode turn this design into a plan. small verifiable PRs, each with its own verification steps.`
- `/poteto-mode plan the migration of <library> to <target>. small verifiable PRs. the result must match the original exactly, bugs included.`

## Review and ship

- `/interrogate the whole branch, but skeptically. don't change anything yet. no nitpicks unless it's a real bug or regression.` Read the Dropped list too.
- `/self-review PR <number> — pick lenses that fit the diff, run subagents plus Codex and Claude passes, fix and push verified issues, and analyze how they slipped through.`
- `/security-review check this dev box for any public internet exposure (ports, UFW/iptables, Docker, Tailscale Serve/Funnel, SSH).`
- `/lockdown-baremetal enable default-deny UFW with Tailscale-only ingress, keep my active SSH session alive until I verify tailnet SSH, and verify Docker stays loopback-only.`
- `/hardware-identity-setup enroll my primary and backup YubiKeys for ED25519-SK SSH, prove both log in, then retire my old software SSH key.`
- `/backup-and-restore-drill audit our PostgreSQL pgBackRest setup and run an isolated PITR restore drill to measure real RPO and RTO.`
- `/security-telemetry-setup check which host/auth/firewall/container logs leave this box, verify SIEM delivery, and add silent-source health checks.`
- `/security-architecture-review map our trust domains, walk assume-breach scenarios, and produce an honest control inventory and rollout roadmap.`
- `/opsec-and-access-lifecycle audit our admin accounts, public identity separation, offboarding revocation checklist, and remote workstation perimeter.`
- `/no-prose <dir or repo>` audits agent-facing markdown, encodes enforceable rules in code and lints, and prunes the rest by blinded ablation.
- `/create-formal-verification-skill prove <property> holds in <module>, even when <steps> interleave or retry.` After merges or refactors in that code: `/maintain-formal-verification-skill`.
- `/swarm check every package under <dir> against its check script. one worker per package. one report.`
- `/poteto-mode open the pr. small ordered commits, evidence in the description.`
- `/poteto-mode babysit this pr. get it green.` For status only: `/poteto-mode check on pr <number>. anything outstanding?`
- `/poteto-mode land the stack.`

## Away and back

- `/poteto-mode im going to bed. <goal> in a fresh worktree off <base>. done means <checks>. keep a decision log. don't ask me before committing. /loop until done. if you're truly stuck after a few hours, stop and write up why.`
- `/show-me-your-work catch me up on what you did last night.` Read its Attention section first.
- `/ketchup` catches you up on this chat since your last message and lists every call that waits on you.
- `/poteto-mode full autopilot on this queue. each item is independent.`
- `/poteto-mode autopilot these changes, but don't merge. i'll land them.`
- `/reflect capture what we learned so the next run doesn't repeat it.` Approve only edits that change a future decision.
- `/bro` restates the last reply in plain words.
