# Your first 30 minutes running agents in parallel

This guide takes a new user from nothing installed to one merged change made by an agent, with either Sculptor (desktop app) or mngr (command line). It was written by installing mngr 0.3.1 on a clean Linux machine and following the Sculptor docs. Every snag below happened on that run.

Run the doctor first. It checks everything on this page in about a second and prints the one command that fixes each gap.

```bash
uvx --from git+https://github.com/pg2342-hub/parallel-agents-first-run first-run-doctor
```

## Before either tool: Claude Code, logged in

Both tools drive Claude Code (Sculptor also supports the Pi harness). Install it and log in once, in a normal terminal:

```bash
curl -fsSL https://claude.ai/install.sh | bash
claude          # finish the login, then exit
```

Agents started before this step start fine and then never answer, which looks like a hang.

## Path A: Sculptor (desktop app)

1. Download for Apple Silicon Mac, Linux, or Linux ARM64 from the [Sculptor README](https://github.com/imbue-ai/sculptor#download). There is no Intel Mac or Windows build.
2. The first-launch wizard asks for your name and email, checks for the Claude CLI and git, and asks for your first repository.
3. Click **+** at the top to create a workspace. A workspace is a git worktree on its own branch, so your current branch and uncommitted work are never touched.
4. Prompt the agent with something small and checkable, like "add a test for the date parser".
5. Open the **Changes** tab, read the diff, and click **Commit**. Then merge or open a pull request from the top bar.
6. Want a second agent? Click **+** on the agent tab bar. Agents in one workspace share files, so give them different parts of the code.

## Path B: mngr (command line)

The quick-install script handles everything below for you, so use it if you can:

```bash
curl -fsSL https://raw.githubusercontent.com/imbue-ai/mngr/main/scripts/install.sh | bash
```

If you install by hand, there are three steps the README's manual section does not spell out yet:

```bash
# 1. system tools: the README lists git, tmux and jq; mngr's agent scripts also call xxd
sudo apt-get install -y git tmux jq xxd        # macOS: brew install tmux jq (xxd ships with macOS)

# 2. mngr plus the Claude agent type (plain `uv tool install imbue-mngr` has no claude type)
uv tool install imbue-mngr --with imbue-mngr-claude

# 3. a default agent type, so a bare `mngr create` works
mngr config set commands.create.type claude --scope user
```

Then, from inside a git repo that has at least one commit:

```bash
mngr create first --yes --no-connect --message "Add a test for the date parser"
mngr list                    # WAITING or RUNNING
mngr transcript first        # what the agent said
mngr connect first           # jump into its terminal
mngr git pull first          # bring its commits back
mngr destroy first           # clean up
```

`--yes` lets mngr accept Claude Code's "do you trust this folder?" prompt for you. Without it, `--no-connect` stops with "not trusted by Claude Code".

## Where to go next

- Run several agents: `mngr create a; mngr create b` or more tabs in Sculptor.
- Remote and sandboxed agents: `mngr create @.modal` (Modal), `--with imbue-mngr-docker` for Docker.
- Stuck? See [TROUBLESHOOTING.md](TROUBLESHOOTING.md), or ask mngr itself: `mngr ask "how do I ..."`.
