---
name: design-motion
description: "Use for comparing UI motion or state-transition designs. Produce timed storyboards with event/state semantics, interruption behavior, stable layout, and reduced-motion equivalents before implementation."
disable-model-invocation: true
---

# Design motion

Review motion as a timed communication of state, not decoration or evidence that a backend action finished.

1. Identify the actual transition, triggering event, and states it must not imply. Ask at most two design-changing questions; otherwise state assumptions and show options immediately.
2. By default show **three numbered timed storyboards** for an open exploration, or two for a single trade-off. Use the same fictional record, starting state, and incoming events in every option.
3. For each storyboard show a timeline (for example, 0 ms, 150 ms, 400 ms), what remains fixed, exact visible copy, and what changes at each moment. Use timings as proposed design values, not measurements.
4. Specify what happens if a newer update arrives mid-animation: preserve authoritative event order, avoid stale status flashes, and show the latest valid state. A visual transition must not manufacture a success event.
5. Include the **reduced-motion equivalent** for every option, a persistent non-animated status, and a main trade-off. Do not rely on color or motion alone to communicate the outcome.
6. Recommend one in a sentence, then wait for accept, maybe, reject, mix, or label edits. On **refine**, keep accepted motion/layout fixed and revisit only the disputed behavior. On **rethink**, abandon the shared assumption and show two different approaches.

Use chat and synthetic data only. Do not start a server, install packages, connect to live systems, render a video, deploy, or edit the application during this review. Selection is not implementation authorization; implement only when explicitly asked. A handoff contains five bullets: chosen flow, states/timings, exact copy, exclusions, acceptance criteria; no code.

## Payment-row case

Explore **Awaiting signature → Signed** while keeping the row in place. Never use a settled/funds-delivered state, balance update, or settlement-style success treatment without a separate authoritative settlement event. Include an interrupting update and the reduced-motion path for each option.

If a static visual comparison is requested, **design-mockups** can show storyboard frames without scripts. For broader review, use **design-round**. Source attribution is bundled in `references/provenance.md`.
