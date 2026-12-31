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

## 主模型参与度

> 维持协作 NewAPI 的 DeepSeek，主模型参与度低。

- **主模型参与度高**（默认）主模型跟进详细执行过程并指导返工。
- **主模型参与度低** 把实施、测试和最多两轮修复放在一次后台调用，主会话接收短摘要，详细过程仍可用 `team-log live` 查看。返工沿用同一工作副本与前次摘要，不保留完整模型会话。摘要与日志一起保存在本地，可能含项目内容。

`team-log usage` 查看最近一次执行模型报告的用量，可追加任务 ID。缓存输入和推理输出分别属于输入和输出，不重复计费汇总。未包含主会话用量，实际节省取决于任务和服务商。

## 持续协作

在同一 Codex 对话中说“后面一直和 NewAPI 的 DS 4.1 协作”，之后直接给任务即可。说“现在谁在协作”查看状态，“后面换成 Gemini 氩气”切换执行模型，“关闭协作”停止后续派工。“这次自己做”只跳过一次。随时说“主模型参与度调高”或“你少参与一点”切换参与度，查询协作时会显示当前档位。模糊名称由主模型对照目录解析。

主模型按技能指令选择是否派工。设置按 CODEX_THREAD_ID 独立保存在 Codex 主目录下的 agent-teamwork-state 中，不包含聊天内容。换模型不会开启已关闭的协作，关闭不会终止已经启动的进程。
