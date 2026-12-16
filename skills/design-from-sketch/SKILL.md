---
name: design-from-sketch
description: "Use when a redacted screenshot or rough sketch is the design starting point. Separate observed relationships from assumptions, preserve locked navigation and primary actions, and show two options for the unlocked region."
disable-model-invocation: true
---

# Design from a sketch

Treat the supplied sketch as evidence of relationships and constraints, not license to redesign everything.

1. Open the actual supplied screenshot or sketch with the harness's image/file tools. State which relationships appear intentional: navigation, grouping, ordering, proximity, and primary action. Distinguish **observed/preserved** from **inferred/uncertain**. Never claim to have inspected an unavailable image; request it and label any interim work provisional.
2. Keep user-locked relationships fixed. In the standard prompt, **navigation and the primary action stay fixed**; only the region between them changes. Do not copy screenshot annotations or private records into a public artifact.
3. Ask at most two questions that would change the design. Otherwise state assumptions and show **two numbered options** in the same reply, using the same realistic fictional data in both.
4. Show enough of the interface, labels, rows, first view, next action, and resulting state to compare. Name the main trade-off and flag uncertain interpretations explicitly. Recommend one in a sentence.
5. Wait for feedback: accept, maybe, reject, mix, or exact label edits. On **refine**, freeze accepted pieces and revisit only the disputed region. On **rethink**, abandon the failed shared assumption and show two different approaches without silently changing locked constraints.

Use chat and synthetic data only. Do not start a server, install packages, connect to live systems, deploy, or edit application code for this review. Request redacted inputs; do not upload supplied private imagery to unrelated services. Selection does not authorize implementation; build only if explicitly asked. A handoff is five bullets: chosen flow, states, exact copy, exclusions, acceptance criteria; no code.

For an explicitly requested offline comparison artifact use **design-mockups**; for a broader new-screen exploration use **design-round**. Source attribution is bundled in `references/provenance.md`.
