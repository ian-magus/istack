# Design round skills

Six portable skills adapted from the supplied Design Round prompt cards:

| Decision | Skill |
| --- | --- |
| Explore a new screen / run the feedback loop | `design-round` |
| Settle one UI trade-off | `design-tradeoff` |
| Compare complete UI copy | `design-copy` |
| Compare motion with timed storyboards | `design-motion` |
| Preserve intent in a supplied sketch | `design-from-sketch` |
| Make offline side-by-side HTML/CSS mockups | `design-mockups` |

The default is a short review in chat with synthetic data. Ask at most two questions that change the design, then show enough actual interface or copy to compare. Refine preserves winning pieces; rethink abandons the failed assumption. Selecting a direction does not authorize implementation.

No TasteLab install, live data, server, or remote assets are required. Only `design-mockups` creates a requested standalone review file; none of the skills silently edits the application. See [prompt cards](../skills/design-round/references/examples.md) and [attribution](../skills/design-round/references/provenance.md).

## Hermes agents

Install the portable plugin in the active Hermes profile:

```sh
hermes plugins install https://github.com/ian-magus/istack.git --enable
```

If already installed, use `hermes plugins update istack`, then confirm `hermes plugins show istack` reports the intended revision and enabled state. Do not install a second local copy of the same skill pack to work around discovery.

For agents with the skills toolset, load a skill with its plugin-qualified name:

```text
skill_view(name="istack:design-round")
skill_view(name="istack:design-tradeoff")
skill_view(name="istack:design-copy")
skill_view(name="istack:design-motion")
skill_view(name="istack:design-from-sketch")
skill_view(name="istack:design-mockups")
```

A parent must give a delegated agent the exact qualified name and the task's constraints, accepted choices, and available references. Do not assume the child inherited the design discussion. If its toolset cannot load skills, provide the installed SKILL.md path so it can read the instructions. Keep user feedback and acceptance decisions with the parent.

Profile installation applies to sessions and children using that profile on that host. Separate profiles, containers, or remote workers require their own explicit installation; do not copy credentials or alter another profile automatically. Existing sessions may need a refresh/new turn or restart before their advertised skill index updates; verify `skills_list` and `skill_view` instead of assuming reload occurred.

## Other harnesses

Install with the repository's existing installer or Agent Skills workflow. Claude plugin commands use `/istack:design-round`; Codex standalone skills use `$design-round`. The instructions do not depend on those command spellings: a harness can read `skills/design-round/SKILL.md` directly.

## Maintenance

Keep each focused skill independently useful, including its no-live-system and no-implementation defaults. Every skill bundles its attribution reference so individual-skill installs retain provenance. Run policy sync, repository validation, and `python3 -m unittest discover -s tests -v` after changes. Static contract tests verify packaging and routing, not model compliance; exercise a real Hermes review separately before claiming behavioral validation.
