# Agent Team

让当前 Codex 对话负责规划与验收，通过 CC Switch 把子任务交给指定模型。只有明确要求派工时才启动后台会话。支持按代理商、渠道和模型简称匹配。

## 安装

Windows 请在 Git for Windows 的 **Git Bash** 中执行下方命令。需要 Python 3.8+（`python`）、Codex CLI（优先使用 PATH 中的 `codex.exe`）和 CC Switch。无需 jq 或管理员权限。PowerShell 中可用 `& "$HOME/.local/bin/team-log.cmd" list` 查看日志。

Ubuntu 和其他 Linux 发行版需要 Bash、Python 3、jq 和 GNU 工具。

两种系统都需先配置 CC Switch 的模型目录和本地代理。安装、派工验证和更新步骤见[使用说明](使用说明.md)。

```bash
git clone https://github.com/Icarus-max/agent-teamwork.git
cd agent-teamwork
bash install.sh
```

默认端口为 15721。使用其他端口时可运行 `bash install.sh 18080`。安装程序不会覆盖同名技能或现有命令。

## 使用

重新打开 Codex 会话，按实际配置发出指令，也可以直接调用 `$agent-teamwork`。

> 让 NewAPI 的 DeepSeek 在临时副本里修复这个函数并跑测试，你来验收。

在终端运行 `team-log live` 跟踪最新任务，`team-log list` 列出历史，`team-log show ID` 查看指定任务。若命令不在 PATH 中，使用 `~/.local/bin/team-log`。

## 数据与权限

后台使用临时 Codex 会话。任务内容、读取的文件和命令结果可能发送到所选模型服务。只提供必要的副本，工作区写入限制无法保证隔离所有读取。命令和输出保存在本机，可能包含敏感内容。不要将日志、凭据或模型配置提交到仓库。
