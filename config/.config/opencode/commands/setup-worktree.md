---
description: Copy local env files, install dependencies, and discover worktree browser URLs
---

After the environment-file setup below succeeds, install dependencies from the
repository root using the Node version required by package.json. Run `npm ci` when
package-lock.json exists, or `npm install` otherwise. Do this on every setup run,
even when node_modules already exists, so dependencies match the checkout. If
installation fails, report the failure and stop before URL discovery or app startup.

Report the environment-file and dependency-installation results briefly, including
any missing files or failures.

For Earlybird (the workspace containing apps/web, apps/api, and apps/pulse-engine),
verify Portless integration before declaring setup complete. A missing `dev:urls`
script or fixed HTTP ports means this checkout still needs integration, not that
URL setup is optional. Inspect local changes first. Prefer bringing in an existing
committed Portless integration when it can be applied without overwriting work;
otherwise configure this checkout using the installed Portless documentation:

- Install Portless as a pinned npm dev dependency using its required Node version.
- Wrap web, API, Pulse Engine, and email-preview dev scripts with Portless. Pass its
  assigned PORT to servers that require an explicit port, including uvicorn.
- Resolve cross-service URLs with `portless get`, including web-to-API,
  worker-to-API, API-to-Pulse, desktop-to-web/API, and application callbacks.
- Preserve Portless settings through Turbo, allow the web's Portless hostname for
  Next.js dev resources, and configure local auth redirect URLs.
- Add `dev:urls` to print the exact service URLs using Portless's own resolution.
  Verify startup and routing without stopping another checkout's services. Report
  any blocked integration or auth configuration instead of claiming readiness.

For repositories with `dev:urls`, check `git branch --show-current` before resolving
URLs or starting services. Portless does not add a prefix on detached HEAD. In a detached
linked worktree, create a new branch with `git switch -c`, using the task's Linear
issue ID when available or `worktree/<directory-name>` otherwise. If that name
already exists, choose a new unique name; preserve existing branches.

Then run `npm run dev:urls`. Include the exact Web / browser URL in
your report and use it for browser-control or the built-in browser in this session.
Re-run `dev:urls` after changing branches or Portless proxy settings; derive URLs
with Portless rather than guessing a worktree prefix or using localhost:3000.

URL discovery does not start the apps. When browser work is requested, start the
required dev services and verify the printed URL responds before opening it. If
Portless needs interactive certificate trust or sudo setup, report the requested
terminal command to the user. Preserve other worktrees' running services and routes.
Portless separates HTTP ports, not shared databases or job queues; check those
connections before starting additional workers. For local Supabase login, use the
Mailpit flow in the user's AGENTS.md; hosted auth needs the printed callback URL
allowed in that project's redirect settings.

!`python3 "$HOME/.config/opencode/scripts/setup-worktree.py"`
