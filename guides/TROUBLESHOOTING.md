# Troubleshooting a first run

Each entry is an error a new user actually hits, copied from a real first run of mngr 0.3.1 on Ubuntu 24.04 (2026-12-01), with the cause and the fix. `first-run-doctor` checks for every one of them before you start.

## `Error: No agent type provided.` and only `command, headless_command` are offered

```
Error: No agent type provided. Set a default with:
    mngr config set commands.create.type <name> --scope user
Available agent types: command, headless_command.
```

**Cause.** `uv tool install imbue-mngr` installs mngr without the Claude agent type plugin, and no default type is set. Following the error and setting `claude` as the default does not help yet, because `claude` is not an installed type.

**Fix.**
```bash
uv tool install --force imbue-mngr --with imbue-mngr-claude
mngr config set commands.create.type claude --scope user
```
The quick-install script does both for you.

## `xxd: command not found` in the agent's terminal

```
.../commands/mngr_log.sh: line 93: xxd: command not found
```

**Cause.** mngr's agent scripts make event IDs with `head -c 16 /dev/urandom | xxd -p` and run in bash strict mode, so the script that hits it stops. mngr installs xxd on remote hosts it sets up, but `mngr dependencies` does not check for it on your own machine. Minimal Linux images and containers often lack it; macOS has it.

**Fix.** Install your distribution's xxd package (`sudo apt-get install -y xxd` on Debian and Ubuntu).

## `Source directory ... is not trusted by Claude Code`

**Cause.** Claude Code asks once per folder whether you trust it. With `--no-connect` there is no terminal to answer in.

**Fix.** Add `--yes` to `mngr create`, or run `mngr create` once without `--no-connect` and accept the prompt.

## `An agent named 'first' already exists on this host`

**Cause.** A `mngr create` that failed partway (for example on the trust check above) can leave a stopped agent behind with that name.

**Fix.** `mngr destroy first --force`, then create again, or reuse it with `mngr create first --reuse`.

## `Failed to send message to agent ...: A dialog (Benign dialog) is open`

**Cause.** Claude Code is showing a startup dialog (trust, login or onboarding) in the agent's terminal, so the first message cannot be typed in.

**Fix.** `mngr connect <name>` and answer it, or make sure `claude` has been run and logged in once on this machine.

## The agent never answers

**Cause.** No Claude credentials. mngr warns `No API credentials detected for Claude Code. The agent may fail to start.`

**Fix.** Run `claude` once and log in, or `export ANTHROPIC_API_KEY=...` and pass it: `mngr create --pass-env ANTHROPIC_API_KEY`.

## `mngr config get commands.create.type` says `Key not found` right after you set it

**Cause.** In mngr 0.3.1 the merged view (`mngr config get` and `mngr config list` without `--scope`) does not show `commands.*` keys, even though `mngr create` uses them.

**Fix.** Nothing is broken. Check with `mngr config get commands.create.type --scope user`.

## Sculptor: no download for my machine

Sculptor ships for Apple Silicon Macs, Linux x64 and Linux ARM64. On an Intel Mac or Windows (use WSL2 there), use mngr instead.
