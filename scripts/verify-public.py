#!/usr/bin/env python3
"""Validate tracked skill files and build verified standalone ZIPs."""

import argparse
import hashlib
import json
import re
import stat
import subprocess
import tempfile
from pathlib import Path, PurePosixPath
from urllib.parse import unquote, urlsplit
from xml.etree import ElementTree
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

import yaml

ROOT = Path(__file__).resolve().parents[1]
FRONTMATTER = re.compile(r"\A---\n(.*?)\n---\n", re.DOTALL)
SKILL_NAME = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")
MARKDOWN_LINK = re.compile(r"\[[^\]\n]+\]\((<[^>\n]+>|[^\s)]+)")
METADATA_KEYS = {
    "name",
    "description",
    "license",
    "compatibility",
    "metadata",
    "allowed-tools",
}


def tracked_paths() -> list[Path]:
    result = subprocess.check_output(["git", "ls-files", "-z"], cwd=ROOT)
    files = [ROOT / name for name in result.decode("utf-8").split("\0") if name]
    for path in files:
        if (
            path.is_symlink()
            or not path.is_file()
            or not path.resolve().is_relative_to(ROOT)
        ):
            raise ValueError(
                f"expected a regular tracked file: {path.relative_to(ROOT)}"
            )
    return files


def validate_metadata(skill_file: Path) -> None:
    match = FRONTMATTER.match(skill_file.read_text(encoding="utf-8"))
    metadata = yaml.safe_load(match[1]) if match else None
    if not isinstance(metadata, dict) or metadata.keys() - METADATA_KEYS:
        raise ValueError(f"invalid skill frontmatter: {skill_file.relative_to(ROOT)}")
    name = metadata.get("name")
    if (
        name != skill_file.parent.name
        or len(name) > 64
        or not SKILL_NAME.fullmatch(name)
    ):
        raise ValueError(f"invalid skill name: {skill_file.relative_to(ROOT)}")
    description = metadata.get("description")
    if (
        not isinstance(description, str)
        or not description.strip()
        or len(description) > 1024
        or "<" in description
        or ">" in description
    ):
        raise ValueError(f"invalid skill description: {skill_file.relative_to(ROOT)}")


def validate_file(path: Path, tracked: set[Path]) -> None:
    if path.suffix == ".md":
        for target in MARKDOWN_LINK.findall(path.read_text(encoding="utf-8")):
            link = urlsplit(target.strip("<>"))
            if link.scheme or link.netloc or not link.path:
                continue
            destination = (path.parent / unquote(link.path)).resolve()
            if destination not in tracked:
                raise ValueError(
                    f"untracked relative link in {path.relative_to(ROOT)}: {target}"
                )
    elif path.suffix == ".json":
        json.loads(path.read_text(encoding="utf-8"))
    elif path.suffix in {".yaml", ".yml"}:
        yaml.safe_load(path.read_text(encoding="utf-8"))
    elif path.suffix == ".py":
        compile(path.read_bytes(), str(path), "exec")


def validate_svg_example() -> None:
    example = ROOT / "skills/svg-illustration/examples/projected-cart.mjs"
    output = subprocess.check_output(["node", str(example)], cwd=ROOT)
    svg = ElementTree.fromstring(output)
    if svg.tag != "{http://www.w3.org/2000/svg}svg" or not svg.get("viewBox"):
        raise ValueError("SVG example must produce an SVG root with a viewBox")


def write_archive(
    output: Path, skill_dir: Path, files: list[Path], license_path: Path
) -> Path:
    contents = {
        path.relative_to(skill_dir.parent).as_posix(): path.read_bytes()
        for path in files
    }
    notice_path = str(PurePosixPath(skill_dir.name) / "LICENSE")
    contents.setdefault(notice_path, license_path.read_bytes())
    archive = output / f"{skill_dir.name}.zip"
    with ZipFile(archive, "w") as bundle:
        # Stable entry metadata keeps file mtimes and host permissions out of the artifact.
        for name, data in sorted(contents.items()):
            entry = ZipInfo(name)
            entry.create_system = 3
            entry.external_attr = (stat.S_IFREG | 0o644) << 16
            bundle.writestr(entry, data, compress_type=ZIP_DEFLATED)
    with ZipFile(archive) as bundle:
        if bundle.namelist() != sorted(contents) or any(
            bundle.read(name) != data for name, data in contents.items()
        ):
            raise ValueError(f"archive contents differ from source: {archive.name}")
    return archive


def build_archives(
    output: Path, skills: dict[Path, list[Path]], license_path: Path
) -> None:
    output.mkdir(parents=True, exist_ok=True)
    archives = [
        write_archive(output, folder, files, license_path)
        for folder, files in skills.items()
    ]
    with (output / "SHA256SUMS.txt").open(
        "w", encoding="utf-8", newline="\n"
    ) as manifest:
        for archive in archives:
            manifest.write(
                f"{hashlib.sha256(archive.read_bytes()).hexdigest()}  {archive.name}\n"
            )


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--output", type=Path, help="save the checked ZIPs and SHA-256 manifest"
    )
    args = parser.parse_args()

    paths = tracked_paths()
    tracked = {path.resolve() for path in paths}
    license_path = ROOT / "LICENSE"
    if license_path not in tracked or not license_path.stat().st_size:
        raise ValueError("repository LICENSE must be tracked and nonempty")

    skills: dict[Path, list[Path]] = {}
    for path in paths:
        validate_file(path, tracked)
        parts = path.relative_to(ROOT).parts
        if parts[0] != "skills":
            continue
        if len(parts) < 3:
            raise ValueError(
                f"skill file must be inside a named directory: {path.relative_to(ROOT)}"
            )
        skill_dir = ROOT / "skills" / parts[1]
        skills.setdefault(skill_dir, []).append(path)

    if not skills:
        raise ValueError("no tracked skills found")
    for folder in skills:
        if folder / "SKILL.md" not in tracked:
            raise ValueError(f"{folder.name} is missing a tracked SKILL.md")
        validate_metadata(folder / "SKILL.md")

    validate_svg_example()
    if args.output:
        build_archives(args.output, skills, license_path)
    else:
        with tempfile.TemporaryDirectory() as temporary_dir:
            build_archives(Path(temporary_dir), skills, license_path)
    print(f"Validated {len(skills)} skills and ZIPs")


if __name__ == "__main__":
    main()
