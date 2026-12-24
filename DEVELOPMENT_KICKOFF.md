# 🚀 开发任务启动指引（含 v2.0 历史初始化说明）

> **现行说明**：`frontend/` 的 Vue 3 + Vite + Pinia 项目**已完成初始化与核心组件开发**，请勿重新执行 `npm create vue@latest frontend`。
> 日常开发与 Agent 协作请以根目录 [AGENTS.md](AGENTS.md)（[CLAUDE.md](CLAUDE.md) 指向同一真相源）和 [docs/DEVELOPER_GUIDE.md](docs/DEVELOPER_GUIDE.md) 为准。

---

## 1. 当前项目现状与快速启动

- **后端 (`backend/`)**：Flask 3.0 + Pandas，默认运行在 `http://localhost:5001`（可通过 `API_PORT` / `PORT` 覆盖），健康检查为 `GET /api/health`。
- **前端 (`frontend/`)**：Vue 3 + Vite 5 + Pinia 2 + Axios + ECharts 5，默认运行在 `http://localhost:3000`（`VITE_PORT`），代理 `/api` 至 `VITE_API_TARGET`（默认 `http://localhost:5001`）。
- **一键本地启动**：

```bash
bash scripts/dev_full.sh
```

- **分开启动**：

```bash
# 终端 1：后端
cd backend && python3 api_server.py

# 终端 2：前端
cd frontend && npm install && npm run dev
```

---

## 2. 按需查阅文档

- **仓级指令与开发边界**：[AGENTS.md](AGENTS.md) / [CLAUDE.md](CLAUDE.md)
- **文档总导航**：[docs/DOCS_INDEX.md](docs/DOCS_INDEX.md)
- **开发者指南（含迁移说明）**：[docs/DEVELOPER_GUIDE.md](docs/DEVELOPER_GUIDE.md)
- **架构设计**：[docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)
- **设计系统规范**：[docs/DESIGN_GUIDE.md](docs/DESIGN_GUIDE.md)
- **产品需求规格**：[docs/PRODUCT_SPEC.md](docs/PRODUCT_SPEC.md)
- **字段映射与业务口径**：[docs/FIELD_MAPPING.md](docs/FIELD_MAPPING.md) 与 [开发文档/CLAUDE.md](开发文档/CLAUDE.md)
- **版本历史与协作指南**：[CHANGELOG.md](CHANGELOG.md)、[HOW_TO_ENSURE_CONSISTENCY.md](HOW_TO_ENSURE_CONSISTENCY.md)
- **历史归档参考**：[docs/archive/README.md](docs/archive/README.md)、[docs/v1.0-archived/README.md](docs/v1.0-archived/README.md)

---

## 3. 核心开发契约与验证目标

- **前端**：Vue 3 Composition API（`<script setup>`）、Pinia 状态管理（避免全局变量）、CSS Variables + BEM（避免硬编码配色/间距）、Toast 组件替代 `alert()`、API 统一经 `frontend/src/services/api.js` 封装。
- **后端**：核心清洗与聚合写在 `backend/data_processor.py`，路由参数校验在 `backend/api_server.py`，日期与去重遵循向量化契约（见 [AGENTS.md](AGENTS.md)）。
- **按改动范围验证**：
  - 指令/技能变更：`python3 scripts/audit_agent_instructions.py` 与 `python3 -m unittest discover -s tests -v`
  - 前端变更：`cd frontend && npm run lint && npm run build` 并在本地预览核对受影响页面
  - 后端变更：隔离合成数据测试与 `GET /api/health`、`GET /api/filter-options` 等受影响接口实测

---

## 4. 给新会话/新成员的任务启动模板

可直接按实际需求填写具体目标与验收条件，无需机械套用固定步骤汇报：

```markdown
目标：<具体要解决的问题或交付的功能>
范围：<涉及的目录/接口/组件，以及不要改动的部分>
参考入口：根目录 AGENTS.md，及对应的 docs/ 或 .claude/skills/ 文档
验收条件：<可观察的命令输出、测试结果或页面行为>
```
