# Manual setup and private state

## Apps outside Brew

The audit found **Agent23 Dev**, **Earlybird**, **Static**, and **Screen Charm**
installed manually, without matching official casks. Restore Agent23/Earlybird
from their project/build workflow; obtain Static/Screen Charm from their vendors.
Safari is supplied by macOS. GarageBand/Xcode are represented by App Store entries.
Tailscale's GUI **is** Brew-managed via its installer receipt, even though casks
installed with a `.pkg` do not list an ordinary app artifact.

App installation does not restore documents, Obsidian vaults, Spotify downloads,
licenses, browser profiles/extensions, keychains, app sign-ins, or privacy grants.
Restore those through a secure backup/account sync, not through Git.
OpenCode/Claude/ChatGPT/Codex and desktop automation may need fresh Accessibility,
Screen Recording, Automation, microphone, and notification permissions.

## Credentials

- `gh auth login` on the new machine. `gh/hosts.yml` is intentionally ignored and
  never installed by Stow, even if it currently contains only account metadata.
- Set up SSH keys separately; inspect/recreate `~/.ssh/config`. Do not copy private
  keys or `known_hosts` into this repository.
- Sign into Claude Code, Codex, OpenCode providers/MCP integrations, Render,
  Supabase, Docker registries, Expo and other services as needed.
- The temporary Render MCP entry and its inline API key have been removed locally
  and from the repo snapshot. No Render MCP credential is needed to restore it.
- Ignore `.env*`, service secrets, auth stores, browser data and account databases.
  Global `.claude.json`, `.codex/auth.json`, `.docker/config.json`, browser-harness
  workspace `.env`, and workspace-mcp OAuth/client-secret files are **not** backups.

## OpenCode and agent tools

The repo preserves live `opencode.json`, `cli.json`, and custom `commands/` and
`scripts/`, without changing config syntax, model selection, or permission policy.
Some live OpenCode config uses legacy-compatible fields; this is a snapshot, not
a configuration migration. Legacy `tui.json`, generated package files, local
service configuration, migration backups, caches, sessions and auth are excluded.
See <https://opencode.ai/v2/docs/config> and
<https://opencode.ai/v2/docs/cli/config> for the current config locations.

- Configure provider and remote MCP authentication again on a new Mac.
- The configured Google Workspace MCP points to `localhost:8000`; it needs a
  separately restored service. `~/.config/workspace-mcp` is an application checkout
  with secrets and OAuth state, **not** a portable dotfile folder. Restore its
  source/dependencies and private credentials separately; this repo doesn't start it.
- The desktop automation MCP invokes `/opt/homebrew/bin/open-computer-use`.
  This is the current Apple Silicon location; adjust it on Intel Macs.
- Install/enable Browser Control's browser extension and review its permissions.
- `mac-mini`/the custom Mac mini command assumes Tailscale access to `dev@mac-mini`.
  Restore SSH/VNC access and authorization separately.
- The inventory lists installed skill sources from `~/.agents/.skill-lock.json`.
  Reinstall upstream skills from those sources; inspect local modifications before
  overwriting them. Skills without registry entries are listed separately and need
  a secure manual backup, especially the custom `mac-mini-hosting` skill. Custom
  skill content and global `~/AGENTS.md` are not yet managed by this repo.

## Codex

Merge `templates/codex/config.toml` into the fresh app-generated config. It captures
portable model/UI preferences only. Sign in and enable the desired integrations in
the app. Project trust lists, accumulated shell approval rules, connector approvals,
plugin/runtime cache paths, app-generated computer-use paths and local browser trust
hashes are machine state and deliberately not imported. The live config was not edited.

## Other developer tooling

- **Rust:** installed through `rustup` in `~/.cargo/bin`, not Brew. Reinstall from
  <https://rustup.rs> and use the toolchains recorded in the inventory. The guarded
  Cargo environment loader is retained in `.zshenv`.
- **Android SDK:** the shell retains `~/Library/Android/sdk` configuration. Install
  required SDKs/emulators separately if needed; Android Studio itself is not present
  and is no longer in the Brewfile. Existing AVD/device data is not in Git.
- **Containers:** Colima is currently a Brew service. Bundle preserves its service
  request. Container images, volumes and Docker credentials are not dotfiles.
  Docker CLI/Compose/Buildx are formulae; Docker Desktop is not currently installed.
- **Node:** four global npm tools are represented in the Brewfile; their audited
  versions live in the inventory. The tools may need browser extensions or macOS
  permissions beyond npm installation. npm/npx come from Brew's Node.
- **Python tools:** `browser-harness` is managed by uv and represented in the
  Brewfile. Runtime sockets, recordings, agent workspaces and OAuth data stay local.

## Removed software and leftovers

The old Brewfile's removed tools/apps are intentionally not reintroduced. This
includes aria2, cbonsai, flyctl, herdr, htop, yarn, pnpm, deno, wimlib, poppler, qpdf,
AeroSpace, Arc, balenaEtcher, Codex desktop, Steam and nPerf, plus older absent apps
such as Ghostty, Notion, Pitch, Android Studio and Discord. ClawHub/clawdhub and the
removed global Node tools are also absent from the manifest.

gogcli remains installed from `openclaw/tap`; it is a separate retained tool, not
evidence that the removed ClawHub package should be restored. Historical taps are
recorded in the inventory but not automatically untapped or all re-added on restore.

Audio plugin removal is **incomplete** pending administrator permission. The
remaining protected Emissary/NadIR plugins, Pulse 2 AAX plugin, AmpBender folder and
installer receipts are not desired software to reinstall. `~/remove-audio-plugins.py`
is the pending cleanup script from this session. It was not run with elevation.
Unrelated project files/installers were left alone. The Steam Caskroom backup at
`~/brew-audit-backup-2026-10-18/steam` is also not part of the restore manifest.
