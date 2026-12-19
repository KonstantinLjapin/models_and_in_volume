#!/usr/bin/env python3
"""Reorganize raw 3D-print files into the project archive layout.

Reads a raw source tree (one folder per project, files mixed together),
routes files by extension into projects/processed/<name>/{cad,exports,stl,gcode}
and creates a project README from the template.

Defaults are resolved relative to the repository root, so the script works
from anywhere inside the repo and from inside the skill directory.

Usage:
    reorganize.py [--src DIR] [--dst DIR] [--map FILE] [--replace] [--dry-run]
"""

from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

ROUTES = {
    ".fcstd": "cad",
    ".stl": "stl",
    ".gcode": "gcode",
    ".step": "exports",
    ".stp": "exports",
    ".3mf": "exports",
    ".pdf": "exports",
    ".dxf": "exports",
}

SKIP_EXT = {".fcbak", ".fcstd1", ".tmp", ".bak"}
IGNORE_DIRS = {".git", "__pycache__"}
PROCESSED_DIR = "processed"
DOWNLOADED_DIR = "downloaded"

TRANSLIT = {
    "а": "a", "б": "b", "в": "v", "г": "g", "д": "d", "е": "e",
    "ё": "e", "ж": "zh", "з": "z", "и": "i", "й": "y", "к": "k",
    "л": "l", "м": "m", "н": "n", "о": "o", "п": "p", "р": "r",
    "с": "s", "т": "t", "у": "u", "ф": "f", "х": "kh", "ц": "ts",
    "ч": "ch", "ш": "sh", "щ": "shch", "ъ": "", "ы": "y", "ь": "",
    "э": "e", "ю": "yu", "я": "ya",
}

README_TEMPLATE = """# {name}

- **Назначение**: —
- **Версия**: —
- **Материал**: —
- **Принтер**: —
- **Профиль слайсера**: —
- **Статус**: draft
- **Заметки**: Импортировано из репозитория `models_and_in_volume`, исходная папка `{original}`.
  CAD: {cad}.
  Производные (STL/G-code, локально, вне git): {derived}.
"""

README_MAPPING_RE = re.compile(r"исходная папка `([^`]+)`")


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

    for parent in [Path(__file__).resolve().parent, *Path.cwd().resolve().parents]:
        probe = parent
        while True:
            if (probe / ".git").exists() or (probe / "projects").is_dir():
                return probe
            if probe.parent == probe:
                break
            probe = probe.parent
    return Path.cwd()


def slugify(name: str) -> str:
    lowered = name.strip().lower()
    transliterated = "".join(TRANSLIT.get(ch, ch) for ch in lowered)
    slug = re.sub(r"[^a-z0-9]+", "_", transliterated).strip("_")
    return slug or "project"


def load_json_map(path: Path) -> dict[str, str]:
    if not path.is_file():
        return {}
    with path.open(encoding="utf-8") as fh:
        data = json.load(fh)
    if not isinstance(data, dict):
        sys.exit(f"mapping must be a JSON object: {path}")
    return {str(k): str(v) for k, v in data.items()}


def infer_mapping_from_projects(processed: Path) -> dict[str, str]:
    inferred: dict[str, str] = {}
    if not processed.is_dir():
        return inferred
    for entry in sorted(processed.iterdir()):
        readme = entry / "README.md"
        if not entry.is_dir() or not readme.is_file():
            continue
        try:
            text = readme.read_text(encoding="utf-8")
        except OSError:
            continue
        match = README_MAPPING_RE.search(text)
        if match:
            inferred.setdefault(match.group(1), entry.name)
    return inferred


def route_files(src_dir: Path, skip_list: list[Path]):
    routed = []
    for root, dirs, files in os.walk(src_dir):
        dirs[:] = sorted(d for d in dirs if d not in IGNORE_DIRS)
        for fname in sorted(files):
            src_file = Path(root) / fname
            ext = src_file.suffix.lower()
            if ext in SKIP_EXT:
                skip_list.append(src_file)
                continue
            sub = ROUTES.get(ext)
            if sub is None:
                skip_list.append(src_file)
                continue
            rel_parent = src_file.parent.relative_to(src_dir)
            routed.append((sub, rel_parent / fname, src_file))
    return routed


