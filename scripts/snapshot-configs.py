#!/usr/bin/env python3
"""Preview or refresh an explicit allowlist of portable live configuration."""
import argparse
from pathlib import Path
import re


def check_secrets(text, path):
    patterns = [r'-----BEGIN (?:OPENSSH |RSA |EC )?PRIVATE KEY-----',
                r'\b(?:ghp_|github_pat_|sk_live_|sk-proj-|rnd_)[A-Za-z0-9_]{12,}',
                r'(?i)Bearer\s+(?!\{env:)[A-Za-z0-9_./+\-=]{12,}',
                r'(?i)["\']?(?:api[_-]?key|client_secret|oauth_token|access_token|password)["\']?\s*[:=]\s*["\'](?!\{env:|\{file:)[^"\']{8,}["\']']
    if any(re.search(pattern, text) for pattern in patterns):
        raise ValueError('Possible credential in ' + str(path) + '; review manually (value not printed)')


def snapshots(home):
    nvim = home / '.config/nvim'
    if nvim.exists():
        for source in sorted(nvim.rglob('*')):
            relative = source.relative_to(nvim)
            if any(part in ('.git', 'node_modules') for part in relative.parts):
                continue
            if not source.is_file() or source.is_symlink():
                continue
            # LazyVim's disabled starter example is not active configuration.
            if relative == Path('lua/plugins/example.lua'):
                continue
            if source.suffix in ('.lua', '.json', '.toml') or source.name == 'LICENSE':
                yield source, Path('config/.config/nvim') / relative
    for relative in ['.config/tmux/tmux.conf', '.config/opencode/opencode.json',
                     '.config/opencode/cli.json']:
        source = home / relative
        if source.is_file():
            yield source, Path('config') / relative
    for folder, extension in [('commands', '*.md'), ('scripts', '*.py')]:
        root = home / '.config/opencode' / folder
        if root.exists():
            for source in sorted(root.glob(extension)):
                yield source, Path('config/.config/opencode') / folder / source.name


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--write', action='store_true', help='Apply snapshots; default only reports drift')
    parser.add_argument('--home', type=Path, default=Path.home())
    parser.add_argument('--repo', type=Path, default=Path(__file__).resolve().parents[1])
    args = parser.parse_args()
    pending = []
    # Validate every file before writing any of them.
    for source, relative in snapshots(args.home):
        text = source.read_text()
        check_secrets(text, relative)
        destination = args.repo / relative
        if destination.exists() and destination.read_text() == text:
            continue
        if destination.exists() and source.resolve() == destination.resolve():
            raise ValueError('Would alter live linked file: ' + str(destination))
        pending.append((destination, text))
    for destination, text in pending:
        print(('WRITE ' if args.write else 'DRIFT ') + str(destination.relative_to(args.repo)))
        if args.write:
            destination.parent.mkdir(parents=True, exist_ok=True)
            destination.write_text(text)
    print(str(len(pending)) + (' snapshots refreshed.' if args.write else ' files differ; use --write to refresh.'))


if __name__ == '__main__':
    main()
