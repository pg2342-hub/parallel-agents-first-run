"""first-run-doctor: check a machine before a new user's first parallel-agent session.

Covers the two open-source tools this kit is about:
  * mngr, the CLI that runs coding agents in parallel (local, Docker, Modal, remote hosts)
  * Sculptor, the desktop app for running coding agents in parallel

Every check prints what it found and, when something is off, the one command that fixes it.
Nothing is installed or changed. Exit code: 0 all clear, 1 at least one blocker, 2 warnings only.
"""

from __future__ import annotations

import argparse
import glob
import json
import os
import platform
import shutil
import subprocess
import sys
from dataclasses import asdict, dataclass, field
from pathlib import Path

OK, WARN, FAIL, SKIP = "ok", "warn", "fail", "skip"

MNGR_DOCS = "https://github.com/imbue-ai/mngr"
SCULPTOR_DOCS = "https://github.com/imbue-ai/sculptor/blob/main/docs/help/getting_started.md"


@dataclass
class Check:
    id: str
    label: str
    status: str
    found: str
    fix: str = ""
    tools: list[str] = field(default_factory=list)


def _run(cmd: list[str], timeout: int = 20) -> tuple[int, str]:
    try:
        p = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout, check=False)
        return p.returncode, (p.stdout + p.stderr).strip()
    except (OSError, subprocess.TimeoutExpired) as e:  # missing binary or hang
        return 127, str(e)


def _apt_or_brew(pkg_apt: str, pkg_brew: str) -> str:
    return f"brew install {pkg_brew}" if sys.platform == "darwin" else f"sudo apt-get install -y {pkg_apt}"


def check_platform(system: str | None = None, machine: str | None = None) -> Check:
    system = system or platform.system()
    machine = (machine or platform.machine()).lower()
    found = f"{system} {machine}"
    if system == "Darwin" and machine in ("arm64", "aarch64"):
        return Check(
            "platform",
            "Operating system",
            OK,
            found + " (Sculptor and mngr both supported)",
            tools=["sculptor", "mngr"],
        )
    if system == "Darwin":
        return Check(
            "platform",
            "Operating system",
            WARN,
            found + " (Intel Mac)",
            "Sculptor ships for Apple Silicon Macs and Linux only; use mngr on this machine, or Sculptor on Linux.",
            ["sculptor"],
        )
    if system == "Linux" and machine in ("x86_64", "amd64", "aarch64", "arm64"):
        return Check(
            "platform",
            "Operating system",
            OK,
            found + " (Sculptor and mngr both supported)",
            tools=["sculptor", "mngr"],
        )
    return Check(
        "platform",
        "Operating system",
        FAIL,
        found,
        "Sculptor and mngr support macOS and Linux only. On Windows, run them inside WSL2 (Linux).",
        ["sculptor", "mngr"],
    )


def check_binary(binary: str, label: str, tools: list[str], fix: str, required: bool = True, why: str = "") -> Check:
    path = shutil.which(binary)
    if path:
        return Check(binary, label, OK, f"{path}", tools=tools)
    status = FAIL if required else WARN
    return Check(binary, label, status, "not found" + (f" ({why})" if why else ""), fix, tools)


def check_python() -> Check:
    # mngr needs Python 3.12+, but uv installs its own Python, so only warn.
    v = sys.version_info
    found = f"{v.major}.{v.minor}.{v.micro}"
    if (v.major, v.minor) >= (3, 12):
        return Check("python", "Python for mngr", OK, found, tools=["mngr"])
    return Check(
        "python",
        "Python for mngr",
        OK if shutil.which("uv") else WARN,
        found + " (mngr needs 3.12+; uv fetches its own Python, so this only matters without uv)",
        "" if shutil.which("uv") else "Install uv: curl -LsSf https://astral.sh/uv/install.sh | sh",
        ["mngr"],
    )


