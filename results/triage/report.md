# Weekly user feedback report, 2026-12-04

Read 36 open issues across imbue-ai/mngr (36 open issues), imbue-ai/sculptor (0 open issues). Model claude-opus-5-5, $0.27 total, 3.4 s per issue on average. Nothing was posted.

## Themes

- performance and reliability: 13
- remote hosts and providers: 7
- feature request: 5
- install and setup: 3
- workspaces, git and merging: 3
- security and permissions: 2
- agent types and harnesses: 2
- other: 1

## Blocking new users in their first hour

- [imbue-ai/mngr#2538](https://github.com/imbue-ai/mngr/issues/2538) On a fresh Imbue Studio install, the device id is read once at startup from a host_id file that only mngr's local provider creates later, so the first session runs with an empty device id: absent-host tombstoning is skipped with a repeated warning, and local records get an empty hosting_device_id.
- [imbue-ai/mngr#2470](https://github.com/imbue-ai/mngr/issues/2470) The landing page backup badge stays on "Checking backups..." for up to six minutes because the backups endpoint waits for a 360s verification exec into the workspace before returning the fast restic snapshot listing.
- [imbue-ai/mngr#2391](https://github.com/imbue-ai/mngr/issues/2391) The install script from main calls 'mngr config wizard', but the mngr 0.2.17 release it installs has no wizard subcommand, so every fresh install ends with a 'No such command' error and a misleading warning.
- [imbue-ai/mngr#2318](https://github.com/imbue-ai/mngr/issues/2318) On tmux 3.0a (Ubuntu 20.04 under WSL2), mngr 0.2.17 fails to start a first-run agent with "unknown command: display-popup" because the onboarding popup hook uses a tmux 3.2+ command without a version check.
- [imbue-ai/mngr#2248](https://github.com/imbue-ai/mngr/issues/2248) On macOS with mngr 0.2.17, running mngr destroy on a local-provider agent crashes with a gevent "child watchers are only available on the default loop" TypeError, so the agent cannot be destroyed, and --force does not avoid it.
- [imbue-ai/mngr#1154](https://github.com/imbue-ai/mngr/issues/1154) mngr create fails with AgentStartError "can't find window: 0" when the user's ~/.tmux.conf sets base-index 1, because mngr targets tmux window :0 directly while sourcing the user's tmux config.
- [imbue-ai/mngr#473](https://github.com/imbue-ai/mngr/issues/473) A first-time user collected a dozen problems from a fresh install at commit 05fed4d4: mngr --version crashes, several README and --help examples fail (bare mngr, --no-connect, --in docker), create with an existing agent name reports success without recreating it, background creation output lands on the prompt, plus requests for clearer docs and a simpler create --help.

## Already answered by the docs (reply with the link)

- none

## Feature requests for product

- [imbue-ai/mngr#2599](https://github.com/imbue-ai/mngr/issues/2599) A CreateOS developer is asking, before writing any code, whether maintainers would accept a third-party CreateOS (Firecracker microVM) provider plugin modeled on mngr_modal, whether the provider interface is stable, and which parts of the host lifecycle contract new providers tend to get wrong.
- [imbue-ai/mngr#2445](https://github.com/imbue-ai/mngr/issues/2445) The remote_service_connector creates separate SuperTokens users when the same email signs up with email/password and with an OAuth provider, which splits user_id-keyed resources like R2 buckets, tunnels, leases, and client session state, so the issue proposes refusing cross-method account creation at the connector.
- [imbue-ai/mngr#2363](https://github.com/imbue-ai/mngr/issues/2363) The user proposes mngr_fragments, a user-owned library of markdown pattern files that attaches read-only to agents at startup, takes agent proposals into a separate directory for the user to review, and includes audit tooling for spotting stale fragments.
- [imbue-ai/mngr#2362](https://github.com/imbue-ai/mngr/issues/2362) The user proposes an opt-in mngr_pulse plugin that reads existing activity-file mtimes and per-agent git commit velocity to show stall signals for RUNNING agents in kanpan and as new mngr observe events.
- [imbue-ai/mngr#2347](https://github.com/imbue-ai/mngr/issues/2347) This is an internal follow-up task. Once the forever-claude-template release that drops the has(labels.workspace) filter is pinned via FALLBACK_BRANCH, remove the transitional --label workspace=<host_name> write from minds' agent_creator._build_mngr_create_command.
- [imbue-ai/mngr#2342](https://github.com/imbue-ai/mngr/issues/2342) A maintainer follow-up proposes queuing workspace renames that fail because the provider's name store is offline or unreachable, so a reconciler can apply them once the host returns.
- [imbue-ai/mngr#2118](https://github.com/imbue-ai/mngr/issues/2118) The reporter suggests lockfile-style drift detection for the repo's .claude/skills directory, pointing to their own tool skil-lock as prior art, so that pull requests which change the shell, network, or file-access surface of skills get flagged.
- [imbue-ai/mngr#1866](https://github.com/imbue-ai/mngr/issues/1866) Release-marked tests outside libs/mngr/imbue/mngr/e2e/ (22 files across providers, apps, and CLI) only run on manual TMR dispatch, because the scheduled TMR run covers just the e2e path and the old release-branch CI jobs never fired.
- [imbue-ai/mngr#1256](https://github.com/imbue-ai/mngr/issues/1256) The SSH transport assumes key-based authentication, so provider plugins for Daytona (token as SSH username) or Proxmox VE (password auth) cannot work without changes to core mngr code.
- [imbue-ai/mngr#1158](https://github.com/imbue-ai/mngr/issues/1158) A contributor is proposing a GitHub Copilot CLI agent type and has opened a PR, modeled on the pi integration, that covers auto-install in sandboxes, Keychain token injection via GITHUB_TOKEN, and --allow-all-tools on by default.
- [imbue-ai/mngr#1108](https://github.com/imbue-ai/mngr/issues/1108) This is an internal design task: mngr needs an error class hierarchy that keeps a single project base while splitting BaseException from Exception without parallel names like HostBaseError and HostError, and the chosen convention needs to be documented.
- [imbue-ai/mngr#1106](https://github.com/imbue-ai/mngr/issues/1106) GC currently runs only when invoked explicitly or after destroy, so orphaned hosts and stale snapshots can pile up, and the proposal is to trigger a locked, interval-gated GC at the end of any mngr command.
- [imbue-ai/mngr#1104](https://github.com/imbue-ai/mngr/issues/1104) Internal design issue: GC does not reliably tell hosts that are still being created apart from hosts whose creation failed, so failed or agentless host records either get cleaned up too early or are left behind as orphans.
- [imbue-ai/mngr#1102](https://github.com/imbue-ai/mngr/issues/1102) Event sources have open-ended, plugin-contributed schemas with no way to discover their fields, which makes CEL filters for mngr events hard to write, so the issue proposes a co-located schema.json convention and a --schema display mode.
- [imbue-ai/mngr#1092](https://github.com/imbue-ai/mngr/issues/1092) When a ConcurrencyGroup thread crashes with an unhandled exception, the program can keep running in a degraded state, so the issue asks for a safety net: hard-exit with the original stack trace if the group is still alive after a configurable timeout.
- [imbue-ai/mngr#1091](https://github.com/imbue-ai/mngr/issues/1091) The issue proposes a sibling events_schema.jsonl file that records code version, git hash, timestamp and writer for each events.jsonl writer, plus style guide rules for backwards-compatible event schema changes.

Drafts ready for a person to review: 34. Guardrail holds: 2.
