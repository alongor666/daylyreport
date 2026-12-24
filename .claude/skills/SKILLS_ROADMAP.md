# Claude Code Skills 目录与演进记录

> 仓级常驻规范见 [AGENTS.md](../../AGENTS.md) 与 [CLAUDE.md](../../CLAUDE.md)。
> 本文件索引 `.claude/skills/` 下真实存在的活跃技能，并记录历史归档对应关系；不含未经对照评测的 Token 节省或效果提升数字。

## 活跃技能清单（共 16 个）

| 分组 | 技能名称 | 入口文件 | 职责边界 |
|---|---|---|---|
| 数据与业务 | `analyzing-auto-insurance-data` | [SKILL.md](analyzing-auto-insurance-data/SKILL.md) | 车险业务口径、指标计算与异常分析 |
| 数据与业务 | `backend-data-processor` | [SKILL.md](backend-data-processor/SKILL.md) | `backend/data_processor.py` 清洗、合并、向量化去重 |
| 数据与业务 | `field-validation` | [SKILL.md](field-validation/SKILL.md) | 原始字段完整性与格式校验 |
| 数据与业务 | `data-cleaning-standards` | [SKILL.md](data-cleaning-standards/SKILL.md) | 缺失值、去重与字段标准化规范 |
| 数据与业务 | `staff-mapping-management` | [SKILL.md](staff-mapping-management/SKILL.md) | 业务员→机构/团队映射维护与冲突检测 |
| API 与前端 | `api-endpoint-design` | [SKILL.md](api-endpoint-design/SKILL.md) | Flask API 契约、入参校验与错误处理 |
| API 与前端 | `vue-component-dev` | [SKILL.md](vue-component-dev/SKILL.md) | Vue 3 组件、Pinia Store 与 ECharts 集成 |
| API 与前端 | `component-styling` | [SKILL.md](component-styling/SKILL.md) | BEM 命名、scoped CSS 与响应式布局 |
| API 与前端 | `css-design-tokens` | [SKILL.md](css-design-tokens/SKILL.md) | 护眼配色体系与 CSS Variables 令牌 |
| API 与前端 | `ux-copywriting-standards` | [SKILL.md](ux-copywriting-standards/SKILL.md) | 界面文案与数值格式化规范 |
| API 与前端 | `status-message-components` | [SKILL.md](status-message-components/SKILL.md) | Loading/Empty/Error/Toast 状态反馈 |
| API 与前端 | `user-guidance-flows` | [SKILL.md](user-guidance-flows/SKILL.md) | 首次引导、Tooltip 与帮助流程 |
| API 与前端 | `accessibility-standards` | [SKILL.md](accessibility-standards/SKILL.md) | WCAG 2.1 AA、ARIA 与键盘导航 |
| 调试与治理 | `testing-and-debugging` | [SKILL.md](testing-and-debugging/SKILL.md) | 联调排障（前端 `3000` / 后端 `5001`）与合成测试 |
| 调试与治理 | `deployment-and-ops` | [SKILL.md](deployment-and-ops/SKILL.md) | 本地运行（`scripts/dev_full.sh` / `./start_server.sh`）与构建 |
| 调试与治理 | `skill-refactor` | [SKILL.md](skill-refactor/SKILL.md) | 指令与技能一致性审计（调用 `scripts/audit_agent_instructions.py`） |

## 历史拆分与归档对照

- `theme-and-design-system` → 已拆分为 `css-design-tokens` 与 `component-styling`
- `data-governance-and-quality` → 已归档至 [_archive/data-governance-and-quality/SKILL.md](_archive/data-governance-and-quality/SKILL.md)，由 `field-validation`、`data-cleaning-standards`、`staff-mapping-management` 承接
- `ai-insights-and-ux-copy` → 已归档至 [_archive/ai-insights-and-ux-copy/SKILL.md](_archive/ai-insights-and-ux-copy/SKILL.md)，由 `ux-copywriting-standards`、`status-message-components`、`user-guidance-flows`、`accessibility-standards` 承接

## 一致性检查

```bash
python3 scripts/audit_agent_instructions.py
python3 -m unittest discover -s tests -v
```

详见历史重构摘要：[REFACTORING_COMPLETE.md](REFACTORING_COMPLETE.md)。
