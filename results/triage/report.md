# Weekly user feedback report, 2026-12-08

Read 36 open issues across imbue-ai/mngr (36 open issues), imbue-ai/sculptor (0 open issues). Model claude-opus-5-5, $0.28 total, 1.7 s per issue on average. Nothing was posted.

## Themes

- performance and reliability: 12
- feature request: 7
- remote hosts and providers: 6
- install and setup: 3
- security and permissions: 2
- workspaces, git and merging: 2
- other: 2
- agent types and harnesses: 2

## Blocking new users in their first hour

- [imbue-ai/mngr#2538](https://github.com/imbue-ai/mngr/issues/2538) On a fresh Imbue Studio install the device id is read once at startup from a host_id file that only mngr's local provider creates later, so the first session has an empty device id, logs a repeated warning, skips absent-host tombstoning, and stamps local records with an empty hosting_device_id.
- [imbue-ai/mngr#2470](https://github.com/imbue-ai/mngr/issues/2470) The landing page backup badge waits for both the fast restic snapshot listing and a slow in-container verification exec (up to 360s) before responding, so it can show "Checking backups..." and hide the download link for minutes.
- [imbue-ai/mngr#2391](https://github.com/imbue-ai/mngr/issues/2391) A fresh install with install.sh from main ends with "No such command 'wizard'" and a warning, because the script calls 'mngr config wizard' but the installed mngr 0.2.17 does not have that subcommand.
- [imbue-ai/mngr#2318](https://github.com/imbue-ai/mngr/issues/2318) On tmux 3.0a (Ubuntu 20.04 under WSL2), first-run agent creation fails with "unknown command: display-popup" because the onboarding popup hook uses a command that only exists in tmux 3.2 and later.
- [imbue-ai/mngr#2248](https://github.com/imbue-ai/mngr/issues/2248) On mngr 0.2.17 on macOS with the local provider, mngr destroy crashes with a gevent TypeError about child watchers when the work runs on a worker thread, so local agents cannot be destroyed even with --force.
- [imbue-ai/mngr#1154](https://github.com/imbue-ai/mngr/issues/1154) mngr create fails with AgentStartError "can't find window: 0" when the user's ~/.tmux.conf sets base-index 1, because mngr targets tmux window :0 directly after sourcing the user's config.
- [imbue-ai/mngr#473](https://github.com/imbue-ai/mngr/issues/473) A first-time user filed a 12-item megathread against commit 05fed4d4: mngr --version crashes after a fresh install, several README and create --help examples fail (bare mngr, --no-connect, --in docker), re-running create with an existing agent name reports success but reuses the old agent, background output lands on the prompt, and the create options are hard to navigate.

## Already answered by the docs (reply with the link)

- none

## Feature requests for product

- [imbue-ai/mngr#2445](https://github.com/imbue-ai/mngr/issues/2445) The connector's SuperTokens setup creates separate user_ids when the same email signs up with email/password and with an OAuth provider, which splits buckets, tunnels, leases and client state, so the issue proposes refusing cross-method account creation at remote_service_connector.
- [imbue-ai/mngr#2363](https://github.com/imbue-ai/mngr/issues/2363) The user proposes a new mngr_fragments primitive: user-owned markdown libraries of proven patterns that attach read-only to agents or fleets at startup, with agents writing proposals to a separate directory and audit commands that flag stale fragments.
- [imbue-ai/mngr#2362](https://github.com/imbue-ai/mngr/issues/2362) The user proposes an opt-in mngr_pulse plugin that reads existing activity file mtimes and per-branch git activity to compute a stall score, surface it in kanpan, and emit stall events through mngr observe while agents are RUNNING.
- [imbue-ai/mngr#2347](https://github.com/imbue-ai/mngr/issues/2347) This is an internal follow-up task. Once the forever-claude-template release that drops the has(labels.workspace) filter has shipped and FALLBACK_BRANCH has advanced to it, the transitional --label workspace=<host_name> write should be removed from minds' agent_creator.
- [imbue-ai/mngr#2342](https://github.com/imbue-ai/mngr/issues/2342) Internal follow-up proposing a minds-side pending-rename record and reconciler so that workspace renames attempted while a provider's name store is unreachable are applied automatically when the host comes back online, instead of being rejected.
- [imbue-ai/mngr#2118](https://github.com/imbue-ai/mngr/issues/2118) The reporter suggests skil-lock, a lockfile-style tool that flags changes in what .claude/skills can do (shell commands, URLs, file paths), as prior art for this repo's CI or for agents mngr provisions.
- [imbue-ai/mngr#1866](https://github.com/imbue-ai/mngr/issues/1866) The daily scheduled TMR run only covers the 16 release-marked tests under libs/mngr/imbue/mngr/e2e/, so 22 other release-marked test files (docker provider, other providers, apps, some CLI tests) never run automatically.
- [imbue-ai/mngr#1256](https://github.com/imbue-ai/mngr/issues/1256) The SSH transport assumes key-based authentication everywhere, so provider plugins like Daytona (token as SSH username) or Proxmox VE (password auth) cannot connect without changes to mngr core.
- [imbue-ai/mngr#1158](https://github.com/imbue-ai/mngr/issues/1158) A contributor proposes adding a GitHub Copilot CLI agent type and has opened a demonstration PR. The PR covers sandbox auto-install, macOS Keychain token injection via GITHUB_TOKEN, and --allow-all-tools on by default.
- [imbue-ai/mngr#1108](https://github.com/imbue-ai/mngr/issues/1108) An internal design task to settle how mngr's error classes should be structured when most errors inherit from Exception but some need BaseException, and then document the chosen hierarchy and naming conventions.
- [imbue-ai/mngr#1106](https://github.com/imbue-ai/mngr/issues/1106) Orphaned hosts, stale snapshots and other remote resources can pile up because GC only runs on an explicit `mngr gc` or after `mngr destroy`, so the issue proposes running GC automatically at the end of any command once a configurable interval has passed.
- [imbue-ai/mngr#1104](https://github.com/imbue-ai/mngr/issues/1104) Internal design issue: mngr gc does not reliably clean up hosts left behind by failed or partial creation, or stale host records with no sandbox and no agents, because it cannot tell "still being created" apart from "failed".
- [imbue-ai/mngr#1102](https://github.com/imbue-ai/mngr/issues/1102) Event sources each have their own undocumented schema, so users can't tell which fields they can use in CEL filters for mngr events, and the issue proposes a schema.json convention plus a --schema display mode.
- [imbue-ai/mngr#1092](https://github.com/imbue-ai/mngr/issues/1092) A thread in a ConcurrencyGroup can crash with an unhandled exception while the rest of the program keeps running, so the error gets buried; the request is a safety net that hard-exits after a configurable timeout and prints the original stack trace.
- [imbue-ai/mngr#1091](https://github.com/imbue-ai/mngr/issues/1091) The issue proposes that every events.jsonl writer also append a version and git-hash record to a sibling events_schema.jsonl file, plus style guide rules for backwards-compatible event schema changes.

Drafts ready for a person to review: 34. Guardrail holds: 2.