def check_claude_login(env: dict[str, str] | None = None, home: Path | None = None, system: str | None = None) -> Check:
    env = os.environ if env is None else env
    home = home or Path.home()
    system = system or platform.system()
    if env.get("ANTHROPIC_API_KEY"):
        return Check(
            "claude-login",
            "Claude credentials",
            OK,
            "ANTHROPIC_API_KEY is set (for mngr agents, pass it through: mngr create --pass-env ANTHROPIC_API_KEY)",
            tools=["mngr", "sculptor"],
        )
    cfg = Path(env.get("CLAUDE_CONFIG_DIR", home / ".claude"))
    if (cfg / ".credentials.json").exists():
        return Check(
            "claude-login", "Claude credentials", OK, f"{cfg / '.credentials.json'}", tools=["mngr", "sculptor"]
        )
    if system == "Darwin":
        return Check(
            "claude-login",
            "Claude credentials",
            WARN,
            "macOS keeps the Claude login in Keychain, so the doctor cannot see it",
            "If unsure, run `claude` once in a terminal and finish the login before starting Sculptor or mngr.",
            ["mngr", "sculptor"],
        )
    return Check(
        "claude-login",
        "Claude credentials",
        FAIL,
        "no ANTHROPIC_API_KEY and no ~/.claude/.credentials.json",
        "Run `claude` once and log in (or export ANTHROPIC_API_KEY). Agents start but never answer without it.",
        ["mngr", "sculptor"],
    )


def _mngr_tool_site_packages() -> list[Path]:
    rc, out = _run(["uv", "tool", "dir"]) if shutil.which("uv") else (1, "")
    roots = [Path(out.splitlines()[-1])] if rc == 0 and out else []
    roots.append(Path.home() / ".local/share/uv/tools")
    hits: list[Path] = []
    for root in roots:
        hits += [Path(p) for p in glob.glob(str(root / "imbue-mngr/lib/python3*/site-packages"))]
    return hits


def check_mngr_installed() -> Check:
    if not shutil.which("mngr"):
        return Check(
            "mngr",
            "mngr CLI",
            FAIL,
            "not on PATH",
            "uv tool install imbue-mngr --with imbue-mngr-claude   (then open a new shell if `mngr` is still not found)",
            ["mngr"],
        )
    rc, out = _run(["mngr", "--version"])
    return Check(
        "mngr", "mngr CLI", OK if rc == 0 else WARN, out.splitlines()[-1] if out else "installed", tools=["mngr"]
    )


def check_mngr_claude_plugin(site_packages: list[Path] | None = None) -> Check:
    if not shutil.which("mngr"):
        return Check("mngr-claude", "mngr Claude agent type", SKIP, "mngr not installed", tools=["mngr"])
    site_packages = _mngr_tool_site_packages() if site_packages is None else site_packages
    if any((sp / "imbue" / "mngr_claude").is_dir() for sp in site_packages):
        return Check("mngr-claude", "mngr Claude agent type", OK, "imbue-mngr-claude plugin installed", tools=["mngr"])
    return Check(
        "mngr-claude",
        "mngr Claude agent type",
        FAIL,
        "imbue-mngr-claude is not installed, so `mngr create` only offers the command agent types",
        "uv tool install --force imbue-mngr --with imbue-mngr-claude   (the quick-install script does this for you)",
        ["mngr"],
    )


def check_mngr_default_type() -> Check:
    if not shutil.which("mngr"):
        return Check("mngr-default", "mngr default agent type", SKIP, "mngr not installed", tools=["mngr"])
    # In mngr 0.3.1 the merged `mngr config get` does not show commands.* keys, so read each scope.
    for scope in ("local", "project", "user"):
        rc, out = _run(["mngr", "config", "get", "commands.create.type", "--scope", scope])
        value = out.splitlines()[-1].strip() if out else ""
        if rc == 0 and value and "not found" not in value.lower() and "error" not in value.lower():
            return Check("mngr-default", "mngr default agent type", OK, f"{value} ({scope} scope)", tools=["mngr"])
    return Check(
        "mngr-default",
        "mngr default agent type",
        FAIL,
        "not set, so a bare `mngr create` stops with 'No agent type provided'",
        "mngr config set commands.create.type claude --scope user",
        ["mngr"],
    )


