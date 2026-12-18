---
description: Review local changes, clean up completed worktrees, and synchronize the main checkout with origin/main
subagent: false
---

Clean up the current Git repository's worktrees and synchronize its main checkout
with origin/main. Execute this workflow; keep the plan and results in the conversation.

## 1. Inventory and recoverability

- Discover the repository and its worktrees with `git worktree list --porcelain -z`.
  Parse NUL-delimited records, preserving paths with spaces. The main checkout is
  the primary non-bare worktree, not necessarily the directory of this session.
  If there is no primary non-bare checkout, ask which worktree to synchronize.
- Read the applicable AGENTS.md instructions before modifying each checkout.
- In every worktree, inspect staged changes, unstaged changes, untracked files,
  submodule changes, branch/HEAD, locks, and any merge/rebase/cherry-pick in progress.
  Inspect the actual diffs and untracked source files, not only their filenames.
  Summarize intended behavior per worktree without printing credentials or env contents.
- Fetch origin and verify origin/main exists. If fetching fails, report the error
  and inventory; stop before removing worktrees or integrating stale remote refs.
- Record each worktree's HEAD and inspect commits absent from origin/main. A clean
  working tree can still contain unfinished, unpushed, or unmerged commits.
- Report an inventory table: path, branch/detached HEAD, local changes, commits
  absent from origin/main, and proposed remove/keep decision. Include the main
  checkout's staged, unstaged, and untracked changes explicitly.

Completion: every registered worktree is accounted for, and the freshly fetched
origin/main commit is identified.

## 2. Remove completed worktrees

A removal candidate must be a linked worktree with all of these properties:

- It is neither the main checkout nor the worktree containing this session.
- It has no staged, unstaged, untracked, or submodule changes and no Git operation
  in progress. It is unlocked and accessible.
- `git merge-base --is-ancestor <its-HEAD> origin/main` succeeds. Keep and report
  non-ancestor worktrees, including squash-merged branches, rather than guessing
  that their work is disposable.
- No running service, terminal, or active agent session is using it. Inspect
  process working directories and service routes; when usage cannot be established,
  keep it and report that uncertainty. Preserve other worktrees' processes/routes.

Before removing a candidate, inventory its ignored files. Preserve non-reproducible
files such as local credentials, databases, and user-created artifacts in a private
backup outside the worktree (directory mode 0700, files mode 0600); verify the copy.
Rebuildable dependencies, build outputs, and caches need no backup. Keep the worktree
if these files cannot be classified or backed up reliably. Report backup paths,
never secret contents.

Immediately recheck status, HEAD, and usage before each `git worktree remove <path>`.
Use normal removal; a refusal means keep and report it. Never force removal, delete
branches, reset work, run git clean, or prune inaccessible registrations as a shortcut.
Invocation authorizes removal of eligible worktrees; extra destructive cleanup needs
the user's direction.

Completion: report each removed worktree and each retained worktree's reason.

## 3. Synchronize the main checkout

Operate with an explicit working directory in the main checkout. Leave changes in
other retained worktrees untouched. Recheck its status after cleanup. If another
process changes its files during this workflow, pause and reconcile the new work.
An existing merge/rebase/cherry-pick is a blocker: report it rather than aborting it.

### Main checkout has no local changes

- Switch to local main, or create main tracking origin/main if it does not exist.
  Preserve the previous branch and its commits. If main is checked out in another
  retained worktree, report that blocker instead of displacing that worktree.
- Fast-forward main to the fetched origin/main with `git merge --ff-only origin/main`.
  If main has diverged, preserve its commits and use a normal merge, applying the
  conflict policy below. If main is ahead, retain its local commits and report them.

### Main checkout has staged, unstaged, or untracked changes

- Keep its current branch. On detached HEAD, first create a unique named recovery
  branch at that commit and report the name.
- Establish a recovery point before merging: record branch, HEAD, status, staged and
  unstaged diffs, and untracked paths in a private location outside the checkout.
  Protect the original HEAD with a uniquely named `refs/cleanup/<run-id>/head` ref.
  Preserve ignored local configuration in place; handle any incoming path collision
  by backing up the affected file before proceeding.
- Save staged, unstaged, and untracked work with `git stash push --include-untracked`
  using a unique run label. Record its exact object ID, protect it with a matching
  `refs/cleanup/<run-id>/stash` ref, and verify the saved contents and clean status.
  Dirty submodule work needs its own verified recovery point; pause if it cannot
  be preserved. Never assume an old stash@{0} belongs to this run.
- Merge the fetched origin/main into the current branch with `git merge --no-edit
  origin/main`. This is a merge of main into the feature branch, not a branch switch
  or a rebase. Preserve all existing commits.
- Restore this run's exact stash with `git stash apply --index <object-id>`. Use
  apply rather than pop so the backup survives conflicts. Preserve the user's
  staged/unstaged distinction and untracked files where possible; report any
  necessary staging changes. Keep user edits uncommitted.
- Apply the same conflict policy to both the branch merge and stash restoration.
  Keep recovery refs and the stash until restoration and verification succeed.
  Remove only this run's stash and recovery refs after verifying no user work was
  lost; otherwise retain them and report exact recovery identifiers.

## Conflict policy

Load the resolving-merge-conflicts skill when conflicts occur, if available. The
following user-confirmation rule takes precedence over any automatic resolution.

Resolve automatically only when both intents are clear and preserved: independent
additions, formatting/import ordering, or deterministic generated-file regeneration
after agreeing source inputs. Review both sides and the merge base. Never choose
an entire ours/theirs version merely to make Git accept the merge.

Before resolving a conflict that could alter functionality of the user's open work,
ask for confirmation. Examples include changed APIs or schemas, competing business
logic, authentication/permissions, dependency-version choices, delete-versus-modify,
or an unclear intended outcome. The threshold is semantic impact, not line count.
Show affected files, each side's intent, the proposed behavior and tradeoff, and the
recommended resolution. Wait for the answer before applying that resolution.

When pausing, identify whether the conflict is in the main merge or stash restoration,
report recovery refs/stash and whether the user's edits are currently stashed, and
leave everything recoverable. After approval, complete the merge commit when needed,
then restore and verify the user's uncommitted work. A stash-apply conflict is not
itself a merge to commit; keep restored user edits uncommitted.

## 4. Verify and report

- Inspect final status/diffs and check for unresolved conflicts. Compare restored
  edits and untracked files against the recovery point, accounting for intentional
  approved resolutions. Run relevant checks required by the repository; report
  failures without folding unrelated fixes into cleanup.
- Verify fetched origin/main is an ancestor of the synchronized checkout's HEAD.
- If package manifests or lockfiles changed, follow the repo's dependency-install
  instructions before checks. If dev:urls exists and the synchronized checkout's
  branch changed, re-run it and report the new URLs. URL discovery does not start apps.
- Finish with: removed/retained worktrees and reasons; branch and fetched commit used
  for synchronization; remaining local diffs grouped by intent; preserved commits;
  conflicts resolved or awaiting approval; checks and blockers; retained backup paths.
  Claim completion only when integration and restoration are both verified.