def main() -> int:
    repo_root = find_repo_root()
    script_dir = Path(__file__).resolve().parent

    parser = argparse.ArgumentParser(
        description="Reorganize raw project folders into projects/processed/ layout.",
    )
    parser.add_argument("--src", type=Path, default=repo_root / "tmp" / "remote",
                        help="raw source directory (default: <repo>/tmp/remote)")
    parser.add_argument("--dst", type=Path, default=repo_root / "projects",
                        help="projects root; results go to <dst>/processed/<name> (default: <repo>/projects)")
    parser.add_argument("--map", dest="map_file", type=Path, default=None,
                        help="JSON file with {source_folder: project_name} mapping")
    parser.add_argument("--replace", action="store_true",
                        help="delete existing mapped project folder before repopulating")
    parser.add_argument("--dry-run", action="store_true",
                        help="print planned actions without changing files")
    args = parser.parse_args()

    src = args.src.resolve()
    dst = args.dst.resolve()
    processed = dst / PROCESSED_DIR

    if not src.is_dir():
        sys.exit(f"source not found: {src}")

    mapping = load_json_map(script_dir / "mapping.json")
    if args.map_file:
        mapping.update(load_json_map(args.map_file.resolve()))
    for original, name in infer_mapping_from_projects(processed).items():
        mapping.setdefault(original, name)

    project_dirs = sorted(
        p for p in src.iterdir()
        if p.is_dir() and p.name not in IGNORE_DIRS
    )
    if not project_dirs:
        sys.exit(f"no project folders found in: {src}")

    total = 0
    skipped: list[Path] = []
    for src_dir in project_dirs:
        name = mapping.get(src_dir.name) or slugify(src_dir.name)
        dst_dir = processed / name

        if args.replace and dst_dir.exists():
            if args.dry_run:
                print(f"replace: {dst_dir}")
            else:
                shutil.rmtree(dst_dir)

        routed = route_files(src_dir, skipped)
        cad_files = []
        derived_files = []

        for sub, rel_path, src_file in routed:
            target = dst_dir / sub / rel_path
            if args.dry_run:
                print(f"copy: {src_file} -> {target}")
            else:
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(src_file, target)
            label = (Path(sub) / rel_path).as_posix()
            if sub == "cad":
                cad_files.append(label)
            else:
                derived_files.append(label)
            total += 1

        if not args.dry_run:
            processed.mkdir(parents=True, exist_ok=True)
            downloaded = dst / DOWNLOADED_DIR
            if not downloaded.exists():
                downloaded.mkdir(parents=True, exist_ok=True)
                (downloaded / ".gitkeep").touch()
            for sub in ("cad", "exports", "stl", "gcode"):
                (dst_dir / sub).mkdir(parents=True, exist_ok=True)
            for sub in ("cad", "exports"):
                path = dst_dir / sub
                if not any(path.iterdir()):
                    (path / ".gitkeep").touch()

            cad_note = ", ".join(f"`{f}`" for f in cad_files) if cad_files else "—"
            derived_note = (
                ", ".join(f"`{f}`" for f in derived_files) if derived_files else "—"
            )
            (dst_dir / "README.md").write_text(
                README_TEMPLATE.format(
                    name=name,
                    original=src_dir.name,
                    cad=cad_note,
                    derived=derived_note,
                ),
                encoding="utf-8",
            )
        else:
            print(f"project: {src_dir.name} -> {dst_dir}")

    mode = "dry-run" if args.dry_run else "done"
    print(f"[{mode}] projects: {len(project_dirs)}, files: {total}")
    if skipped:
        print("skipped (temporary/unknown):")
        for path in skipped:
            print(f"  {path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
