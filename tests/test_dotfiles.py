import importlib.util
import os
from pathlib import Path
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]


def load(name, filename):
    spec = importlib.util.spec_from_file_location(name, ROOT / 'scripts' / filename)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


linker = load('stow_configs', 'stow-configs.py')
snapshot = load('snapshot', 'snapshot-configs.py')


class LinkTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        root = Path(self.temp.name).resolve()
        self.repo = root / 'repo with spaces'
        self.home = root / 'home with spaces'
        self.repo.mkdir()
        self.home.mkdir()
        (self.repo / 'config').mkdir()
        (self.repo / 'config/.stow-local-ignore').write_text(
            (ROOT / 'config/.stow-local-ignore').read_text())

    def source(self, name='zsh/.zshrc', content='repo config'):
        path = self.repo / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content)
        return path

    def test_new_home_and_idempotent_rerun(self):
        source = self.source()
        self.assertIsNone(linker.install(self.repo, self.home))
        self.assertEqual((self.home / '.zshrc').resolve(), source)
        self.assertFalse(Path(os.readlink(self.home / '.zshrc')).is_absolute())
        self.assertIsNone(linker.install(self.repo, self.home))
        self.assertFalse((self.home / '.local').exists())

    def test_conflict_backed_up_and_history_preserved(self):
        source = self.source()
        (self.home / '.zshrc').write_text('original private config')
        (self.home / '.zsh_history').write_text('keep me')
        backup = linker.install(self.repo, self.home)
        self.assertEqual((backup / '.zshrc').read_text(), 'original private config')
        self.assertEqual(backup.stat().st_mode & 0o777, 0o700)
        self.assertEqual((self.home / '.zshrc').resolve(), source)
        self.assertEqual((self.home / '.zsh_history').read_text(), 'keep me')

    def test_dry_run_does_not_create_or_move_files(self):
        self.source()
        (self.home / '.zshrc').write_text('original')
        linker.install(self.repo, self.home, dry_run=True)
        self.assertFalse((self.home / '.zshrc').is_symlink())
        self.assertEqual((self.home / '.zshrc').read_text(), 'original')
        self.assertFalse((self.home / '.local').exists())

    def test_ignored_credentials_not_linked(self):
        self.source('config/.config/gh/hosts.yml', 'private')
        self.source('config/.config/opencode/service.json', 'private')
        self.source('config/.config/opencode/node_modules/private.js', 'private')
        self.source('config/.config/opencode/secrets/key', 'private')
        self.source('config/.config/zed/prompts/private', 'private')
        self.source('config/.config/gh/config.yml', 'preferences')
        linker.install(self.repo, self.home)
        self.assertFalse((self.home / '.config/gh/hosts.yml').exists())
        self.assertFalse((self.home / '.config/opencode/service.json').exists())
        self.assertFalse((self.home / '.config/opencode/node_modules').exists())
        self.assertFalse((self.home / '.config/opencode/secrets').exists())
        self.assertFalse((self.home / '.config/zed/prompts').exists())
        self.assertTrue((self.home / '.config/gh/config.yml').is_symlink())

    def test_restow_removes_stale_link_after_source_rename(self):
        source = self.source()
        linker.install(self.repo, self.home)
        source.rename(source.with_name('.zshrc-renamed'))
        linker.install(self.repo, self.home)
        self.assertFalse(os.path.lexists(self.home / '.zshrc'))
        self.assertTrue((self.home / '.zshrc-renamed').is_symlink())

    def test_broken_conflicting_symlink_is_backed_up(self):
        self.source()
        target = self.home / '.zshrc'
        target.symlink_to('old-missing-file')
        backup = linker.install(self.repo, self.home)
        self.assertEqual(os.readlink(backup / '.zshrc'), 'old-missing-file')
        self.assertTrue(target.exists())

    def test_parent_symlink_rejected_before_any_changes(self):
        self.source()
        self.source('config/.config/tmux/tmux.conf')
        external = self.home.parent / 'external config'
        external.mkdir()
        (self.home / '.config').symlink_to(external)
        with self.assertRaises(RuntimeError):
            linker.install(self.repo, self.home)
        self.assertFalse((self.home / '.zshrc').exists())
        self.assertEqual(list(external.iterdir()), [])

    def test_conflicting_directory_preserved(self):
        self.source()
        (self.home / '.zshrc').mkdir()
        (self.home / '.zshrc/private').write_text('keep')
        backup = linker.install(self.repo, self.home)
        self.assertEqual((backup / '.zshrc/private').read_text(), 'keep')


