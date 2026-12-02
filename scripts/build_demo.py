"""Build docs/index.html from the replay and triage results.

    python scripts/build_demo.py [--results results] [--out docs/index.html]

Reads results/replay/replay_as_documented.json, results/replay/replay_with_fixes.json and
results/triage/report.json, injects them into docs/template.html, then adds the house chrome.
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

FINDINGS = [
    {
        "title": "No Claude agent type after the documented install",
        "body": "uv tool install imbue-mngr installs mngr without the Claude plugin, so the first mngr create stops "
        'with "No agent type provided" and offers only command and headless_command.',
        "fix": "uv tool install imbue-mngr --with imbue-mngr-claude\nmngr config set commands.create.type claude --scope user",
    },
    {
        "title": "A fresh folder is not trusted by Claude Code",
        "body": "mngr create --no-connect in a new repo fails because Claude Code has not been told to trust the folder.",
        "fix": 'mngr create first --yes --no-connect --message "..."',
    },
    {
        "title": "A failed create blocks the retry",
        "body": "The failed attempt leaves a stopped agent with the same name, so running the command again fails "
        'with "already exists".',
        "fix": "mngr destroy first --force   # or add --reuse to create",
    },
    {
        "title": "Agent helper scripts need xxd, which the setup check does not look for",
        "body": "mngr_log.sh makes event IDs with xxd under set -euo pipefail, so scripts that source it stop at their "
        "first log line on machines without xxd. mngr dependencies checks git, tmux, and jq only.",
        "fix": "sudo apt-get install -y xxd   # macOS: brew install vim",
    },
]

DOCTOR = [
    ["Operating system", "Sculptor ships for Apple Silicon Macs and Linux; mngr runs on both.", "Sculptor, mngr"],
    ["git, tmux, jq", "mngr's core dependencies.", "mngr"],
    ["xxd", "mngr's local agent scripts make event IDs with it, and mngr dependencies does not check it.", "mngr"],
    ["uv and Python 3.12+", "uv installs mngr and can bring its own Python.", "mngr"],
    [
        "Claude Code CLI and login",
        "An agent cannot start without the CLI and an API key or Claude login.",
        "Sculptor, mngr",
    ],
    ["mngr installed", "The CLI is on PATH and reports a version.", "mngr"],
    ["Claude plugin", "Without imbue-mngr-claude there is no claude agent type.", "mngr"],
    ["Default agent type", "Without it, a bare mngr create stops and asks for a type.", "mngr"],
    ["ssh, rsync (optional)", "Only needed for remote agents and file sync.", "mngr"],
    ["Inside a git repo", "Each agent works in its own worktree of the current repo.", "mngr"],
]


def why(rep: dict) -> str:
    ff = rep.get("first_failure")
    if ff:
        step = next(s for s in rep["steps"] if s["id"] == ff)
        return f"A new user following the docs stops at {ff} ({step['title'].lower()})."
    return "With the kit's three fixes, the documented first example starts an agent and it answers."


def load(results: Path) -> dict:
    replay = {}
    for mode in ("as_documented", "with_fixes"):
        replay[mode] = json.loads((results / "replay" / f"replay_{mode}.json").read_text())
    tri = json.loads((results / "triage" / "report.json").read_text())
    open_repos = [f"{v} on {k.split('/')[1]}" for k, v in tri["repos"].items() if v]
    none_open = [k.split("/")[1] for k, v in tri["repos"].items() if not v]
    repos = " and ".join(open_repos) + (f" ({', '.join(none_open)} had none open)" if none_open else "")
    keep = ("repo", "number", "title", "url", "summary", "draft_reply", "doc_link")
    slim = lambda rows: [{k: r[k] for k in keep} for r in rows]
    return {
        "replay": replay,
        "why": {m: why(r) for m, r in replay.items()},
        "findings": FINDINGS,
        "triage": {
            "lead": f"Week of {tri['run_date']}. Read every open issue, {repos}, sorted each by theme and owner, "
            f"and drafted {tri['drafts_ready']} replies for a person to edit. Nothing was posted.",
            "issues": tri["issues"],
            "first_run": slim(tri["first_run"]),
            "docs_answer": slim(tri["docs_answer"]),
            "by_theme": tri["by_theme"],
            "cost_usd": tri["cost_usd"],
            "mean_seconds": tri["mean_seconds"],
        },
        "doctor": DOCTOR,
        "datanote": f"Replay run {replay['as_documented']['date']} in a fresh {replay['as_documented']['image']} "
        f"container by GitHub Actions. Triage run {tri['run_date']} with {tri['model']} on the open issues that day. "
        "Both rerun every Monday; the raw JSON is in results/ in the repo.",
    }


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--results", type=Path, default=ROOT / "results")
    ap.add_argument("--out", type=Path, default=ROOT / "docs" / "index.html")
    args = ap.parse_args(argv)
    data = json.dumps(load(args.results), ensure_ascii=False).replace("</", "<\\/")
    # House style has no en or em dashes, even inside quoted issue titles.
    data = data.replace(" \u2014 ", ", ").replace(" \u2013 ", ", ").replace("\u2014", ", ").replace("\u2013", "-")
    page = (ROOT / "docs" / "template.html").read_text()
    if "/*DATA*/null" not in page:
        sys.exit("template has no /*DATA*/null placeholder")
    args.out.write_text(page.replace("/*DATA*/null", data))
    subprocess.run(
        [
            sys.executable,
            str(ROOT / "scripts" / "demo_chrome.py"),
            str(args.out),
            "--repo",
            "parallel-agents-first-run",
        ],
        check=True,
    )
    print(f"wrote {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
