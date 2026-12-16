#!/usr/bin/env python3
"""Validate istack skills, manifests, links, Codex policies, and cross-harness hygiene.

Run from anywhere:
    python3 scripts/validate.py
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILLS = ROOT / "skills"
SKILL_NAME_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
LINK_RE = re.compile(r"\]\(<?([^)\s>]+)>?(?:\s+\"[^\"]*\")?\)")


def parse_frontmatter(path: Path) -> tuple[dict[str, str], str]:
    text = path.read_text(encoding="utf-8")
    m = re.match(r"^---\n(.*?)\n---\n?", text, re.S)
    if not m:
        return {}, text
    fm: dict[str, str] = {}
    current_key: str | None = None
    for line in m.group(1).splitlines():
        if line.startswith((" ", "\t")) and current_key is not None:
            fm[current_key] = (fm[current_key] + " " + line.strip()).strip()
            continue
        if ":" in line:
            k, v = line.split(":", 1)
            key = k.strip()
            current_key = key
            fm[key] = v.strip().strip("\"'")
    return fm, text[m.end() :]


def main() -> int:
    errors: list[str] = []

    # 1. Validate JSON manifests and version parity
    manifest_paths = [
        ROOT / "plugin.json",
        ROOT / ".claude-plugin" / "plugin.json",
        ROOT / ".claude-plugin" / "marketplace.json",
        ROOT / ".cursor-plugin" / "plugin.json",
        ROOT / "UPSTREAM.json",
    ]
    versions: dict[str, str] = {}
    for mp in manifest_paths:
        if not mp.is_file():
            errors.append(f"Missing manifest: {mp.relative_to(ROOT)}")
            continue
        try:
            data = json.loads(mp.read_text(encoding="utf-8"))
        except Exception as exc:
            errors.append(f"Invalid JSON in {mp.relative_to(ROOT)}: {exc}")
            continue
        if mp.name == "plugin.json" and "version" in data:
            versions[str(mp.relative_to(ROOT))] = str(data["version"])

    if len(set(versions.values())) > 1:
        errors.append(f"Plugin manifest versions differ: {versions}")

    # 2. Validate every skill directory
    skill_dirs = sorted(p for p in SKILLS.iterdir() if p.is_dir())
    skill_count = 0
    explicit_only = 0
    for sdir in skill_dirs:
        skill_md = sdir / "SKILL.md"
        if not skill_md.is_file():
            errors.append(f"Directory in skills/ missing SKILL.md: {sdir.name}")
            continue
        skill_count += 1
        if not SKILL_NAME_RE.match(sdir.name) or len(sdir.name) > 64:
            errors.append(f"Invalid skill folder name: {sdir.name}")
        fm, _ = parse_frontmatter(skill_md)
        if fm.get("name") != sdir.name:
            errors.append(
                f"{skill_md.relative_to(ROOT)}: frontmatter name {fm.get('name')!r} != dir name {sdir.name!r}"
            )
        desc = fm.get("description", "")
        if not desc:
            errors.append(f"{skill_md.relative_to(ROOT)}: missing description")
        elif len(desc) > 1024:
            errors.append(f"{skill_md.relative_to(ROOT)}: description exceeds 1024 chars ({len(desc)})")
        if fm.get("disable-model-invocation") == "true":
            explicit_only += 1
            codex_policy = sdir / "agents" / "openai.yaml"
            if not codex_policy.is_file():
                errors.append(
                    f"{sdir.name}: has disable-model-invocation: true but missing agents/openai.yaml "
                    "(run python3 scripts/sync-codex-policy.py)"
                )

    # 3. Validate relative links across README.md, top-level docs, docs/harness/, and skills/
    md_files = [
        ROOT / "README.md",
        *sorted((ROOT / "docs").glob("*.md")),
        *sorted((ROOT / "docs" / "harness").glob("*.md")),
        *sorted(SKILLS.rglob("*.md")),
    ]
    checked_links = 0
    for md in md_files:
        if not md.is_file():
            continue
        text = md.read_text(encoding="utf-8")
        # Strip fenced code blocks to avoid false positives on example markdown
        stripped = re.sub(r"```[\s\S]*?```", "", text)
        for m in LINK_RE.finditer(stripped):
            href = m.group(1)
            if not href or re.match(r"^[a-z][a-z0-9+.-]*:", href, re.I) or href.startswith("#"):
                continue
            target_part = href.split("#", 1)[0].split("?", 1)[0]
            if not target_part or "<" in target_part or ">" in target_part:
                continue
            checked_links += 1
            resolved = (md.parent / target_part).resolve()
            if not resolved.exists():
                errors.append(f"{md.relative_to(ROOT)}: broken relative link {href!r}")

    # 4. Ensure comment-sicko bundled reference matches agents/comment-sicko.md
    agent_cs = ROOT / "agents" / "comment-sicko.md"
    ref_cs = SKILLS / "no-comments" / "references" / "comment-sicko.md"
    if not ref_cs.is_file():
        errors.append("Missing skills/no-comments/references/comment-sicko.md")
    elif agent_cs.read_text(encoding="utf-8") != ref_cs.read_text(encoding="utf-8"):
        errors.append("agents/comment-sicko.md and skills/no-comments/references/comment-sicko.md differ")

    # 5. Ensure required harness adapters exist
    for adapter in ("hermes.md", "codex.md", "claude-code.md", "general.md"):
        if not (ROOT / "docs" / "harness" / adapter).is_file():
            errors.append(f"Missing harness adapter: docs/harness/{adapter}")

    print(
        f"Validated {skill_count} skills ({explicit_only} explicit-only with Codex policy), "
        f"{checked_links} relative links, {len(versions)} plugin manifests."
    )
    if errors:
        for err in errors:
            print(f"FAIL: {err}", file=sys.stderr)
        print(f"{len(errors)} error(s) found.", file=sys.stderr)
        return 1
    print("All istack checks passed.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
