# Repository Guidelines

本文件是 `alongor666/daylyreport` 的仓级唯一常驻指令入口（[CLAUDE.md](CLAUDE.md) 直接引用本文件，不另行复制规则）。历史启动/归档文档若与本文件或仓库源码冲突，以仓库源码与实际命令输出为最终事实，并同步修正漂移文档。

## 1. 项目结构与事实入口

- **前端 (`frontend/`)**：Vue 3 + Vite + Pinia + ECharts，入口为 `frontend/index.html` → `frontend/src/main.js`。
  - 组件：`frontend/src/components/`（通用组件 `common/`、看板组件 `dashboard/`）与 `frontend/src/views/Dashboard.vue`
  - 状态：`frontend/src/stores/{app,filter,data}.js`（`app.ts` 为最小占位）
  - API 客户端：主实现为 `frontend/src/services/api.js`（`api.ts` 仅含最小 `healthCheck` 占位）
  - 样式与令牌：`frontend/src/assets/styles/{variables,base,global}.css`
- **后端 (`backend/`)**：Flask 3.0 + Flask-CORS + Pandas 2.x。
  - `backend/api_server.py`：REST API 路由（默认端口 `5001`，通过 `API_PORT` / `PORT` 覆盖；根路径 `/` 优先返回 `static/index.html`）
  - `backend/data_processor.py`：`DataProcessor` 清洗、去重、聚合与占比计算（共享逻辑优先写在这里）
- **静态产物 (`static/`)**：后端托管的静态构建目录；改动前端后按需将最新 `frontend/dist/*` 同步至此并注明来源。
- **文档与设计 (`docs/` 与 `开发文档/`)**：总导航见 [docs/DOCS_INDEX.md](docs/DOCS_INDEX.md)；核心文档为 [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)、[docs/PRODUCT_SPEC.md](docs/PRODUCT_SPEC.md)、[docs/DEVELOPER_GUIDE.md](docs/DEVELOPER_GUIDE.md)、[docs/DESIGN_GUIDE.md](docs/DESIGN_GUIDE.md)、[docs/FIELD_MAPPING.md](docs/FIELD_MAPPING.md)。`docs/archive/` 与 `docs/v1.0-archived/` 仅作历史参考，勿作现行规范引用。

## 2. 按需入口路由与缺失回退

低频操作与领域细则按需加载，不预设固定角色或全量预读门槛：

| 任务场景 | 触发条件 | 按需入口 |
|---|---|---|
| 文档导航 / 架构 / 需求 / 配色 | 查系统设计、接口或设计令牌 | [docs/DOCS_INDEX.md](docs/DOCS_INDEX.md)、[docs/DEVELOPER_GUIDE.md](docs/DEVELOPER_GUIDE.md)、[docs/DESIGN_GUIDE.md](docs/DESIGN_GUIDE.md) |
| 字段口径与业务约束 | 涉及指标定义、占比口径、筛选联动或脱敏字段 | [docs/FIELD_MAPPING.md](docs/FIELD_MAPPING.md)、[开发文档/CLAUDE.md](开发文档/CLAUDE.md) |
| 后端数据处理与 API | 改 `data_processor.py` / `api_server.py` / 校验或清洗 | `.claude/skills/backend-data-processor/SKILL.md`、`.claude/skills/api-endpoint-design/SKILL.md`、`.claude/skills/field-validation/SKILL.md`、`.claude/skills/data-cleaning-standards/SKILL.md`、`.claude/skills/staff-mapping-management/SKILL.md` |
| 前端 Vue 组件 / 样式 / UX | 改 `.vue` 组件、Pinia Store、ECharts、BEM/CSS 变量或可访问性 | `.claude/skills/vue-component-dev/SKILL.md`、`.claude/skills/component-styling/SKILL.md`、`.claude/skills/css-design-tokens/SKILL.md`、`.claude/skills/ux-copywriting-standards/SKILL.md`、`.claude/skills/status-message-components/SKILL.md`、`.claude/skills/user-guidance-flows/SKILL.md`、`.claude/skills/accessibility-standards/SKILL.md` |
| 调试与本地运行 | 排查报错、联调端口、构建部署 | `.claude/skills/testing-and-debugging/SKILL.md`、`.claude/skills/deployment-and-ops/SKILL.md` |
| 指令与技能审计 | 审计或重构 `.claude/skills/` 与指令文件 | `.claude/skills/skill-refactor/SKILL.md`、`python3 scripts/audit_agent_instructions.py` |

**入口缺失或冲突处理**：若目标文档、技能、脚本或参考文件不存在，或内容与源码不一致，不得臆测替代；直接回退至仓库源码与实际命令输出确认事实，并在结果中明确标注缺失入口、实际替代路径与发现的漂移。

## 3. 常用命令与运行事实

- Python 环境：`python3 -m venv .venv && source .venv/bin/activate && pip install -r requirements.txt`
- 环境自检：`python3 scripts/check_env.py`
- 一键本地联调（后端 `5001` + 前端 Vite 默认 `3000`）：`bash scripts/dev_full.sh`
- 单独启动后端：`cd backend && python3 api_server.py` 或 `./start_server.sh`（默认监听 `http://localhost:5001`，可通过 `API_PORT` / `PORT` 覆盖）
- 单独启动前端：`cd frontend && npm install && npm run dev`（默认监听 `http://localhost:3000`，由 `frontend/.env.example` 中的 `VITE_PORT` 与 `VITE_API_TARGET=http://localhost:5001` 控制）
- 前端检查与构建：`cd frontend && npm run lint && npm run build`（需要更新后端静态首页时再同步 `cp -R dist/* ../static/`）
- 指令与测试验证：`python3 scripts/audit_agent_instructions.py` 与 `python3 -m unittest discover -s tests -v`