def check_git_repo(cwd: Path | None = None) -> Check:
    cwd = cwd or Path.cwd()
    rc, _ = _run(["git", "-C", str(cwd), "rev-parse", "--is-inside-work-tree"])
    if rc != 0:
        return Check(
            "git-repo",
            "Current folder is a git repo",
            WARN,
            f"{cwd} is not a git repo",
            "cd into the project you want agents to work on (mngr and Sculptor both work on a git repo).",
            ["mngr", "sculptor"],
        )
    rc, _ = _run(["git", "-C", str(cwd), "rev-parse", "HEAD"])
    if rc != 0:
        return Check(
            "git-repo",
            "Current folder is a git repo",
            WARN,
            "git repo with no commits yet",
            "git commit --allow-empty -m 'first commit'   (agent worktrees branch from a commit)",
            ["mngr", "sculptor"],
        )
    return Check("git-repo", "Current folder is a git repo", OK, str(cwd), tools=["mngr", "sculptor"])


def run_checks(cwd: Path | None = None) -> list[Check]:
    return [
        check_platform(),
        check_binary("git", "git", ["mngr", "sculptor"], _apt_or_brew("git", "git")),
        check_binary("tmux", "tmux (mngr core)", ["mngr"], _apt_or_brew("tmux", "tmux")),
        check_binary("jq", "jq (mngr core)", ["mngr"], _apt_or_brew("jq", "jq")),
        check_binary(
            "xxd",
            "xxd (mngr agent scripts)",
            ["mngr"],
            _apt_or_brew("xxd", "vim"),
            why="mngr's local agent scripts call xxd for event IDs, and `mngr dependencies` does not check it",
        ),
        check_binary("uv", "uv", ["mngr"], "curl -LsSf https://astral.sh/uv/install.sh | sh"),
        check_python(),
        check_binary(
            "claude", "Claude Code CLI", ["mngr", "sculptor"], "curl -fsSL https://claude.ai/install.sh | bash"
        ),
        check_claude_login(),
        check_mngr_installed(),
        check_mngr_claude_plugin(),
        check_mngr_default_type(),
        check_binary(
            "ssh",
            "ssh (remote agents)",
            ["mngr"],
            _apt_or_brew("openssh-client", "openssh"),
            required=False,
            why="only needed to connect to remote agents",
        ),
        check_binary(
            "rsync",
            "rsync (file sync)",
            ["mngr"],
            _apt_or_brew("rsync", "rsync"),
            required=False,
            why="only needed for mngr rsync and remote hosts",
        ),
        check_git_repo(cwd),
    ]


MARK = {OK: "ok  ", WARN: "warn", FAIL: "FAIL", SKIP: "skip"}


def render_text(checks: list[Check]) -> str:
    lines = ["first-run-doctor: is this machine ready for mngr and Sculptor?", ""]
    for c in checks:
        lines.append(f"[{MARK[c.status]}] {c.label}: {c.found}")
        if c.fix and c.status in (WARN, FAIL):
            lines.append(f"       fix: {c.fix}")
    fails = sum(c.status == FAIL for c in checks)
    warns = sum(c.status == WARN for c in checks)
    lines += ["", f"{fails} blocker(s), {warns} warning(s). Docs: {MNGR_DOCS} and {SCULPTOR_DOCS}"]
    return "\n".join(lines)


def exit_code(checks: list[Check]) -> int:
    if any(c.status == FAIL for c in checks):
        return 1
    if any(c.status == WARN for c in checks):
        return 2
    return 0


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="first-run-doctor", description=__doc__.splitlines()[0])
    ap.add_argument("--json", action="store_true", help="print results as JSON")
    ap.add_argument("--cwd", type=Path, default=None, help="project folder to check (default: current folder)")
    args = ap.parse_args(argv)
    checks = run_checks(args.cwd)
    if args.json:
        print(json.dumps([asdict(c) for c in checks], indent=2))
    else:
        print(render_text(checks))
    return exit_code(checks)


if __name__ == "__main__":
    sys.exit(main())
