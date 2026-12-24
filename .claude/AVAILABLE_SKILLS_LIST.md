# 项目本地 Claude Skills 目录

> 仓级常驻规范统一见 [AGENTS.md](../AGENTS.md) 与 [CLAUDE.md](../CLAUDE.md)。
> 以下清单仅反映本仓库 `.claude/skills/` 目录下真实存在的活跃技能（共 16 个）；不含未经对照实测的 Token 节省或效果提升估算。

## 活跃技能清单（16 个）

### 核心业务与数据处理（5 个）

| 技能 | 路径 | 适用场景 |
|---|---|---|
| `analyzing-auto-insurance-data` | [SKILL.md](skills/analyzing-auto-insurance-data/SKILL.md) | 车险业务口径、异常规则与指标分析（受隐私脱敏边界约束） |
| `backend-data-processor` | [SKILL.md](skills/backend-data-processor/SKILL.md) | `backend/data_processor.py` Excel/CSV 清洗、合并与向量化去重 |
| `field-validation` | [SKILL.md](skills/field-validation/SKILL.md) | 原始字段完整性、格式与范围校验 |
| `data-cleaning-standards` | [SKILL.md](skills/data-cleaning-standards/SKILL.md) | 缺失值处理、去重与标准化规则 |
| `staff-mapping-management` | [SKILL.md](skills/staff-mapping-management/SKILL.md) | 业务员→机构/团队映射表维护与同名冲突检测 |

### API 与前端工程（8 个）

| 技能 | 路径 | 适用场景 |
|---|---|---|
| `api-endpoint-design` | [SKILL.md](skills/api-endpoint-design/SKILL.md) | `backend/api_server.py` 路由、入参校验与响应契约 |
| `vue-component-dev` | [SKILL.md](skills/vue-component-dev/SKILL.md) | Vue 3 `<script setup>`、Pinia Store、ECharts 集成 |
| `component-styling` | [SKILL.md](skills/component-styling/SKILL.md) | BEM 命名、scoped CSS 与响应式组件样式 |
| `css-design-tokens` | [SKILL.md](skills/css-design-tokens/SKILL.md) | 护眼配色与 `frontend/src/assets/styles/variables.css` 令牌 |
| `ux-copywriting-standards` | [SKILL.md](skills/ux-copywriting-standards/SKILL.md) | 界面文案、错误提示与数值格式化规范 |
| `status-message-components` | [SKILL.md](skills/status-message-components/SKILL.md) | Loading/Empty/Error/Toast 状态反馈组件 |
| `user-guidance-flows` | [SKILL.md](skills/user-guidance-flows/SKILL.md) | 首次引导、Tooltip 与快捷键帮助 |
| `accessibility-standards` | [SKILL.md](skills/accessibility-standards/SKILL.md) | WCAG 2.1 AA、ARIA 与键盘导航规范 |

### 调试、运行与技能审计（3 个）

| 技能 | 路径 | 适用场景 |
|---|---|---|
| `testing-and-debugging` | [SKILL.md](skills/testing-and-debugging/SKILL.md) | 前后端联调排障（默认前端 `3000`、后端 `5001`）与合成测试入口 |
| `deployment-and-ops` | [SKILL.md](skills/deployment-and-ops/SKILL.md) | 本地一键启动（`scripts/dev_full.sh` / `./start_server.sh`）与构建运维 |
| `skill-refactor` | [SKILL.md](skills/skill-refactor/SKILL.md) | 仓库指令与技能审计（配合 `python3 scripts/audit_agent_instructions.py`） |

## 历史归档（不作现行规范）

- `.claude/skills/_archive/data-governance-and-quality/`（已拆分为 `field-validation`、`data-cleaning-standards`、`staff-mapping-management`）
- `.claude/skills/_archive/ai-insights-and-ux-copy/`（已拆分为 `ux-copywriting-standards`、`status-message-components`、`user-guidance-flows`、`accessibility-standards`）

## 验证与维护

```bash
python3 scripts/audit_agent_instructions.py
python3 -m unittest discover -s tests -v
```
