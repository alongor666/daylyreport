# CLAUDE.md

本仓库的常驻 Agent 指令与开发边界统一维护在根目录 [AGENTS.md](AGENTS.md)，请直接遵循该文件，不在本文件重复抄录规则以免漂移。

## Claude Code 运行时入口

1. **仓级规范与红线**：见 [AGENTS.md](AGENTS.md)（项目结构、常用命令、编码与业务契约、验证标准、隐私与权限边界）。
2. **领域文档导航**：见 [docs/DOCS_INDEX.md](docs/DOCS_INDEX.md) 与 [docs/DEVELOPER_GUIDE.md](docs/DEVELOPER_GUIDE.md)。
3. **按需技能母本**：位于 `.claude/skills/<skill-name>/SKILL.md`（仅加载顶层活跃技能目录；`.claude/skills/_archive/` 为历史归档，不作现行规范使用）。
4. **入口缺失处理**：若文档或技能指向的文件缺失或与代码不一致，以仓库源码与实际命令输出为准，并在回报中记录差异。
5. **权限配置说明**：修改 `.claude/settings.local.json` 或扩大技能 `allowed-tools` 属于权限变更，须获得明确授权后执行。
