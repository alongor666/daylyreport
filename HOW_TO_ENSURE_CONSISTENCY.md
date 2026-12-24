# 如何确保多终端与多 Agent 实例的协作一致性

> 本文档说明跨终端、跨分支及多 Agent（Codex / Antigravity / Claude Code）协作时如何保持规范与代码一致。

---

## 1. 唯一真相源与生效链

本仓库通过分层入口避免多份文档漂移：

1. **[AGENTS.md](AGENTS.md)**（仓级常驻唯一真相源）：定义项目结构、命令与端口事实、编码与视觉契约、验证标准、隐私与权限边界，以及按需路由表。
2. **[CLAUDE.md](CLAUDE.md)**（Claude Code 根目录入口）：直接指向 `AGENTS.md` 与 `.claude/skills/`，不重复抄录规则。
3. **[开发文档/CLAUDE.md](开发文档/CLAUDE.md)**（业务口径与脱敏约束）：沉淀现行有效的车险业务口径与脱敏规则。
4. **领域文档与按需技能**：[docs/DOCS_INDEX.md](docs/DOCS_INDEX.md) 与 `.claude/skills/<skill-name>/SKILL.md` 按任务需要加载。

**冲突裁决原则**：**仓库源码与实测命令输出高于任何历史文档**。若代码正确而文档落后，更新文档；若代码偏离现行契约，修正代码并附验证记录。

---

## 2. 多终端与分支协作流程

### 在新终端或新工作树开工前

```bash
# 1. 核对当前目录、分支与远端基线
pwd
git status -sb
git remote -v
git fetch origin

# 2. 基于最新 origin/main 创建独立工作分支（勿直接在 main 开发或强推）
git checkout -b <type>/<short-topic> origin/main
```

### 验证规范与链接一致性

不依赖人工背诵问答测验，直接运行自动化一致性校验与隔离测试：

```bash
python3 scripts/audit_agent_instructions.py
python3 -m unittest discover -s tests -v
```

### 同步规则与代码变更

- 修改接口、端口、字段口径或目录结构时，同步更新 `AGENTS.md` 及受影响的 `docs/` / `.claude/skills/` 文件。
- 避免将真实业务 CSV、映射 JSON、`.env` 或运行日志加入提交（当前 `.gitignore` 仅忽略 `*.xlsx`，提交前请用 `git status` 逐项确认）。
- 推送前先在独立分支完成对应范围验证，并通过 PR 评审后再合并到 `main`。

---

## 3. 常见漂移与处理

| 现象 | 排查方式 | 处理方式 |
|---|---|---|
| 文档或技能引用了不存在的文件/旧路径 | 运行 `python3 scripts/audit_agent_instructions.py` | 修正路径或回退至真实源码路径并报告差异 |
| 端口或 API 路径与实际运行不符 | 核对 `backend/api_server.py`、`frontend/vite.config.js`、`frontend/.env.example` | 以源码配置（默认后端 `5001`、前端 `3000`、`GET /api/health`）为准并更新文档 |
| 不同会话规则理解不一致 | 对比 `git diff origin/main -- AGENTS.md CLAUDE.md` | 拉取最新基线并在 PR 中统一修订真相源 |

---

## 4. 快速链接

- **仓级规范**: [AGENTS.md](AGENTS.md) / [CLAUDE.md](CLAUDE.md)
- **文档总导航**: [docs/DOCS_INDEX.md](docs/DOCS_INDEX.md)
- **开发指南**: [docs/DEVELOPER_GUIDE.md](docs/DEVELOPER_GUIDE.md)
- **设计指南**: [docs/DESIGN_GUIDE.md](docs/DESIGN_GUIDE.md)
- **架构设计**: [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)
- **变更日志**: [CHANGELOG.md](CHANGELOG.md)