class SnapshotTests(unittest.TestCase):
    def test_private_credential_references_allowed(self):
        snapshot.check_secrets('{"apiKey":"{env:EXAMPLE_API_KEY}"}', Path('example.json'))
        snapshot.check_secrets('{"apiKey":"{file:~/.secrets/key}"}', Path('example.json'))

    def test_other_credentials_fail_closed(self):
        for text in ['{"apiKey":"private-example-token"}',
                     '{"Authorization":"Bearer private-example-token"}',
                     '-----BEGIN OPENSSH PRIVATE KEY-----']:
            with self.assertRaises(ValueError):
                snapshot.check_secrets(text, Path('example'))


class ShellTests(unittest.TestCase):
    def test_shell_files_parse(self):
        for path in [ROOT / 'install', *sorted((ROOT / 'zsh').glob('.z*'))]:
            with self.subTest(path=path.name):
                subprocess.run(['zsh', '-n', str(path)], check=True, capture_output=True)

    def run_installer(self, home, arguments=()):
        tools = home / 'mock-bin'
        tools.mkdir()
        log = home / 'calls'
        scripts = {
            'brew': 'echo "brew $*" >> "$CALL_LOG"\n',
            'python3': 'echo "python3 $*" >> "$CALL_LOG"\n',
            'zsh': 'echo "zsh $*" >> "$CALL_LOG"\n',
            'curl': '''echo "curl $*" >> "$CALL_LOG"
while [ "$#" -gt 0 ]; do
  if [ "$1" = "-o" ]; then
    shift
    echo 'mock zim framework' > "$1"
  fi
  shift
done
''',
        }
        for name, body in scripts.items():
            path = tools / name
            path.write_text('#!/bin/sh\n' + body)
            path.chmod(0o755)
        result = subprocess.run(['/bin/zsh', str(ROOT / 'install'), *arguments],
                                env=dict(os.environ, HOME=str(home),
                                         ZIM_HOME=str(home / '.zim'), CALL_LOG=str(log),
                                         PATH=str(tools) + ':/usr/bin:/bin:/usr/sbin:/sbin'),
                                capture_output=True, text=True)
        return result, log.read_text().splitlines() if log.exists() else []

    def test_installer_does_full_setup_without_options(self):
        with tempfile.TemporaryDirectory() as directory:
            home = Path(directory)
            result, calls = self.run_installer(home)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(calls[0], 'brew shellenv')
            self.assertEqual(calls[1], 'brew install stow')
            self.assertIn('scripts/stow-configs.py --repo', calls[2])
            self.assertTrue(any(line.startswith('curl ') for line in calls))
            self.assertTrue(any(line.startswith('zsh ') and line.endswith('zimfw.zsh install') for line in calls))
            self.assertEqual(calls[-1], 'brew bundle --file=' + str(ROOT / 'Brewfile'))
            self.assertTrue((home / '.zim/zimfw.zsh').is_file())

    def test_installer_reuses_existing_zim_but_still_runs_bundle(self):
        with tempfile.TemporaryDirectory() as directory:
            home = Path(directory)
            (home / '.zim').mkdir()
            (home / '.zim/zimfw.zsh').write_text('existing framework')
            result, calls = self.run_installer(home)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertFalse(any(line.startswith('curl ') for line in calls))
            self.assertEqual((home / '.zim/zimfw.zsh').read_text(), 'existing framework')
            self.assertEqual(calls[-1], 'brew bundle --file=' + str(ROOT / 'Brewfile'))

    def test_old_options_rejected_before_doing_anything(self):
        with tempfile.TemporaryDirectory() as directory:
            home = Path(directory)
            result, calls = self.run_installer(home, ['--dry-run'])
            self.assertNotEqual(result.returncode, 0)
            self.assertIn('no arguments', result.stderr)
            self.assertEqual(calls, [])


if __name__ == '__main__':
    unittest.main()
