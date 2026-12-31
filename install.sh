#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$(realpath "$0")")"
port=${1:-15721}
[[ $port =~ ^[1-9][0-9]{0,4}$ ]] && ((port<=65535)) || { echo '请指定有效的本地代理端口'; exit 2; }
for dep in codex jq python3 timeout realpath sed mktemp; do
  command -v "$dep" >/dev/null || { echo "缺少 $dep"; exit 1; }
done
root=${CODEX_HOME:-$HOME/.codex}
dest="$root/skills/agent-teamwork"
bin="$HOME/.local/bin/team-log"
for path in "$dest" "$bin"; do
  if [[ -e $path || -L $path ]]; then echo "已存在，未覆盖 $path"; exit 1; fi
done
mkdir -p "$root/skills" "$HOME/.local/bin"
mkdir "$dest"
cp -R agent-teamwork/. "$dest/"
sed -i "s/127.0.0.1:15721/127.0.0.1:$port/g" "$dest/scripts/worker.sh"
chmod +x "$dest/scripts/team-log" "$dest/scripts/worker.sh"
ln -s "$dest/scripts/team-log" "$bin"
echo "安装完成 $dest  代理 http://127.0.0.1:$port/v1"
if ! bash "$dest/scripts/worker.sh" --list | grep .; then
 echo "尚未找到可用目录，请在 CC Switch 配置 Codex 模型并检查 $root/cc-switch-model-catalog.json"
fi
echo "重新打开 Codex 会话。查看历史可运行 $bin list"