## 4. 编码契约与业务约束

- **后端 (Python / Flask / Pandas)**：遵循 PEP 8；关键聚合与口径函数保持纯函数或可测结构，为非显而易见的口径、入参/出参与异常边界编写中文 docstring/注释。
  - 日期按天比较使用 `Series.dt.normalize()`，星期索引使用 `Series.dt.dayofweek`（周一=0），去重使用 `duplicated(...)` 掩码反选（映射保留 `first`，历史合并保留 `last`）。
  - 占比类指标统一返回 `ratios.<name>.{premium,count}.{day,last7d,last30d}`；分母为 0 返回 `0.0`，结果裁剪至 `[0, 1]`；单交占比仅以 `险别组合=单交` 判定，电销以 `终端来源=0110融合销售` 判定，新保以 `是否续保=新保` 判定。
- **前端 (Vue 3 / Pinia / ECharts)**：组件采用 Composition API（`<script setup>`）与 PascalCase 命名（如 `KpiCard.vue`），props 显式类型与默认值，事件用 kebab-case；共享状态通过 Pinia store 管理，避免全局变量与直接 `alert()`（改用 Toast）；前端占比仅格式化展示后端 `ratios.*`，不做二次口径重算。
- **样式与视觉契约**：使用 scoped CSS + CSS Variables + BEM（如 `.kpi-card__value`），避免硬编码颜色或间距。护眼色板与标签格式保持稳定：
  - 主数据 (`D`)：`#5B8DEF`；上周对比 (`D-7`)：`#8B95A5`；前周对比 (`D-14`)：`#C5CAD3`
  - 上升趋势：`#52C41A`；下降趋势：`#F5222D`；持平状态：`#8B95A5`
  - 内部语义代码保持 `D` / `D-7` / `D-14`（UI 图例显示中文“当周 / 上周 / 上上周”）；标签格式：`"D (MM-DD): 数值 趋势符号 变化率"`；保费类指标统一万元整数（`wanInt`），全局件数标签统一使用“件数”。

## 5. 判断边界、验证与验收标准

- **意图与口径边界**：
  - 结合上下文区分纯讨论、状态查询与可执行委托；暂停后的状态查询不构成恢复执行或新增写入的授权。
  - 已有明确文档或代码事实的业务口径直接复用；未决业务口径或权限/范围扩大问题显式列出证据与选项交由用户裁决，不自行猜测。
  - 用户质疑事实或结论时，先复核仓库代码与实测输出，再依据证据坚持或修正，不无条件迎合。
- **按改动范围匹配可观察验证**（禁止伪造通过、降标断言或将未执行记为通过）：
  - 指令/文档/技能改动：运行 `python3 scripts/audit_agent_instructions.py` 与 `python3 -m unittest discover -s tests -v`。
  - 后端逻辑/接口改动：运行对应隔离/合成数据测试（`tests/` 优先使用 `tempfile` 合成数据，不依赖真实业务文件）；若环境具备 Flask，实测 `GET /api/health`、`GET /api/filter-options` 与受影响端点并记录命令与输出。
  - 前端/UI 改动：运行 `cd frontend && npm run lint && npm run build`，在本地服务下核对受影响视图、响应式与配色并留存证据。
  - 环境缺依赖导致某项无法执行时，如实记录为“未执行”及原因，不得宣称通过；未经对照基准评测不得宣称模型或流程能力提升。

## 6. 数据安全、权限与协作流程

- **数据与隐私红线**：
  - 禁止在仓库提交、日志、测试输出或 PR 中包含或暴露真实客户明细、敏感字段（被保险人、投保人、车牌号、车架号/VIN、发动机号、行驶证车主、证件号、批单号、续保单号等）以及 `.env` / 密钥 / 凭据。
  - 注意：当前 `.gitignore` 仅忽略 `*.xlsx`，**并未忽略 `*.csv`、`*.json` 或 `data/`**；执行 `git add` 前务必检查 `git status`，切勿误将真实 CSV/映射 JSON 或运行日志加入暂存区。`DataProcessor` 当前默认读取仓库根目录的合并 CSV 与映射 JSON，测试请使用独立临时目录和合成数据。
- **权限边界**：
  - 常规独立分支开发、测试、文档同步与提交可评审 PR 在任务授权内执行。
  - 主干合并、强推、生产部署、对外发布/通知、读取/导出真实业务明细、以及修改权限配置（如 `.claude/settings.local.json` 或扩大技能 `allowed-tools`）均须逐项获得用户明确授权。
- **提交与 PR**：
  - 遵循 Conventional Commits（如 `docs:`、`feat(backend):`、`refactor(agents):`），在独立分支工作，不直接提交到 `main`。
  - PR 描述包含目标、变更范围、实际验证命令与结果、未验证项、风险与回滚方式；若改动前端生产产物需注明 `static/` 同步状态。
