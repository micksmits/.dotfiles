# Dotfiles

Personal Mac setup, refreshed from the live machine on **2026-10-18**.
The local installation is the baseline—not the old Brewfile. Nothing in the
restore process uninstalls software, deletes histories, or wipes `.z*` files.

## What's here

- `Brewfile`: directly requested Brew tools, GUI casks, App Store apps, global npm
  packages, and the uv-managed `browser-harness` tool. Brew resolves dependencies.
- `git/`, `zsh/`, `config/`: home-relative config files, linked one file at a time.
  Config includes GitHub CLI preferences, Git ignores, Zed, Neovim, tmux, and
  OpenCode settings/custom commands/scripts.
- Neovim uses stock LazyVim with Gruvbox defaults; there is no system-theme polling.
- `templates/codex/config.toml`: portable Codex preferences to merge manually.
- [`docs/software-inventory.json`](docs/software-inventory.json): dated installed
  versions, dependencies, all taps, applications, Rust toolchains, and skill sources.
- [`docs/manual-setup.md`](docs/manual-setup.md): credentials, non-Brew apps, and
  app/system setup that package installation does not reproduce.
- `docs/archive/ghostty.config`: old terminal preferences retained for reference;
  Ghostty is no longer installed and this file is not linked or reinstalled.

## Restore or rerun safely

On a new Mac, install Apple's Command Line Tools and wait for the dialog to finish.
Then clone the public repository and run the installer:

```sh
xcode-select --install
# Wait for installation to finish before continuing.
git clone https://github.com/micksmits/.dotfiles.git ~/.dotfiles
cd ~/.dotfiles
./install
```

There are no installer options. Every run bootstraps Homebrew if missing, installs
Stow, backs up and links configs, initializes Zim, and installs/updates the full
Brewfile (including global npm, uv, and App Store entries). It never grants
whole-tap trust; the Brewfile trusts only its named third-party formulae.
App Store entries require an Apple account and may require prior acquisition.
Passwords, app sign-ins and macOS permission prompts still need human approval.

GNU Stow manages links for `git`, `zsh`, and `config`, using
`--no-folding --restow`. `scripts/stow-configs.py` only handles backup/preflight
and invokes Stow; it does not create symlinks:

- Stow handles existing links, restowing, and stale-link cleanup.
- Conflicting files/directories are moved into
  `~/.local/state/dotfiles/backups/<timestamp>/`, with a private backup root.
- Unrelated files—including histories, Zim modules, credentials and caches—stay put.
- Symlinked parent directories that need changes stop the run for manual review.
- Stow's explicit ignore rules in `config/.stow-local-ignore` exclude credentials
  and generated files. The wrapper shares those rules across all three packages;
  Git's ignore rules are separate. New package files need not be committed first.
- Stow simulates its plan before applying it. A dry run with conflicts reports
  the proposed backups; the real run moves those conflicts aside before Stow runs.
- Backups remain available if Stow fails; this is not an atomic installer and
  does not automatically roll back every operation.
- Zim downloads only when absent, then installs missing modules. Existing modules
  are not wiped. `zimfw` is a shell function, so `which zimfw` is not an install check.

The temporary Render MCP configuration and its inline API key were removed from
both the live OpenCode config and the repo snapshot. Other authentication remains
local and must be set up again on a new Mac; credentials are not copied into Git.

Backups are not automatically pruned. To undo a link, remove that particular
symlink and move its original file back from the printed backup directory.
Review carefully: backups can contain private configuration and credentials.

## Keep it current

```sh
# Inspect first; the snapshot command prints filenames, not private values.
python3 scripts/snapshot-configs.py
python3 scripts/snapshot-configs.py --write
python3 scripts/software-inventory.py --write
git diff
git status --short
```

The snapshot script has an explicit config allowlist and rejects likely credentials.
Its secret checks are a guardrail, not a comprehensive secret scanner. Review
every new file before committing. It leaves live source files untouched and skips
Neovim's disabled starter `example.lua`. Most other files contain exact live settings.
It does not automatically delete old repo files if the live source disappears.

`brew bundle dump --file=-` is useful for reviewing changes, but don't overwrite
the Brewfile blindly: it currently omits installed untrusted-tap formulae and can
add unused historical taps. The receipt-aware JSON inventory catches those tools.
The inventory records versions; the Brewfile intentionally restores current releases.

Node 26 is active after the Portless migration. Node 20/24 remain installed but
unlinked; they are not silently removed. Node supplies npm/npx, so there is no
separate `npm` entry. Portless is a Brew formula, not a global npm package.
The obsolete NVM loader was removed because `~/.nvm` is absent on the source Mac.

## Validation

```sh
for file in install zsh/.z*; do zsh -n "$file" || exit; done
python3 -m unittest discover -s tests
python3 -B scripts/stow-configs.py --dry-run
brew bundle check --no-upgrade
git diff --check
```

No automatic commits, pushes, blanket `brew cleanup`, or `brew bundle cleanup`.
