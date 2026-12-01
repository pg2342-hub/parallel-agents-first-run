import subprocess
from pathlib import Path

from firstrun import doctor as d


def test_platform_apple_silicon_ok():
    assert d.check_platform("Darwin", "arm64").status == d.OK


def test_platform_intel_mac_warns_for_sculptor():
    c = d.check_platform("Darwin", "x86_64")
    assert c.status == d.WARN and "Apple Silicon" in c.fix


def test_platform_linux_arm_ok_and_windows_fails():
    assert d.check_platform("Linux", "aarch64").status == d.OK
    assert d.check_platform("Windows", "AMD64").status == d.FAIL


def test_login_api_key(tmp_path):
    c = d.check_claude_login({"ANTHROPIC_API_KEY": "x"}, tmp_path, "Linux")
    assert c.status == d.OK and "--pass-env" in c.found


def test_login_credentials_file(tmp_path):
    (tmp_path / ".claude").mkdir()
    (tmp_path / ".claude" / ".credentials.json").write_text("{}")
    assert d.check_claude_login({}, tmp_path, "Linux").status == d.OK


def test_login_missing_linux_fails_mac_warns(tmp_path):
    assert d.check_claude_login({}, tmp_path, "Linux").status == d.FAIL
    assert d.check_claude_login({}, tmp_path, "Darwin").status == d.WARN


def test_missing_binary_required_vs_optional():
    assert d.check_binary("definitely-not-a-binary-xyz", "x", [], "fix").status == d.FAIL
    assert d.check_binary("definitely-not-a-binary-xyz", "x", [], "fix", required=False).status == d.WARN


def test_mngr_claude_plugin_detection(tmp_path, monkeypatch):
    monkeypatch.setattr(d.shutil, "which", lambda b: "/usr/bin/mngr")
    sp = tmp_path / "site-packages"
    (sp / "imbue" / "mngr").mkdir(parents=True)
    assert d.check_mngr_claude_plugin([sp]).status == d.FAIL
    (sp / "imbue" / "mngr_claude").mkdir()
    assert d.check_mngr_claude_plugin([sp]).status == d.OK


def test_git_repo_states(tmp_path):
    assert d.check_git_repo(tmp_path).status == d.WARN
    subprocess.run(["git", "init", "-q", str(tmp_path)], check=True)
    c = d.check_git_repo(tmp_path)
    assert c.status == d.WARN and "no commits" in c.found
    subprocess.run(
        [
            "git",
            "-C",
            str(tmp_path),
            "-c",
            "user.email=a@b",
            "-c",
            "user.name=a",
            "commit",
            "-q",
            "--allow-empty",
            "-m",
            "x",
        ],
        check=True,
    )
    assert d.check_git_repo(tmp_path).status == d.OK


def test_exit_codes():
    ok = d.Check("a", "a", d.OK, "")
    warn = d.Check("b", "b", d.WARN, "")
    fail = d.Check("c", "c", d.FAIL, "")
    assert d.exit_code([ok]) == 0 and d.exit_code([ok, warn]) == 2 and d.exit_code([warn, fail]) == 1


def test_main_runs(capsys):
    rc = d.main(["--cwd", str(Path.cwd())])
    out = capsys.readouterr().out
    assert "first-run-doctor" in out and rc in (0, 1, 2)
