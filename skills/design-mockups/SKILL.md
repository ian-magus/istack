---
name: design-mockups
description: "Use when a design round needs visual, side-by-side desktop mockups at the same scale. Create one separate, self-contained offline HTML/CSS file with fictional data and system fonts; no scripts, remote assets, server, installs, or application edits."
disable-model-invocation: true
---

# Design mockups

Make selected or proposed design-round concepts visually comparable without starting an app or changing production code. Creating this requested review artifact is not implementation authorization.

## Artifact contract

- Deliver **one self-contained HTML file with inline CSS**, fictional data, and system fonts, outside the application's source tree. Prefer the harness scratch directory; return the absolute path. Do not overwrite an earlier review artifact unless requested.
- **No scripts, remote assets, servers, package installs, live-system connections, or deployments.** This includes analytics, CDNs, external fonts/images/styles, CSS imports or remote URLs, event-handler attributes, embedded frames, and automatic redirects.
- Place numbered desktop concepts **side by side at the same scale**, using the same realistic fictional records, states, and viewport dimensions. On a narrow display, allow a labeled horizontal comparison or stack equal-scale canvases; never shrink one option to make it look simpler.
- Use semantic HTML, legible labels, and non-color state indicators. A static control must not masquerade as a working payment, signing action, or live integration; label the document as an illustrative static review.
- If motion is under review, show labeled storyboard frames and timings, including a reduced-motion alternative, rather than adding animation scripts.

## Procedure

1. Establish the task and decision. Ask at most two questions that would change the design; otherwise state assumptions and proceed. Use three concepts for a new screen, two for a single trade-off, or the already chosen concepts. Do not reopen settled choices.
2. Write the actual HTML/CSS with first view, main action wording, next-state illustration, and main trade-off per concept. Preserve supplied sketch constraints and use exact agreed labels.
3. Inspect the generated file for scripts, external resource references, private data, and application-file edits. When a local browser can safely open the file without a server or network, inspect the rendered comparison at desktop and narrow sizes. Otherwise report **source-checked, not visually rendered**. Never claim a screenshot exists when none was captured.
4. Return the file path, the one-sentence recommendation, and real verification status; wait for feedback in chat. Plain-language accept, maybe, reject, mix, and label rewrites are sufficient; no review form or automatic feedback collector is required.
5. On **refine**, preserve accepted pieces and revisit only the disputed choice. On **rethink**, abandon the shared assumption and show two different approaches. Selection alone does not authorize app edits; implement only after an explicit request. For a handoff, give five bullets: flow, states, exact copy, exclusions, acceptance criteria; no application code.

Use **design-round** for the broader feedback loop. Source attribution is bundled in `references/provenance.md`.
