#!/usr/bin/env python3
"""Run deterministic checks for the public agent-skills repository."""

from __future__ import annotations

import json
import re
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SKILLS = ROOT / "skills"
FRONTMATTER = re.compile(r"^---\n(.*?)\n---\n", re.DOTALL)
LINK = re.compile(r"\[[^\]]+\]\(([^)]+)\)")


def read_frontmatter(skill_file: Path) -> dict[str, str]:
    content = skill_file.read_text(encoding="utf-8")
    match = FRONTMATTER.match(content)
    if not match:
        raise ValueError(f"missing frontmatter: {skill_file.relative_to(ROOT)}")
    values: dict[str, str] = {}
    for line in match.group(1).splitlines():
        key, separator, value = line.partition(":")
        if separator:
            values[key.strip()] = value.strip().strip('"')
    if not values.get("name") or not values.get("description"):
        raise ValueError(f"frontmatter needs name and description: {skill_file}")
    if not re.fullmatch(r"[a-z0-9-]+", values["name"]):
        raise ValueError(f"skill name is not kebab-case: {values['name']}")
    return values


def check_links(skill_file: Path) -> None:
    for target in LINK.findall(skill_file.read_text(encoding="utf-8")):
        if target.startswith(("http://", "https://", "#")):
            continue
        path = (skill_file.parent / target.split("#", 1)[0]).resolve()
        if not path.exists():
            raise ValueError(
                f"broken relative link in {skill_file.relative_to(ROOT)}: {target}"
            )


def check_json_files() -> None:
    for path in ROOT.rglob("*.json"):
        json.loads(path.read_text(encoding="utf-8"))


def check_python_files() -> None:
    python_files = [str(path) for path in ROOT.rglob("*.py")]
    if python_files:
        subprocess.run([sys.executable, "-m", "py_compile", *python_files], check=True)


def package_skill(skill_dir: Path, output_dir: Path) -> Path:
    archive = output_dir / f"{skill_dir.name}.zip"
    with zipfile.ZipFile(archive, "w", zipfile.ZIP_DEFLATED) as bundle:
        for path in skill_dir.rglob("*"):
            if not path.is_file() or "__pycache__" in path.parts:
                continue
            bundle.write(path, Path(skill_dir.name) / path.relative_to(skill_dir))
        bundle.write(ROOT / "LICENSE", Path(skill_dir.name) / "LICENSE")
    return archive


def main() -> int:
    if not (ROOT / "LICENSE").is_file():
        raise ValueError("repository LICENSE is missing")
    skill_dirs = sorted(path for path in SKILLS.iterdir() if path.is_dir())
    if not skill_dirs:
        raise ValueError("skills directory is empty")
    for skill_dir in skill_dirs:
        metadata = read_frontmatter(skill_dir / "SKILL.md")
        if metadata["name"] != skill_dir.name:
            raise ValueError(f"directory/name mismatch: {skill_dir.name}")
        check_links(skill_dir / "SKILL.md")
        for markdown_file in skill_dir.rglob("*.md"):
            check_links(markdown_file)
    check_json_files()
    check_python_files()
    with tempfile.TemporaryDirectory() as temporary_dir:
        archives = [package_skill(skill_dir, Path(temporary_dir)) for skill_dir in skill_dirs]
        if len(archives) != len(skill_dirs):
            raise ValueError("archive count does not match skill count")
    print(f"verified {len(skill_dirs)} skills")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        print(f"verification failed: {error}", file=sys.stderr)
        raise SystemExit(1)
