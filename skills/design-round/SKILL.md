---
name: design-round
description: "Use for a design round, new-screen concepts, or comparing UI directions before implementation. Show three genuinely different concepts with shared fictional data, take plain-language feedback, and keep production untouched until implementation is authorized."
disable-model-invocation: true
---

# Design round

Run a short, chat-first design review to settle the user's decision before touching production code. This is not `architect` (code/module design) or the Prototype playbook (running experiments). TasteLab, an MCP server, and a ChatGPT custom agent are not required.

## Start with the decision

Name the user's task, audience, and the choice to settle. Ask at most two questions that would change the design, not a generic intake questionnaire. When the brief is sufficient, state reasonable assumptions and show options in the same reply. Do not stall on reversible choices.

Use chat and synthetic data. Do not start a server, install packages, connect to live systems, deploy a preview, or edit the application during this review. Read only supplied context and explicitly in-scope local references. Private or financial examples must stay clearly fictional, not become product or production claims.

## Choose the smallest useful comparison

- New screen: show **three numbered concepts**. Change the organizing idea, information hierarchy, or sequence of actions, not just the colors.
- One decision: use **design-tradeoff** for two options with the unrelated choices held fixed.
- UI wording: use **design-copy** for two or three complete versions in context.
- Animation/state transition: use **design-motion** for a timed storyboard, including interrupted and reduced-motion states.
- Redacted screenshot or sketch: use **design-from-sketch** to separate preserved relationships from inferred choices.
- Visual artifact explicitly requested: use **design-mockups** for one offline HTML/CSS comparison, separate from the app.

Use sibling names with the active namespace: in a Hermes plugin, `skill_view(name="istack:design-copy")`, for example. For local skills, `skill_view(name="design-copy")`; in another harness, load the sibling SKILL.md by path. Do not invent a tool named `@design-round` or claim TasteLab collected feedback.

## Present the actual interface

Use the **same realistic fictional data and conditions** across concepts. For each numbered concept show:

1. What the user sees first: a compact wireframe or concrete labels, rows, and statuses.
2. The primary action and its exact wording.
3. What happens next, including a blocked or pending state when relevant.
4. The main trade-off.

Give enough interface and copy to judge, not a list of design adjectives. Keep private, zero, and unavailable values distinct. A signature or approval is not settlement. Recommend one concept with a one-sentence reason; the recommendation is not acceptance.

## Feedback is a state transition

Wait for the user's feedback after presenting options. Accept plain language: accept, maybe, reject, mix, and label rewrites; no form or special syntax required. Keep option numbers stable within a round and make new rounds explicit.

- **Refine:** freeze accepted pieces; revisit only the disputed choice. Do not regenerate the entire design.
- **Rethink / nothing lands:** name and abandon the shared assumption; show **two different approaches**, not cosmetic variations of the rejected ones.
- **Mix:** preserve the selected base and explicitly apply the requested borrowed elements and exact wording changes.
- **Choose / accept:** summarize the chosen flow, states, and exact copy changes. Selection does not authorize implementation.
- **Hand off:** return five bullets: chosen flow, states, exact copy, exclusions, and acceptance criteria. No code.
- **Implement:** only when the user explicitly requests implementation, hand off the accepted decision to the existing stack/components. Check keyboard access, narrow layouts, and the stated data states. Preserve any explicit no-code or review-first gate in the brief.

If the harness cannot deliver images or HTML inline, use readable wireframes in chat or return the absolute path of the requested artifact. Never claim an unrendered mockup was visually verified.

See `references/examples.md` for prompt cards. Source and adaptation notes are in `references/provenance.md`.
