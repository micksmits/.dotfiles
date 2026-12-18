#!/usr/bin/env python3
"""Generate a credential-free software inventory; never installs or removes tools."""
import argparse
import datetime
import json
import os
from pathlib import Path
import plistlib
import subprocess


def command(*args):
    return subprocess.check_output(args, text=True, env=dict(os.environ, HOMEBREW_NO_AUTO_UPDATE='1'))


def inventory():
    prefix = Path(command('brew', '--prefix').strip())
    data = json.loads(command('brew', 'info', '--json=v2', '--installed'))
    formulae = {}
    # Read receipts too: brew info/bundle currently omit untrusted tap formulae.
    for receipt in sorted((prefix / 'Cellar').glob('*/*/INSTALL_RECEIPT.json')):
        item = json.loads(receipt.read_text())
        name = receipt.parents[1].name
        record = formulae.setdefault(name, {'versions': [], 'installed_on_request': False})
        record['versions'].append(receipt.parent.name)
        record['installed_on_request'] |= bool(item.get('installed_on_request'))
        record['tap'] = item.get('source', {}).get('tap')
    casks = [{'name': c['token'], 'installed': c['installed']} for c in data['casks']]
    managed_apps = {a['target'] for c in data['casks'] for a in c['artifacts']
                    if 'app' in a and 'target' in a}
    applications = []
    for root in [Path('/Applications'), Path.home() / 'Applications']:
        if not root.exists():
            continue
        for base, dirs, _ in os.walk(root):
            for name in list(dirs):
                if not name.endswith('.app'):
                    continue
                dirs.remove(name)
                path = Path(base) / name
                info = path / 'Contents/Info.plist'
                try:
                    details = plistlib.loads(info.read_bytes())
                except (OSError, plistlib.InvalidFileException):
                    details = {}
                applications.append({
                    'name': name, 'version': details.get('CFBundleShortVersionString'),
                    'bundle_id': details.get('CFBundleIdentifier'),
                    'brew_managed': str(path) in managed_apps or name == 'Tailscale.app',
                })
    npm = json.loads(command('npm', 'list', '--global', '--depth=0', '--json'))
    skills = Path.home() / '.agents/.skill-lock.json'
    sources = {}
    if skills.exists():
        for name, item in json.loads(skills.read_text()).get('skills', {}).items():
            sources[name] = {k: item[k] for k in ('source', 'sourceType', 'skillPath') if k in item}
    return {
        'captured': datetime.date.today().isoformat(),
        'formulae': dict(sorted(formulae.items())),
        'casks': casks,
        'taps': command('brew', 'tap').splitlines(),
        'global_npm': {k: v['version'] for k, v in sorted(npm.get('dependencies', {}).items())},
        'uv_tools': command('uv', 'tool', 'list').splitlines(),
        'rust_toolchains': command(str(Path.home() / '.cargo/bin/rustup'), 'toolchain', 'list').splitlines(),
        'applications': sorted(applications, key=lambda a: a['name'].lower()),
        'agent_skill_sources': sources,
        'unregistered_local_skills': sorted(p.name for p in (Path.home() / '.agents/skills').iterdir()
                                            if p.is_dir() and p.name not in sources),
    }


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--write', action='store_true')
    args = parser.parse_args()
    text = json.dumps(inventory(), indent=2) + '\n'
    if args.write:
        target = Path(__file__).resolve().parents[1] / 'docs/software-inventory.json'
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(text)
        print('Updated ' + str(target))
    else:
        print(text, end='')
