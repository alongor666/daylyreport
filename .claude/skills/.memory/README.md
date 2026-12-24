# Project Memory Schema (Optional Historical Design Note)

> **现状说明**：本仓库当前**未实现**名为 `skill_orchestrator` 或 `skill_refactor` 的可导入 Python 包，也不存在自动写入记忆的后台钩子。
> 请勿在脚本中尝试导入 `skill_orchestrator` 或 `skill_refactor`，也不要在未获用户明确要求时自动修改 [project_knowledge.json](project_knowledge.json)。

## 用途与边界

- `project_knowledge.json` 仅作为可选的手工结构化记录模板，用于登记已核实的模式或演进摘要。
- 不得在其中存储任何真实业务明细、客户个人信息、凭据或 `.env` 内容。
- 仅在用户明确要求更新长期记录时才写入该文件；常规开发与调试任务不要求读写本目录。

## 结构概览 (`project_knowledge.json`)

- `metadata`：`created`、`last_updated`、`version`
- `patterns`：`problems` / `solutions` 列表
- `evolution`：`skill_changes` / `refactoring_history`
- `metrics`：`skill_usage` / `performance`
- `learning`：`success_patterns` / `failure_patterns`
- `insights`：`last_health_check`、`recurring_issues`、`improvement_opportunities`

## 实际可用的审计入口

如需检查当前仓库指令与技能健康度，请运行真实脚本：

```bash
python3 scripts/audit_agent_instructions.py
python3 -m unittest discover -s tests -v
```
