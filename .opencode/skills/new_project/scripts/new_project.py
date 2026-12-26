#!/usr/bin/env python3
"""Create a new processed project skeleton under projects/processed/<name>.

Creates the standard folders (cad, exports, stl, gcode), .gitkeep files in
empty directories and a README.md from docs/templates/project-README.md.

Usage:
    new_project.py NAME [--dst DIR] [--dry-run] [--interactive]
                       [--purpose TEXT] [--version TEXT] [--material TEXT]
                       [--printer TEXT] [--slicer-profile TEXT] [--notes TEXT]
"""

from __future__ import annotations

import argparse
import re
import subprocess
import sys
from pathlib import Path

SUBDIRS = ("cad", "exports", "stl", "gcode")
GITKEEP_DIRS = ("cad", "exports", "stl", "gcode")
FORBIDDEN_NAMES = {"final", "final2", "final_final", "new", "copy"}
NAME_RE = re.compile(r"^[a-z0-9]+(?:_[a-z0-9]+)*$")

METADATA_FIELDS = (
    ("purpose", "Назначение", "Назначение"),
    ("version", "Версия", "Версия"),
    ("material", "Материал", "Материал"),
    ("printer", "Принтер", "Принтер"),
    ("slicer_profile", "Профиль слайсера", "Профиль слайсера"),
    ("notes", "Заметки", "Заметки"),
)

FALLBACK_TEMPLATE = """# <project_name>

- **Назначение**: —
- **Версия**: —
- **Материал**: —
- **Принтер**: —
- **Профиль слайсера**: —
- **Статус**: draft
- **Заметки**:
"""


def find_repo_root() -> Path:
    try:
        out = subprocess.check_output(
            ["git", "rev-parse", "--show-toplevel"],
            stderr=subprocess.DEVNULL,
            text=True,
        ).strip()
        if out:
            return Path(out)
    except (OSError, subprocess.CalledProcessError):
        pass
    return Path.cwd()


def validate_name(name: str) -> str | None:
    if not NAME_RE.match(name):
        return (
            f"invalid project name: {name!r}; "
            "use lowercase latin letters, digits and underscores (snake_case)"
        )
    if name in FORBIDDEN_NAMES:
        return f"forbidden project name: {name!r}"
    return None


def load_template(repo_root: Path) -> str:
    template = repo_root / "docs" / "templates" / "project-README.md"
    if template.is_file():
        return template.read_text(encoding="utf-8")
    return FALLBACK_TEMPLATE


def render_readme(template: str, name: str) -> str:
    if "# <project_name>" in template:
        return template.replace("# <project_name>", f"# {name}")
    return f"# {name}\n\n{template.lstrip()}"


def clean_value(value: str | None) -> str | None:
    if value is None:
        return None
    value = " ".join(value.split())
    return value or None


def apply_metadata(readme: str, metadata: dict[str, str | None]) -> str:
    lines = readme.splitlines()
    for i, line in enumerate(lines):
        for key, label, _ in METADATA_FIELDS:
            value = metadata.get(key)
            value = clean_value(value)
            if value is None:
                continue
            prefix = f"- **{label}**:"
            if line.startswith(prefix):
                lines[i] = f"{prefix} {value}"
                break
    suffix = "\n" if readme.endswith("\n") else ""
    return "\n".join(lines) + suffix


def collect_interactive(metadata: dict[str, str | None]) -> None:
    print("Введите данные проекта (Enter — оставить «—»):")
    for key, _, prompt_label in METADATA_FIELDS:
        if metadata.get(key):
            continue
        default = "—"
        answer = input(f"  {prompt_label} [{default}]: ").strip()
        metadata[key] = answer or default


def main() -> int:
    repo_root = find_repo_root()
    parser = argparse.ArgumentParser(
        description="Create a new processed project skeleton in projects/processed/.",
    )
    parser.add_argument("name", help="project name in snake_case")
    parser.add_argument("--dst", type=Path, default=repo_root / "projects",
                        help="projects root; project is created in <dst>/processed/<name> (default: <repo>/projects)")
    parser.add_argument("--dry-run", action="store_true",
                        help="print planned actions without creating files")
    parser.add_argument("--interactive", action="store_true",
                        help="prompt for README metadata fields (Назначение, Версия, Материал, Принтер, Профиль слайсера, Заметки)")
    parser.add_argument("--purpose", help="README field: Назначение")
    parser.add_argument("--version", help="README field: Версия")
    parser.add_argument("--material", help="README field: Материал")
    parser.add_argument("--printer", help="README field: Принтер")
    parser.add_argument("--slicer-profile", dest="slicer_profile",
                        help="README field: Профиль слайсера")
    parser.add_argument("--notes", help="README field: Заметки")
    args = parser.parse_args()

    error = validate_name(args.name)
    if error:
        sys.exit(error)

    dst = args.dst.resolve()
    project_dir = dst / "processed" / args.name
    if project_dir.exists():
        sys.exit(f"project already exists: {project_dir}")

    metadata = {
        "purpose": args.purpose,
        "version": args.version,
        "material": args.material,
        "printer": args.printer,
        "slicer_profile": args.slicer_profile,
        "notes": args.notes,
    }
    if args.interactive:
        collect_interactive(metadata)

    template = load_template(repo_root)
    readme = apply_metadata(render_readme(template, args.name), metadata)

    if args.dry_run:
        print(f"mkdir: {project_dir}")
        for sub in SUBDIRS:
            print(f"mkdir: {project_dir / sub}")
        for sub in GITKEEP_DIRS:
            print(f"touch: {project_dir / sub / '.gitkeep'}")
        print(f"write: {project_dir / 'README.md'}")
        print(f"[dry-run] project: {args.name} -> {project_dir}")
        return 0

    for sub in SUBDIRS:
        (project_dir / sub).mkdir(parents=True, exist_ok=True)
    for sub in GITKEEP_DIRS:
        sub_dir = project_dir / sub
        if not any(sub_dir.iterdir()):
            (sub_dir / ".gitkeep").touch()
    (project_dir / "README.md").write_text(readme, encoding="utf-8")

    print(f"[done] project: {args.name} -> {project_dir}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
