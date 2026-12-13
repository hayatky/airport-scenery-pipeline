# SPDX-License-Identifier: GPL-3.0-or-later
"""Repository structure, Agent Skills, target manifests, and Markdown link integrity tests."""

from __future__ import annotations

import json
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILLS_DIR = ROOT / ".agents" / "skills"

REQUIRED_SKILLS = {
    "scenery-asset-rebuild",
    "scenery-asset-qa",
    "xplane12-export",
    "msfs2024-export",
    "release-preflight",
}

FORBIDDEN_TRACKED_PATTERNS = (
    re.compile(r"(^|/)local-only/"),
    re.compile(r"(^|/)work/"),
    re.compile(r"\.blend\d*$"),
    re.compile(r"\.(mp4|wav|zip|pem|key|pfx|p12|token|secrets)$"),
    re.compile(r"(^|/)\.env(\.|$)"),
)


def _parse_frontmatter(text: str) -> dict[str, str]:
    match = re.match(r"^---\n(.*?)\n---\n", text, re.DOTALL)
    assert match, "SKILL.md must begin with YAML frontmatter delimited by ---"
    data: dict[str, str] = {}
    for line in match.group(1).splitlines():
        if not line.strip() or line.strip().startswith("#"):
            continue
        key, sep, value = line.partition(":")
        assert sep == ":", f"Malformed frontmatter line: {line!r}"
        data[key.strip()] = value.strip().strip('"').strip("'")
    return data


def test_agent_skills_exist_and_have_valid_frontmatter() -> None:
    skill_files = sorted(SKILLS_DIR.glob("*/SKILL.md"))
    found_names = {p.parent.name for p in skill_files}
    assert REQUIRED_SKILLS.issubset(found_names)

    for skill_file in skill_files:
        fm = _parse_frontmatter(skill_file.read_text(encoding="utf-8"))
        assert fm.get("name") == skill_file.parent.name, (
            f"Frontmatter name in {skill_file} must match directory name"
        )
        assert len(fm.get("description", "")) >= 20, (
            f"Frontmatter description in {skill_file} is missing or too short"
        )


def test_target_manifests_schema_and_skill_links() -> None:
    targets = sorted((ROOT / "targets").glob("*/target.json"))
    assert {t.parent.name for t in targets} == {"xplane12", "msfs2024"}

    for path in targets:
        data = json.loads(path.read_text(encoding="utf-8"))
        assert data["id"] == path.parent.name
        assert data["status"] in {"planned", "in_progress", "verified"}
        assert isinstance(data["verified_in_sim"], bool)
        if data["status"] == "planned":
            assert data["verified_in_sim"] is False
        for key in ("model", "editor", "runtime", "output", "skill"):
            assert data.get(key), f"Missing '{key}' in {path}"
        skill_path = SKILLS_DIR / data["skill"] / "SKILL.md"
        assert skill_path.is_file(), f"Target skill not found: {skill_path}"


def test_airport_manifest_hashes_are_sha256() -> None:
    for manifest in sorted((ROOT / "airports").glob("*/airport.json")):
        data = json.loads(manifest.read_text(encoding="utf-8"))
        assert re.fullmatch(r"[A-Z]{4}", data["icao"])
        assert re.fullmatch(r"v\d+\.\d+\.\d+", data["release"])
        for asset_name, sha in data["assets"].items():
            assert re.fullmatch(r"[0-9a-f]{64}", sha), (
                f"Invalid SHA-256 for {asset_name}"
            )


def test_markdown_local_links_resolve() -> None:
    md_files = [
        ROOT / "README.md",
        ROOT / "AGENTS.md",
        ROOT / "LICENSING.md",
        *sorted((ROOT / "docs").glob("*.md")),
        *sorted(SKILLS_DIR.glob("*/SKILL.md")),
        ROOT / "airports/ROMY/README.md",
        ROOT / "airports/ROMY/AGENTS.md",
    ]
    link_re = re.compile(r"!?\[[^\]]*\]\(([^)]+)\)")
    broken: list[str] = []

    for md_path in md_files:
        text = md_path.read_text(encoding="utf-8")
        # Strip fenced code blocks before checking links.
        text_no_code = re.sub(r"```.*?```", "", text, flags=re.DOTALL)
        text_no_code = re.sub(r"~~~.*?~~~", "", text_no_code, flags=re.DOTALL)
        for target in link_re.findall(text_no_code):
            if target.startswith(("http://", "https://", "mailto:", "#")):
                continue
            rel = target.split("#", 1)[0]
            if not rel:
                continue
            resolved = (md_path.parent / rel).resolve()
            if not resolved.exists():
                broken.append(f"{md_path.relative_to(ROOT)} -> {target}")

    assert not broken, "Broken local Markdown links:\n" + "\n".join(broken)


def test_no_forbidden_files_tracked_in_git() -> None:
    result = subprocess.run(
        ["git", "ls-files"],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=True,
    )
    violations = [
        path
        for path in result.stdout.splitlines()
        if any(pattern.search(path) for pattern in FORBIDDEN_TRACKED_PATTERNS)
    ]
    assert not violations, "Forbidden tracked files:\n" + "\n".join(violations)
