# Weekly user feedback report, 2026-12-02

Read 36 open issues across imbue-ai/mngr (36 open issues), imbue-ai/sculptor (0 open issues). Model claude-opus-5-5, $1.38 total, 3.9 s per issue on average. Nothing was posted.

## Themes

- performance and reliability: 16
- remote hosts and providers: 6
- feature request: 5
- install and setup: 4
- security and permissions: 2
- workspaces, git and merging: 1
- agent types and harnesses: 1
- other: 1

## Blocking new users in their first hour

- [imbue-ai/mngr#2538](https://github.com/imbue-ai/mngr/issues/2538) On a fresh minds install the device id file does not exist yet when the backend starts, so absent-host tombstoning is skipped and locally-hosted records get an empty hosting_device_id for the whole first session.
- [imbue-ai/mngr#2470](https://github.com/imbue-ai/mngr/issues/2470) The landing page backup badge waits on both the fast restic snapshot listing and a slow in-workspace verification exec (up to 360s), so it can show "Checking backups..." and keep the download link hidden for minutes.
- [imbue-ai/mngr#2391](https://github.com/imbue-ai/mngr/issues/2391) The install script from main calls 'mngr config wizard', but the released mngr 0.2.17 it installs has no such subcommand, so every fresh install ends with an error and a warning even though setup succeeded.
- [imbue-ai/mngr#2318](https://github.com/imbue-ai/mngr/issues/2318) On tmux 3.0a (Ubuntu 20.04 under WSL2), starting a new agent fails with "unknown command: display-popup" because the onboarding popup hook uses a tmux 3.2+ command and nothing checks the tmux version first.
- [imbue-ai/mngr#2248](https://github.com/imbue-ai/mngr/issues/2248) On macOS with mngr 0.2.17, `mngr destroy` on a local-provider agent crashes with a gevent 'child watchers are only available on the default loop' TypeError, apparently because the destroy work runs on a worker thread, and `--force` does not avoid it.
- [imbue-ai/mngr#1154](https://github.com/imbue-ai/mngr/issues/1154) mngr create fails with "can't find window: 0" when the user's ~/.tmux.conf sets base-index 1, because mngr sources that config and then targets window :0 directly.
- [imbue-ai/mngr#473](https://github.com/imbue-ai/mngr/issues/473) On a fresh install at commit 05fed4d4, the user lists twelve first-hour problems: mngr --version crashes, the README and create --help examples are wrong (bare mngr, --no-connect, --in docker), and create --in-place with an existing agent name reports success but reuses the old agent, along with several UX and docs complaints.

## Already answered by the docs (reply with the link)

- none

## Feature requests for product

- [imbue-ai/mngr#2445](https://github.com/imbue-ai/mngr/issues/2445) Signing up with email/password and then signing in through Google or GitHub with the same email creates two separate SuperTokens users with different user_ids, which splits buckets, tunnels, r2_keys, leases and client account state, so the author proposes enforcing one auth method per email in remote_service_connector.
- [imbue-ai/mngr#2363](https://github.com/imbue-ai/mngr/issues/2363) The user proposes mngr_fragments, a user-owned library of markdown knowledge files that attaches to agents or fleets at startup. Agents would write proposals that the user reviews, and audit/verify commands would flag stale entries.
- [imbue-ai/mngr#2362](https://github.com/imbue-ai/mngr/issues/2362) The user proposes an opt-in mngr_pulse plugin that reads existing activity-file mtimes and per-agent git activity to show heartbeat, output velocity and a stall score in kanpan, and to emit stall events through mngr observe while agents are RUNNING.
- [imbue-ai/mngr#2347](https://github.com/imbue-ai/mngr/issues/2347) A maintainer-filed follow-up to remove the transitional `--label workspace=<host_name>` write in minds' agent_creator once the forever-claude-template change dropping the `has(labels.workspace)` filter ships and FALLBACK_BRANCH advances past it.
- [imbue-ai/mngr#2342](https://github.com/imbue-ai/mngr/issues/2342) Workspace renames are rejected when the provider's name store is unreachable, and the issue proposes a minds-side pending-rename record that a reconciler replays when the host comes back online.
- [imbue-ai/mngr#2118](https://github.com/imbue-ai/mngr/issues/2118) An external author suggests their skil-lock tool, which flags capability changes in the repo's .claude/skills directory (new shell commands, URLs, file paths) and blocks PRs that drift from an approved baseline, as prior art for mngr's CI or the agents it provisions.
- [imbue-ai/mngr#1866](https://github.com/imbue-ai/mngr/issues/1866) The daily scheduled TMR run only covers the 16 release-marked test files under libs/mngr/imbue/mngr/e2e/, so the other 22 release-marked files (docker provider, other providers, apps, and some CLI tests) only run on a manual dispatch.
- [imbue-ai/mngr#1256](https://github.com/imbue-ai/mngr/issues/1256) The SSH transport assumes key-based authentication everywhere, so provider plugins that use token-as-username (Daytona) or password auth (Proxmox VE) cannot work without changes to core code.
- [imbue-ai/mngr#1158](https://github.com/imbue-ai/mngr/issues/1158) The user proposes adding a GitHub Copilot CLI agent type and has opened a demo PR with sandbox auto-install, Keychain token injection via GITHUB_TOKEN, and --allow-all-tools on by default.
- [imbue-ai/mngr#1108](https://github.com/imbue-ai/mngr/issues/1108) An internal design task asks for a cleaner project error hierarchy that resolves the BaseException versus Exception split without parallel names like HostBaseError and HostError, and for documentation of the result.
- [imbue-ai/mngr#1106](https://github.com/imbue-ai/mngr/issues/1106) GC only runs on explicit `mngr gc` or after `mngr destroy`, so orphaned hosts and stale snapshots can pile up; the request is to auto-run GC at the end of any command once a configurable interval (default one week) has passed, tracked with a timestamp file and guarded by a lock.
- [imbue-ai/mngr#1104](https://github.com/imbue-ai/mngr/issues/1104) Internal design task: mngr gc mishandles hosts with no agents, failed or partial host creation, and stale host records without a sandbox. It needs defined FAILED states, timeouts and cleanup rules.
- [imbue-ai/mngr#1102](https://github.com/imbue-ai/mngr/issues/1102) Users can't see which fields each event source exposes, so writing CEL filters for mngr events means reading raw JSONL and guessing; the proposal is a schema.json convention per event source plus a --schema mode on mngr events.
- [imbue-ai/mngr#1092](https://github.com/imbue-ai/mngr/issues/1092) The reporter proposes that ConcurrencyGroup hard-exit the process with the original stack trace if a managed thread crashes with an unhandled exception and the group is still alive after a configurable timeout, so crashes are never silently buried.
- [imbue-ai/mngr#1091](https://github.com/imbue-ai/mngr/issues/1091) Event JSONL files don't record which code version or git hash wrote them, so later schema changes could leave old data unreadable and hard to migrate. The proposal is a sibling events_schema.jsonl convention plus matching style guide rules.

Drafts ready for a person to review: 34. Guardrail holds: 2.
