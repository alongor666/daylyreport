# Skill System Verification Examples

> **说明**：早期版本中假设导入 `skill_refactor` 模块的示例属于未实现伪代码；本仓库实际可执行入口为 [scripts/audit_agent_instructions.py](../../../scripts/audit_agent_instructions.py) 与 [tests/test_agent_instructions.py](../../../tests/test_agent_instructions.py)。

## 1. 运行仓库指令与技能审计

```bash
python3 scripts/audit_agent_instructions.py
```

输出覆盖：
- `AGENTS.md` / `CLAUDE.md` 及核心指令文件一致性
- `.claude/skills/*/SKILL.md` Frontmatter 与相对链接完整性
- 端口、路由、脚本与源码事实对齐检查
- `.claude/settings.local.json` 只读权限风险提示（不自动修改权限）

## 2. 运行隔离测试集

```bash
python3 -m unittest discover -s tests -v
```

包含：
- 指令校验器的正反用例（使用临时目录隔离，不修改仓库）
- 正反交互边界场景矩阵测试
- 基于合成数据的 `DataProcessor` 冒烟验证（不读取真实业务 CSV/JSON）

## 3. 查看可选记忆模板（只读）

```bash
python3 -c "import json; print(list(json.load(open('.claude/skills/.memory/project_knowledge.json')).keys()))"
```

除非用户明确要求记录长期记忆，否则不要在常规任务中写入 `project_knowledge.json`。
