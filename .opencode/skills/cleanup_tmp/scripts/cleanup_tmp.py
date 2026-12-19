#!/usr/bin/env python3
"""Delete raw files from tmp/ that are already present in projects/.

A source file is considered imported when a file with the same SHA-256 hash
exists anywhere under the destination (projects/) tree. This works after
copying/renaming by reorganize_raw and never deletes unmatched leftovers.

Usage:
    cleanup_tmp.py [--src DIR] [--dst DIR] [--apply] [--prune-empty]
"""

from __future__ import annotations

import argparse
import hashlib
import os
import subprocess
import sys
from pathlib import Path

IGNORE_DIRS = {".git", "__pycache__"}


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


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def iter_files(root: Path):
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = sorted(d for d in dirnames if d not in IGNORE_DIRS)
        for name in sorted(filenames):
            path = Path(dirpath) / name
            if path.is_file() and not path.is_symlink():
                yield path


def main() -> int:
    repo_root = find_repo_root()
    parser = argparse.ArgumentParser(
        description="Delete tmp files that are already imported into projects/.",
    )
    parser.add_argument("--src", type=Path, default=repo_root / "tmp",
                        help="raw source directory (default: <repo>/tmp)")
    parser.add_argument("--dst", type=Path, default=repo_root / "projects",
                        help="imported projects tree (default: <repo>/projects)")
    parser.add_argument("--apply", action="store_true",
                        help="actually delete matched files (default: dry-run)")
    parser.add_argument("--dry-run", action="store_true",
                        help="only show what would be deleted (default)")
    parser.add_argument("--prune-empty", action="store_true",
                        help="remove directories that became empty after deletion")
    args = parser.parse_args()

    src = args.src.resolve()
    dst = args.dst.resolve()
    if not src.is_dir():
        sys.exit(f"source not found: {src}")
    if not dst.is_dir():
        sys.exit(f"destination not found: {dst}")
    if src == dst or dst in src.parents or src in dst.parents:
        sys.exit(f"refusing to clean overlapping paths: {src} and {dst}")

    src_files = list(iter_files(src))
    needed_sizes = {p.stat().st_size for p in src_files}

    imported_hashes: set[str] = set()
    for path in iter_files(dst):
        if path.stat().st_size in needed_sizes:
            imported_hashes.add(sha256(path))

    matched: list[Path] = []
    kept: list[Path] = []
    for path in src_files:
        if sha256(path) in imported_hashes:
            matched.append(path)
        else:
            kept.append(path)

    mode = "apply" if args.apply else "dry-run"
    # Print all matched relative to src to make verification easy.
    for path in matched:
        print(f"delete: {path.relative_to(src)}")

    if args.apply:
        for path in matched:
            path.unlink()
        if args.prune_empty:
            for dirpath, dirnames, filenames in os.walk(src, topdown=False):
                d = Path(dirpath)
                if d == src:
                    continue
                try:
                    d.rmdir()
                except OSError:
                    pass

    print(f"[{mode}] scanned: {len(src_files)}, delete: {len(matched)}, keep: {len(kept)}")
    if kept:
        print("kept (not found in projects):")
        for path in kept:
            print(f"  {path.relative_to(src)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
