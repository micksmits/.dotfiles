# Current Mac, audited 2026-10-18. Runtime dependencies are resolved by Brew.
# Only taps that supply an installed package belong in this restore manifest.
tap "anomalyco/tap"
tap "axiomhq/tap"
tap "openclaw/tap"
tap "oven-sh/bun"
tap "steipete/tap"
tap "stripe/stripe-cli"

# Development and command-line tools.
brew "apify-cli"
brew "cloudflared"
brew "cocoapods"
brew "colima", restart_service: :changed
brew "docker"
brew "docker-buildx"
brew "docker-compose"
brew "docker-credential-helper"
brew "ffmpeg"
brew "gh"
brew "go"
brew "libpq", link: true
brew "mas"
brew "mole"
brew "neovim"
# Node 26 is currently active (installed by Portless); keep older runtimes unlinked.
brew "node"
brew "node@20", link: false
brew "node@24", link: false
brew "opencode"
brew "portless"
brew "render"
brew "stow"
brew "supabase"
brew "tailscale"
brew "tmux"
brew "uv"
brew "wrangler"
brew "zsh-completions"
# Trust only these named third-party formulae, not their entire taps.
brew "openclaw/tap/gogcli", trusted: true
brew "oven-sh/bun/bun", trusted: true
brew "steipete/tap/peekaboo", trusted: true
brew "stripe/stripe-cli/stripe", trusted: true

# Desktop apps and cask-distributed command-line tools.
cask "anomalyco/tap/hex", trusted: true
cask "axiomhq/tap/axiom", trusted: true
cask "chatgpt"
cask "claude"
cask "claude-code"
cask "coderabbit"
cask "codex"
cask "codexbar"
cask "expo-orbit"
cask "figma"
cask "gcloud-cli"
cask "helium-browser"
cask "httpie-desktop"
cask "linear"
cask "ngrok"
cask "obsidian"
cask "opencode-desktop"
cask "raycast"
cask "spotify"
cask "superwhisper"
cask "t3-code@nightly"
cask "tailscale-app"
cask "vercel"
cask "whatsapp"
cask "zed"

mas "GarageBand", id: 682658836
mas "Xcode", id: 497799835

# Brew Bundle supports npm and uv entries. npm itself comes with Node.
npm "@opencode-ai/browser-control"
npm "@posthog/cli"
npm "@schpet/linear-cli"
npm "open-computer-use"
npm "react-devtools"
npm "resend-cli"
npm "turbo"
uv "browser-harness"
