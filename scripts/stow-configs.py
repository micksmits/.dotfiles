#!/usr/bin/env python3
"""Back up conflicting files, then let GNU Stow manage all symlinks."""
import argparse
import datetime
import os
from pathlib import Path
import re
import shutil
import subprocess

PACKAGES = ('git', 'zsh', 'config')


def managed_files(repo):
    patterns = ignore_patterns(repo)
    for package in PACKAGES:
        root = repo / package
        if not root.is_dir():
            continue
        for base, directories, names in os.walk(root):
            def ignored(path):
                relative = path.relative_to(root).as_posix()
                return any(re.search(pattern + '$', relative) for pattern in patterns)
            directories[:] = sorted(d for d in directories if not ignored(Path(base) / d))
            for name in sorted(names):
                source = Path(base) / name
                if not ignored(source):
                    yield source, source.relative_to(root)


def ignore_patterns(repo):
    # Simple regexes shared with Stow itself, not Git's unrelated ignore rules.
    path = repo / 'config/.stow-local-ignore'
    return [line.strip() for line in path.read_text().splitlines()
            if line.strip() and not line.lstrip().startswith('#')]


def stow_command(repo, home):
    command = ['stow', '--dir=' + str(repo), '--target=' + str(home),
               '--no-folding', '--restow', '--verbose=1']
    command += ['--ignore=' + pattern for pattern in ignore_patterns(repo)]
    return command + [package for package in PACKAGES if (repo / package).is_dir()]


def install(repo, home, dry_run=False):
    if shutil.which('stow') is None:
        raise RuntimeError('GNU Stow is required. Run ./install to set everything up.')
    files = list(managed_files(repo))
    # A symlinked parent could make writes affect a different tree. Leave it
    # untouched unless every managed target beneath it is already correct.
    for source, relative in files:
        target = home / relative
        if target.is_symlink() and target.resolve() == source.resolve():
            continue
        for parent in target.parents:
            if parent == home:
                break
            if parent.is_symlink():
                raise RuntimeError('Symlinked parent needs manual review: ' + str(parent))
            if parent.exists() and not parent.is_dir():
                raise RuntimeError('Non-directory parent needs manual review: ' + str(parent))

    backup = None
    conflicts = False
    for source, relative in files:
        target = home / relative
        if target.is_symlink() and target.resolve() == source.resolve():
            continue
        if os.path.lexists(target):
            conflicts = True
            print('BACKUP ' + str(target))
            if not dry_run:
                if backup is None:
                    stamp = datetime.datetime.now().strftime('%Y%m%d-%H%M%S-%f')
                    backup = home / '.local/state/dotfiles/backups' / stamp
                    backup.mkdir(parents=True, mode=0o700)
                destination = backup / relative
                destination.parent.mkdir(parents=True, exist_ok=True)
                shutil.move(str(target), str(destination))
    if backup:
        print('Original files preserved in ' + str(backup))
    command = stow_command(repo, home)
    if dry_run:
        result = subprocess.run(command + ['--simulate'])
        if result.returncode and conflicts:
            print('Stow found conflicts; the real run backs up the files listed above first.')
        else:
            result.check_returncode()
    else:
        # Validate Stow's whole plan after backing up, before it changes links.
        subprocess.run(command + ['--simulate'], check=True)
        subprocess.run(command, check=True)
    return backup


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--repo', type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument('--home', type=Path, default=Path.home())
    parser.add_argument('--dry-run', action='store_true')
    args = parser.parse_args()
    install(args.repo.resolve(), args.home.resolve(), args.dry_run)


if __name__ == '__main__':
    main()
