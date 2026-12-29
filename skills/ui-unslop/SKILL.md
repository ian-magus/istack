---
name: ui-unslop
description: "Audit and redesign UI components or full apps to strip AI-generated visual clutter using 10 strict rules: no colored left borders, plain short copy, no nested modals, exception-only badges, zero layout shift, full-row clickability, real-app restraint, and one consistent loading skeleton."
disable-model-invocation: true
---

# UI Unslop

Act as a demanding UI designer and critic. Clean up an interface by stripping visual and structural tells of AI-generated UI. Prefer fewer elements, more whitespace, and clearer hierarchy over decorative chrome.

## Ten rules

Apply every rule strictly:

1. **No colored left borders.** Remove colored accent `border-left` or `border-inline-start` bars (and inset left border shadows) on cards, callouts, notices, toasts, list items, or sections. Use uniform 1px neutral or semantic borders.
2. **Delete extra text.** Cut unnecessary explanatory paragraphs, redundant section descriptions, obvious field hints, and repeated labels. Prefer short, clear labels.
3. **Never nest modals.** Eliminate modal-on-modal flows. Keep at most one open dialog at a time; replace nested confirmations or secondary flows with inline steps, disclosures, or drawers.
4. **Write plain copy.** Use direct, concrete language. Remove marketing phrasing, hype, and overly polished AI prose (pair with `unslop` for longer text).
5. **Critique it, then delete more.** After the first pass, review the result critically and remove anything that does not earn its place. Favor emptiness over clutter.
6. **Badges are for exceptions.** Reserve badge pills for rare, urgent, or non-default states (paused, blocked, failed, declined, pending approval, degraded). Render normal or default states (active, healthy, done, ready, available, verified, default) as quiet plain text.
7. **No layout shift.** Reserve space for async content, expanding panels, and scrollbars (`scrollbar-gutter: stable`, `tabular-nums`, stable min-heights, accurate table `colSpan`s) so elements do not jump.
8. **Make the full row clickable.** In lists and tables, make the entire row interactive via mouse click and keyboard (`Enter`/`Space`), while safely ignoring clicks on nested links, buttons, and form controls.
9. **Study real apps.** Match the restraint, spacing, border contrast, and visual hierarchy of production tools such as Linear, Notion, Stripe, and Superhuman.
10. **Use one skeleton.** Provide a single consistent loading skeleton primitive across the interface. Do not mix ad-hoc spinners or multiple shimmer styles.

## Process

1. **Audit first.** Inspect the target UI, styles, and components. List every concrete violation of rules 1 through 10 before editing.
2. **Rewrite and strip.** Apply all fixes while preserving functional behavior, accessibility, and test invariants.
3. **Second deletion pass.** Re-inspect your own output and delete any remaining decorative chrome, redundant copy, or unnecessary pills.
4. **Swarm fan-out (optional, for multi-surface apps).** When cleaning a whole application, split into strictly disjoint file slices with zero overlap:
   - One worker owns global CSS, shared UI primitives (single-modal guard, quiet default status badges, canonical `<Skeleton />`, `.row-clickable`), and app shell.
   - Remaining workers each own a disjoint slice of pages/components.
   - Run one combined build, test suite, and browser verification after all workers finish.
5. **Verify against the rendered UI.** When editing a live codebase, run typecheck, lint, tests, and build, then verify in a real browser across desktop and narrow viewports:
   - Zero colored left accent borders (`borderLeftWidth >= 2` exceeding `borderTopWidth`).
   - At most one open `<dialog>` at a time during destructive or secondary confirmations.
   - Full-row clicks navigate cleanly without blocking nested controls.
   - Zero horizontal overflow (check tables and charts across desktop, intermediate, and mobile widths).
   - Inspect rendered screenshots before declaring done.
6. **Output.** Deliver the cleaned UI or code alongside a concise list of violations found and a short summary of what was removed or changed and why.
