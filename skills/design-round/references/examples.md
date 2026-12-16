# Design round prompt cards

Use the corresponding skill by name. These tasks are review requests, not authorization to edit an app or connect to production.

## New screen — design-round

Design a fictional counterparties page for an operator choosing firms that can receive a payment today. Use the same three fictional firms in every concept: one ready, one awaiting approval, one unable to receive the selected asset. Show three organizing ideas, each with reason, next action, and next state.

## One trade-off — design-tradeoff

Compare two asset tables: all metrics visible versus private metrics grouped behind one disclosure. Reuse the same public asset and private issuer records. Keep Private, zero, and Unavailable distinct. Recommend the version with fewer opportunities for misreading.

## Wording — design-copy

Write three short transaction-signing sections, each with a title, person and service signer rows, one remaining signature requirement, and a next action. Do not imply that signed means settled.

## Motion — design-motion

Show three timed storyboards for a payment row changing from Awaiting signature to Signed without moving the row or suggesting settlement. Include interruption by another update and the reduced-motion version.

## Sketch — design-from-sketch

Use the supplied redacted sketch. Identify intentional relationships first. Keep navigation and the primary action fixed; show two alternatives for the content between them. Flag uncertain interpretations.

## Static artifact — design-mockups

Show the concepts as side-by-side desktop mockups at the same scale in one standalone HTML/CSS file with synthetic records and system fonts. No scripts, external resources, server, installs, or live connections. Keep it outside the application and return its absolute path.

## Feedback

- Mix: "2 wins. Keep 1's filter bar. Drop 3. Change Submit to Review payment."
- Refine: "Keep 2's layout. Show only two ways to explain the blocked state."
- Rethink: "None works. They all start with a firm. Start with the payment I need to make."
- Handoff: "Five bullets: chosen flow, states, exact copy, exclusions, acceptance criteria. No code."
- Implement: "Build the accepted version with existing components; check keyboard access, narrow screens, and the three data states."
