#!/usr/bin/env bash
set -euo pipefail
root=$(mktemp -d)
trap 'rm -rf -- "$root"' EXIT
export HOME="$root/test home" CODEX_HOME="$root/test home/.codex" CODEX_THREAD_ID=test1
export XDG_STATE_HOME="$root/state" PATH="$root/bin:$PATH" PYTHONUTF8=1
mkdir -p "$CODEX_HOME" "$root/bin" "$root/job dir"
echo '{"models":[{"slug":"demo/a","visibility":"list","supported_in_api":true},{"slug":"demo/b","visibility":"list","supported_in_api":true}]}' > "$CODEX_HOME/cc-switch-model-catalog.json"
cat > "$root/bin/codex" <<'MOCK'
#!/usr/bin/env bash
set -eu
while (( $# )); do
 case "$1" in -m) model=$2;; -o) out=$2;; esac
 shift
done
cat >/dev/null
echo '{"type":"item.completed","item":{"type":"command_execution","command":"echo detailed","exit_code":0}}'
echo '{"type":"turn.completed","usage":{"input_tokens":123,"output_tokens":9}}'
echo "$model" > "$out"
MOCK
chmod +x "$root/bin/codex"
bash install.sh
s="$CODEX_HOME/skills/agent-teamwork/scripts"
py=python3
if [[ $OSTYPE == msys* ]]; then py=python; fi
session() { "$py" "$s/session.py" "$@"; }
session on demo/a --participation low
bash "$s/worker.sh" --session "$root/job dir" <<< test > "$root/result" 2> "$root/detail" || { cat "$root/detail"; exit 1; }
grep demo/a "$root/result"
if grep detailed "$root/detail"; then exit 1; fi
log="$HOME/.local/bin/team-log"
"$log" usage | grep input_tokens=123
id=$("$log" list | cut -d' ' -f1)
bash "$s/worker.sh" --continue "$id" demo/a "$root/job dir" <<< next
session switch demo/b
session level --participation high
bash "$s/worker.sh" --session "$root/job dir" <<< test > "$root/result" 2> "$root/detail"
grep detailed "$root/detail"
grep demo/b "$root/result"
session off
if session route; then exit 1; fi
if [[ $OSTYPE == msys* ]]; then
  export LOG_CMD="$(cygpath -w "$log.cmd")"
  pwsh -NoProfile -Command '& $env:LOG_CMD usage' | grep input_tokens=123
fi
