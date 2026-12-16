---
name: design-copy
description: "Use for UI copy calibration, labels, statuses, or transaction-signing wording. Compare two or three complete short versions in interface context, preserve state semantics, and capture exact accepted copy without implementing it."
disable-model-invocation: true
---

# Design copy

Settle wording as a complete interface unit, not a list of isolated synonyms.

1. State the user's goal, audience, and semantic constraints. Ask at most two questions that would change the wording. If the brief suffices, state assumptions and show versions in the same reply.
2. Show **two or three complete numbered versions** of the same section, using the same realistic fictional data. Include title, relevant rows/statuses, helper or blocked text, and primary next-action label together.
3. Keep each version short and genuinely different in emphasis or structure. Avoid unsupported guarantees, invented compliance claims, jargon, and ambiguous action labels.
4. Recommend one in a sentence, explaining the user misunderstanding it prevents. Wait for accept, maybe, reject, mix, or exact label edits.
5. On **refine**, freeze accepted wording and revisit only the disputed phrase. On **rethink**, abandon the shared framing and show two alternatives. After selection, return exact final text and an explicit old-to-new wording list where prior text exists.

Use chat and synthetic data only. Do not start a server, install packages, connect to live systems, deploy a preview, or edit the app. Accepting wording does not authorize implementation; build only when explicitly requested. If asked for a handoff, use five bullets: flow, states, exact copy, exclusions, acceptance criteria; no code.

## Transaction-signing case

Show a title, two completed signer rows (one person, one service), a pending requirement for one additional signature, and the next action. Distinguish **signed**, **approved**, **submitted**, and **settled**; completed signatures do not establish settlement. Preserve that distinction in every version, even if a shorter label would sound more reassuring.

For broader concepts, load **design-round**. Source attribution is bundled in `references/provenance.md`.
