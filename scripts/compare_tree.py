#!/usr/bin/env python3
"""Compare the files the site serves on master with the built site in dist/.

    npm run build
    python3 scripts/compare_tree.py                # against origin/master (git fetch first)
    python3 scripts/compare_tree.py --ref <ref>

Before the Astro build, Cloudflare Pages published the repo root as it is, so the files master serves are the files in
its git tree, less the ones that only exist for the repo (ignored()). Each is compared with dist/ by path and by git blob
hash, so nothing is checked out. Prints the added, removed and changed files and fails if there are any.
Standard library only.
"""

from __future__ import annotations

import argparse
import hashlib
import subprocess
import sys

import site_paths

# Repo-only files on master: not part of the site, so not expected in dist/.
IGNORED_DIRS = ("scripts/", "docs/", ".github/", "language/_src/", "node_modules/")


def ignored(path: str) -> bool:
    top_level_file = "/" not in path
    return path.startswith(IGNORED_DIRS) or (top_level_file and (path.endswith(".md") or path.startswith(".")))


def served_on(ref: str) -> dict[str, str]:
    """path -> blob hash of every file the site served at `ref`."""
    out = subprocess.run(["git", "ls-tree", "-r", "-z", ref], cwd=site_paths.REPO, check=True,
                         capture_output=True, text=True).stdout
    files = {}
    for entry in filter(None, out.split("\0")):
        meta, path = entry.split("\t", 1)
        mode, kind, blob = meta.split()
        if kind != "blob" or ignored(path):
            continue
        if mode == "120000":
            sys.exit(f"{ref}:{path} is a symlink; compare_tree.py doesn't handle those")
        files[path] = blob
    return files


def blob_hash(data: bytes) -> str:
    """The id git gives a file with this content."""
    return hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()


def built() -> dict[str, str]:
    """path -> blob hash of every file in dist/."""
    dist = site_paths.built()
    return {f.relative_to(dist).as_posix(): blob_hash(f.read_bytes()) for f in dist.rglob("*") if f.is_file()}


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--ref", default="origin/master",
                    help="the git ref whose served files to compare with (default: origin/master; a local master may be stale)")
    args = ap.parse_args()

    before, after = served_on(args.ref), built()
    added = sorted(after.keys() - before.keys())
    removed = sorted(before.keys() - after.keys())
    changed = sorted(p for p in before.keys() & after.keys() if before[p] != after[p])
    for label, paths in (("added", added), ("removed", removed), ("changed", changed)):
        for p in paths:
            print(f"{label}: {p}")
    print(f"{args.ref}: {len(before)} served file(s); dist/: {len(after)} file(s); "
          f"{len(added)} added, {len(removed)} removed, {len(changed)} changed")
    return 1 if added or removed or changed else 0


if __name__ == "__main__":
    raise SystemExit(main())
