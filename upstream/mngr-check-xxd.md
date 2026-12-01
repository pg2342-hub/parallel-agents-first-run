# Draft upstream fix for imbue-ai/mngr: check for xxd in `mngr dependencies`

Status: draft, not opened. Patch: `mngr-check-xxd.patch` (branch `fix/deps-check-xxd`).

**Title:** Check for xxd in mngr dependencies

**Body:**

On a fresh Ubuntu 24.04 machine without `xxd`, a local Claude agent's terminal shows:

```
.../commands/mngr_log.sh: line 93: xxd: command not found
```

`mngr_log.sh` builds event IDs with `head -c 16 /dev/urandom | xxd -p` under `set -euo pipefail`, so scripts that source it (activity watcher, transcript streamer, background tasks) stop at their first log line. Remote hosts already get `xxd` from `REQUIRED_HOST_PACKAGES` in `ssh_host_setup.py`, but `mngr dependencies` does not check it locally, so the installer and `mngr dependencies --scope core` both pass.

This adds `xxd` to `CORE_DEPS` (apt `xxd`, brew `vim`; macOS ships it already), and updates the help text, the conftest docstring and both READMEs that list core deps. Changelog entry in `libs/mngr/changelog/fix-deps-check-xxd.md`.

Repro: `docker run --rm -it ubuntu:24.04`, install git/tmux/jq/curl, `uv tool install imbue-mngr --with imbue-mngr-claude`, `mngr create --yes`, then `mngr capture <agent>`.

Tests: `pytest libs/mngr/imbue/mngr/utils/deps_test.py libs/mngr/imbue/mngr/cli/check_deps_test.py` (49 passed).
