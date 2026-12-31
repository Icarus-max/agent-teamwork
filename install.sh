#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$(realpath "$0")")"
port=${1:-15721}
[[ $port =~ ^[1-9][0-9]{0,4}$ ]] && ((port<=65535)) || { echo '请指定有效的本地代理端口'; exit 2; }
deps=(codex jq python3)
windows=false
case "$OSTYPE" in
  msys*|cygwin*)
    windows=true
    deps=(python cygpath)
    command -v codex.exe >/dev/null || deps+=(codex)
    python -c 'import sys; assert sys.version_info >= (3,8)' || exit 1
    ;;
esac
for dep in "${deps[@]}" timeout realpath sed mktemp; do
  command -v "$dep" >/dev/null || { echo "缺少 $dep"; exit 1; }
done
root=${CODEX_HOME:-$HOME/.codex}
dest="$root/skills/agent-teamwork"
bin="$HOME/.local/bin/team-log"
paths=("$dest" "$bin")
if $windows; then paths+=("$bin.cmd"); fi
for path in "${paths[@]}"; do
  if [[ -e $path || -L $path ]]; then echo "已存在，未覆盖 $path"; exit 1; fi
done
mkdir -p "$root/skills" "$HOME/.local/bin"
mkdir "$dest"
cp -R agent-teamwork/. "$dest/"
sed -i "s/127.0.0.1:15721/127.0.0.1:$port/g" "$dest/scripts/worker.sh"
chmod +x "$dest/scripts/team-log" "$dest/scripts/worker.sh"
if $windows; then
  cp "$dest/scripts/team-log" "$bin"
  printf '@echo off\r\n"%s" "%%~dp0team-log" %%*\r\n' "$(cygpath -w /bin/bash.exe)" > "$bin.cmd"
else
  ln -s "$dest/scripts/team-log" "$bin"
fi
echo "安装完成 $dest  代理 http://127.0.0.1:$port/v1"
if ! bash "$dest/scripts/worker.sh" --list | grep .; then
 echo "尚未找到可用目录，请在 CC Switch 配置 Codex 模型并检查 $root/cc-switch-model-catalog.json"
fi
echo "重新打开 Codex 会话。查看历史可运行 $bin list"
