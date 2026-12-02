#!/usr/bin/env bash
# Replays a new user's first run of mngr inside a clean Ubuntu 24.04 container.
#
# MODE=as_documented  follows the mngr README "Manual install" section and its first example (adding an agent name and --yes so it runs unattended).
# MODE=with_fixes     same path plus the kit's three fixes (xxd, the Claude agent plugin, a default agent type).
#
# Each step appends one JSON line to $OUT/steps.jsonl: id, title, source, command, ok, seconds, tail.
# A step "passes" when its command exits 0 and, where set, its expected text shows up.
set -uo pipefail

MODE="${MODE:-as_documented}"
OUT="${OUT:-/out}"
mkdir -p "$OUT"
: > "$OUT/steps.jsonl"
export PATH="$HOME/.local/bin:$PATH"

step() {  # step <id> <title> <source> <expect-regex or ''> <command...>
  local id="$1" title="$2" source="$3" expect="$4"; shift 4
  local cmd="$*" t0 t1 rc out ok
  t0=$(date +%s.%N)
  out=$(bash -o pipefail -lc "$cmd" 2>&1); rc=$?
  t1=$(date +%s.%N)
  ok=false
  if [ $rc -eq 0 ]; then ok=true; fi
  if [ -n "$expect" ]; then
    if printf '%s' "$out" | grep -Eq "$expect"; then ok=true; else ok=false; fi
  fi
  python3 - "$id" "$title" "$source" "$cmd" "$ok" "$rc" "$t0" "$t1" "$out" >> "$OUT/steps.jsonl" <<'PY'
import json, sys
i, title, source, cmd, ok, rc, t0, t1, out = sys.argv[1:]
lines = [l for l in out.replace("\r", "").splitlines() if l.strip()]
print(json.dumps({"id": i, "title": title, "source": source, "command": cmd, "ok": ok == "true",
                  "exit": int(rc), "seconds": round(float(t1) - float(t0), 1), "tail": lines[-12:]}))
PY
  printf '%-4s %-5s %s\n' "$id" "$ok" "$title"
}

README="mngr README, Manual install"

step S1 "Install uv" "$README" "" \
  'curl -LsSf https://astral.sh/uv/install.sh | sh'
step S2 "Install mngr with uv" "$README" "" \
  'uv tool install imbue-mngr'
step S3 "mngr is on PATH in a new shell" "$README" "^mngr [0-9]" \
  'mngr --version'
step S4 "Core dependencies present" "install.sh step 3 (mngr dependencies)" "" \
  'out=$(mngr dependencies 2>&1); printf "%s\n" "$out"; ! printf "%s" "$out" | grep -Eq "\[core\] +missing"'
step S5 "Install Claude Code" "$README (optional dep: claude)" "" \
  'curl -fsSL https://claude.ai/install.sh | bash && claude --version'
step S6 "Make a project with one commit" "any first run" "" \
  'mkdir -p ~/demo && cd ~/demo && git init -q && git config user.email new@user.test && git config user.name "New User" && echo "# demo" > README.md && git add . && git commit -qm init'

if [ "$MODE" = "with_fixes" ]; then
  step F1 "Install xxd (used by mngr agent scripts)" "kit fix 1" "" \
    'sudo apt-get update -qq >/dev/null && sudo apt-get install -y -qq xxd >/dev/null && command -v xxd'
  step F2 "Add the Claude agent type plugin" "kit fix 2" "" \
    'uv tool install --force imbue-mngr --with imbue-mngr-claude'
  step F3 "Set a default agent type" "kit fix 3" "" \
    'mngr config set commands.create.type claude --scope user'
fi

KEYFLAG=""
if [ -n "${ANTHROPIC_API_KEY:-}" ]; then KEYFLAG="--pass-env ANTHROPIC_API_KEY"; fi

step S7 "First example: mngr create with a message" "mngr README, first example" "" \
  "cd ~/demo && timeout 180 mngr create first --yes --no-connect $KEYFLAG --message 'Reply with one word: hello'"

if [ "$MODE" = "as_documented" ]; then
  step S8 "Follow the error: set claude as the default" "mngr create error text" "" \
    'cd ~/demo && mngr config set commands.create.type claude --scope user && timeout 180 mngr create first --yes --no-connect --message "Reply with one word: hello"'
fi

sleep 45
step S9 "Agent is listed" "mngr README, mngr list" "first" \
  'cd ~/demo && mngr list'
step S10 "Agent scripts run cleanly (no missing tools)" "agent tmux pane" "" \
  'cd ~/demo && out=$(mngr capture first 2>&1) || { printf "%s\n" "$out"; exit 1; }; printf "%s\n" "$out" | tail -40; ! printf "%s" "$out" | grep -q "command not found"'
step S11 "Agent answered (transcript has a reply)" "mngr README, mngr transcript" "[Hh]ello" \
  'cd ~/demo && mngr transcript first'

python3 - "$OUT" "$MODE" <<'PY'
import json, sys, platform
out, mode = sys.argv[1:]
steps = [json.loads(l) for l in open(f"{out}/steps.jsonl")]
import os
summary = {"mode": mode, "date": __import__("datetime").date.today().isoformat(), "api_key": bool(os.environ.get("ANTHROPIC_API_KEY")), "image": "ubuntu:24.04", "passed": sum(s["ok"] for s in steps), "total": len(steps),
           "first_failure": next((s["id"] for s in steps if not s["ok"]), None), "steps": steps}
json.dump(summary, open(f"{out}/replay_{mode}.json", "w"), indent=2)
print(f"{mode}: {summary['passed']}/{summary['total']} steps passed; first failure: {summary['first_failure']}")
PY
