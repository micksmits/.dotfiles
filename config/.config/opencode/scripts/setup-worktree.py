"""Populate missing, ignored local env files without exposing their contents."""

import os
from pathlib import Path
import shutil
import subprocess
import sys


def git(*args, cwd=None):
    return subprocess.check_output(["git", *args], cwd=cwd)


def ignored(root, relative):
    return subprocess.run(
        ["git", "check-ignore", "-q", "--", str(relative)], cwd=root
    ).returncode == 0


def main():
    destination = Path(os.fsdecode(git("rev-parse", "--show-toplevel")).strip())
    records = git("worktree", "list", "--porcelain", "-z").split(b"\0")
    source = Path(os.fsdecode(next(r[9:] for r in records if r.startswith(b"worktree "))))
    if not source.is_dir():
        raise RuntimeError(f"Main checkout unavailable: {source}")

    excluded = {
        ".git", "node_modules", ".next", "dist", "build", "out",
        ".turbo", "coverage", ".cache", ".venv", "venv",
    }
    files = []

    def walk_error(error):
        raise error

    for root, directories, names in os.walk(source, onerror=walk_error):
        directories[:] = [name for name in directories if name not in excluded]
        for name in sorted(names):
            if name in {".env", ".env.local"} or (name.startswith(".env.") and name.endswith(".local")):
                relative = (Path(root) / name).relative_to(source)
                if ignored(source, relative):
                    files.append(relative)

    if not files:
        raise RuntimeError(f"No Git-ignored local env files found in {source}")

    # Validate every destination before copying any secrets.
    for relative in files:
        target = destination / relative
        if not target.resolve().is_relative_to(destination.resolve()):
            raise RuntimeError(f"Destination escapes checkout: {relative}")
        if not ignored(destination, relative):
            raise RuntimeError(f"Destination is not Git-ignored: {relative}")
        if target.is_symlink():
            raise RuntimeError(f"Destination is a symlink, not an independent copy: {relative}")
        if target.exists() and not target.is_file():
            raise RuntimeError(f"Destination is not a file: {relative}")

    copied = 0
    for relative in files:
        target = destination / relative
        if target.exists():
            print(f"Preserved: {relative}")
            continue
        target.parent.mkdir(parents=True, exist_ok=True)
        descriptor = os.open(target, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
        try:
            with os.fdopen(descriptor, "wb") as output, (source / relative).open("rb") as input_file:
                shutil.copyfileobj(input_file, output)
        except BaseException:
            target.unlink()
            raise
        copied += 1
        print(f"Copied: {relative}")

    for relative in files:
        if not (destination / relative).is_file() or not ignored(destination, relative):
            raise RuntimeError(f"Verification failed: {relative}")
    print(f"Verified {len(files)} Git-ignored files: {copied} copied, {len(files) - copied} preserved.")


if __name__ == "__main__":
    try:
        main()
    except (OSError, RuntimeError, subprocess.CalledProcessError, StopIteration) as error:
        print(f"Worktree setup failed: {error}", file=sys.stderr)
        sys.exit(1)
