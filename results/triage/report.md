# Weekly user feedback report, 2026-12-02

Read 36 open issues across imbue-ai/mngr (36 open issues), imbue-ai/sculptor (0 open issues). Model claude-opus-5-5, $1.39 total, 4.0 s per issue on average. Nothing was posted.

## Themes

- performance and reliability: 14
- remote hosts and providers: 7
- feature request: 5
- install and setup: 3
- security and permissions: 2
- other: 2
- agent types and harnesses: 2
- workspaces, git and merging: 1

## Blocking new users in their first hour

- [imbue-ai/mngr#2538](https://github.com/imbue-ai/mngr/issues/2538) On a fresh minds install the device id is read once at startup from a host_id file that only mngr's local provider creates later. As a result absent-host tombstoning is skipped all session with a repeated warning, and locally-hosted records created in that session get an empty hosting_device_id.
- [imbue-ai/mngr#2470](https://github.com/imbue-ai/mngr/issues/2470) The landing page backup badge waits on both the fast restic snapshot listing and a slow in-container verification exec with a 360s timeout, so it shows "Checking backups..." and hides the download link for up to six minutes per workspace.
- [imbue-ai/mngr#2391](https://github.com/imbue-ai/mngr/issues/2391) On a fresh macOS install, install.sh from main calls 'mngr config wizard', but the mngr 0.2.17 it installs has no such subcommand, so every install ends with an error and a warning even though setup succeeded.
- [imbue-ai/mngr#2318](https://github.com/imbue-ai/mngr/issues/2318) On tmux older than 3.2 (3.0a on Ubuntu 20.04 under WSL2), agent creation on the first-run path fails with "unknown command: display-popup" because the onboarding popup hook has no tmux version guard.
- [imbue-ai/mngr#2248](https://github.com/imbue-ai/mngr/issues/2248) On macOS with mngr 0.2.17, `mngr destroy` on a local-provider agent crashes with a gevent "child watchers are only available on the default loop" TypeError, apparently because the local subprocess call runs from a worker thread, and `--force` does not avoid it.
- [imbue-ai/mngr#1154](https://github.com/imbue-ai/mngr/issues/1154) mngr create fails with AgentStartError "can't find window: 0" because mngr hardcodes tmux window index 0 while sourcing the user's ~/.tmux.conf, which sets base-index 1.
- [imbue-ai/mngr#473](https://github.com/imbue-ai/mngr/issues/473) On a fresh install at commit 05fed4d4, the user hit a broken mngr --version, README and create --help examples that don't match the CLI (bare mngr, --no-connect, --in docker), a create --in-place that reported success against an existing tmux session, background output landing on the prompt, and an unclear way to start an agent with an initial message.

## Already answered by the docs (reply with the link)

- none

## Feature requests for product

- [imbue-ai/mngr#2445](https://github.com/imbue-ai/mngr/issues/2445) Signing up with email/password and then signing in with Google/GitHub using the same email creates two separate SuperTokens user_ids, which splits buckets, tunnels, r2_keys, leases and client-side account state; the proposal is to enforce one auth method per email in remote_service_connector.
- [imbue-ai/mngr#2363](https://github.com/imbue-ai/mngr/issues/2363) The user proposes a new mngr primitive, portable user-owned markdown fragment libraries with attach/detach, proposals, and staleness auditing, so agents can reuse proven patterns across runs.
- [imbue-ai/mngr#2362](https://github.com/imbue-ai/mngr/issues/2362) The author proposes an opt-in mngr_pulse plugin that reads existing activity file mtimes and per-agent git activity to show heartbeat, output velocity and a stall score in kanpan, and to emit stall events through mngr observe while agents are RUNNING.
- [imbue-ai/mngr#2347](https://github.com/imbue-ai/mngr/issues/2347) Internal follow-up from PR #2343: once the forever-claude-template release without the has(labels.workspace) list filter ships and FALLBACK_BRANCH advances, minds should stop writing the transitional --label workspace=<host_name> on the primary system-services agent.
- [imbue-ai/mngr#2342](https://github.com/imbue-ai/mngr/issues/2342) Workspace renames are currently rejected when the provider's name store (e.g. docker/lima daemon) is unreachable, and the issue proposes a minds-side pending-rename record with an idempotent reconciler to apply them once the host is back online.
- [imbue-ai/mngr#2118](https://github.com/imbue-ai/mngr/issues/2118) An outside contributor is pointing to skil-lock, a lockfile-style tool that detects drift in what the shell commands, URLs and file paths in .claude/skills files can do, as possible prior art for mngr's own CI or for the agents it provisions.
- [imbue-ai/mngr#1866](https://github.com/imbue-ai/mngr/issues/1866) The daily scheduled TMR run only covers release-marked tests under libs/mngr/imbue/mngr/e2e/, so 22 other release-marked test files never run automatically, and a decision is needed on how to close that CI coverage gap.
- [imbue-ai/mngr#1256](https://github.com/imbue-ai/mngr/issues/1256) The SSH transport assumes key-based authentication, so provider plugins for Daytona (token as username) or Proxmox VE (password) can't connect without changes to core code.
- [imbue-ai/mngr#1158](https://github.com/imbue-ai/mngr/issues/1158) The user is requesting a GitHub Copilot CLI agent type and has opened a demonstration PR covering sandbox auto-install, credential injection from the macOS Keychain, and a default --allow-all-tools flag.
- [imbue-ai/mngr#1108](https://github.com/imbue-ai/mngr/issues/1108) An internal design task: the project needs an error class hierarchy that keeps a single common base while handling the split between BaseException and Exception subclasses, plus documentation of the conventions.
- [imbue-ai/mngr#1106](https://github.com/imbue-ai/mngr/issues/1106) GC only runs when the user invokes `mngr gc` or after `mngr destroy`, so orphaned hosts and stale snapshots can pile up; the request is for any command to trigger GC automatically once a configurable interval has passed.
- [imbue-ai/mngr#1104](https://github.com/imbue-ai/mngr/issues/1104) GC needs a design for handling failed or partial host creation and stale host records with no sandbox or agents, including a FAILED state, timeouts, and cleanup behavior.
- [imbue-ai/mngr#1102](https://github.com/imbue-ai/mngr/issues/1102) Users can't find out which fields each event source exposes, so writing CEL filters for mngr events means guessing from raw JSONL. The proposal is a schema.json convention per event source plus a --schema mode in mngr events.
- [imbue-ai/mngr#1092](https://github.com/imbue-ai/mngr/issues/1092) When a thread in a ConcurrencyGroup dies from an unhandled exception, the error can get lost and the program keeps running in a degraded state, so the request is for a timed hard exit that prints the original stack trace.
- [imbue-ai/mngr#1091](https://github.com/imbue-ai/mngr/issues/1091) The issue proposes having every events.jsonl writer also append a version, git hash, timestamp and source record to a sibling events_schema.jsonl file. It also proposes style guide rules for keeping event schema changes backwards-compatible.

Drafts ready for a person to review: 34. Guardrail holds: 2.
