---
name: design-tradeoff
description: "Use when settling a single UI trade-off or comparing two interaction/table variants. Hold data and unrelated design choices fixed, show two concrete options, and recommend the one that reduces user mistakes."
disable-model-invocation: true
---

# Design trade-off

Compare one consequential interface choice, not an entire redesign. This is a focused design-round workflow, not permission to build.

1. State the user's task and the single disputed choice. Ask at most two design-changing questions; otherwise state assumptions and show both options immediately.
2. Use the same realistic fictional records, constraints, viewport assumptions, and states in both options. Hold navigation, unrelated copy, and styling fixed.
3. Show **two numbered options** with enough actual rows, labels, controls, and interaction steps to judge. State what appears first, what the user does, and what happens next.
4. Compare concrete error risks and costs: scanning, mistaken actions, hidden state, and extra steps. Recommend one with a one-sentence reason. Do not invent usability-study results.
5. Wait for feedback: accept, maybe, reject, mix, or exact wording changes. On **refine**, keep the winning pieces fixed and revisit only the disputed choice. On **rethink**, discard the failed assumption and show two different approaches.

Use chat and synthetic data only. Do not start a server, install packages, connect to live systems, deploy anything, or edit application code for this review. Selection alone is not implementation authorization; build only when explicitly asked. A handoff is five bullets covering flow, states, exact copy, exclusions, and acceptance criteria, with no code.

## Important comparison case

Compare an all-columns asset table against a table with private metrics behind one disclosure. Use a fictional public asset and a fictional issuer withholding volume, holder count, and holdings in both. Display **Private**, **0**, and **Unavailable** differently; do not infer a hidden value is zero. Show the disclosure label and expanded content, then explain which choice creates fewer opportunities for misreading.

For a broader screen decision, load **design-round**. Source attribution is bundled in `references/provenance.md`.
