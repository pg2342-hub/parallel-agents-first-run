# parallel-agents-first-run

Demo page: https://pranavgudise.dev/parallel-agents-first-run/

A user success kit for open-source tools that run coding agents in parallel, built around [mngr](https://github.com/imbue-ai/mngr) (command line) and [Sculptor](https://github.com/imbue-ai/sculptor) (desktop app). It answers two questions a user success team asks every week. Where do new users get stuck in their first hour? What are users telling us in GitHub issues?

[![ci](https://github.com/pg2342-hub/parallel-agents-first-run/actions/workflows/ci.yml/badge.svg)](https://github.com/pg2342-hub/parallel-agents-first-run/actions/workflows/ci.yml)
[![first-run replay](https://github.com/pg2342-hub/parallel-agents-first-run/actions/workflows/replay.yml/badge.svg)](https://github.com/pg2342-hub/parallel-agents-first-run/actions/workflows/replay.yml)

## What is in it

| Piece | What it does |
|---|---|
| `first-run-doctor` | Checks a machine in a few seconds (OS, git, tmux, jq, xxd, uv, Claude Code and its login, mngr, its Claude agent plugin, a default agent type, the current repo) and prints one fix command per gap. Changes nothing. |
| `replay/` | Replays a new user's first mngr run in a clean Ubuntu 24.04 container, twice: following the README's manual install and first example (with an agent name and --yes so it runs unattended), and with the kit's three fixes. Every step is logged with its output. Runs weekly in CI, so a release or docs change that breaks the first run shows up within a week. |
| `first-run-triage` | Reads the open GitHub issues of both repos, has Claude sort each one by theme, check whether the docs already answer it, and draft a reply. Rules run after the model: links must come from the real docs, drafts that promise a fix or claim a repro are held, security issues go to engineering with no draft. Writes a weekly feedback report. **Never posts anything.** |
| `guides/` | [QUICKSTART.md](guides/QUICKSTART.md) (first 30 minutes on either tool) and [TROUBLESHOOTING.md](guides/TROUBLESHOOTING.md) (every error from the real first run, verbatim, with cause and fix). |

## What the first run found (mngr 0.3.1, 2026-12-01)

1. **No Claude agent type after a manual install.** `uv tool install imbue-mngr` gives only `command` and `headless_command`; the README's first example, a bare `mngr create`, stops with `No agent type provided`. Fix: `--with imbue-mngr-claude` and a default type. The quick-install script already does this.
2. **`xxd` is used but not checked.** Agent scripts call `xxd` under bash strict mode, so on a machine without it the agent's helper scripts stop at their first log line. Remote hosts get it installed; `mngr dependencies` does not check it locally. A small upstream fix is drafted in [`upstream/`](upstream/).
3. **Trust prompt with `--no-connect`.** The README example needs `--yes` on a fresh folder, and a failed create leaves a stopped agent behind under that name.

## Latest weekly run (2026-12-02)

- **Replay:** 6 of 11 steps pass as documented (it stops at the first `mngr create`, and following the error's advice gives `Unknown agent type 'claude'`). With the kit's three fixes, 13 of 13 pass and the agent answers.
- **Triage:** all 36 open mngr issues read (Sculptor had none open) with `claude-opus-5-5` for about 27 cents (batched), 34 replies drafted, 7 flagged as first-hour blockers for a person to confirm. Nothing posted.
- Raw results are in [`results/`](results/); both workflows commit them and rebuild the demo page after each run.

## Run it yourself

```bash
uvx --from git+https://github.com/pg2342-hub/parallel-agents-first-run first-run-doctor

# first-run replay (needs Docker); add ANTHROPIC_API_KEY to let the agent really answer
./replay/run.sh

# weekly triage (needs ANTHROPIC_API_KEY)
pip install ".[triage]"
first-run-triage --repo imbue-ai/mngr --docs ../mngr --repo imbue-ai/sculptor --docs ../sculptor
```

## Notes

- Sculptor is a desktop app, so the replay covers mngr; the Sculptor parts of the guides come from its docs and the doctor checks its platform and Claude prerequisites.
- Triage uses `claude-opus-5-5` at low effort through the Message Batches API (half price), with the instructions and docs list cached across issues; `--no-batch` answers one run immediately with server-side fallbacks. The report shows the cost.
- Not affiliated with Imbue. MIT licensed.
