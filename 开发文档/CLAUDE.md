# 开发目录业务口径与技术约束

> 仓级通用指令、命令、目录导航与权限红线统一见根目录 [AGENTS.md](../AGENTS.md) 与 [CLAUDE.md](../CLAUDE.md)。
> 本文件仅保留 `开发文档/` 迭代沉淀下来的**现行有效业务口径、数据结构契约与脱敏规则**，不再堆砌一次性排障流水账；历史迭代记录请查 [PROGRESS.md](PROGRESS.md) 与 [问题记录表.md](问题记录表.md)。

## 1. 现行有效裁定（替代早期迭代口径）

以下规则为 2025-11-09 最终确认版本，覆盖早期草案（如“保单号作为前端筛选入口”“单交回退判定”“客户数标签”）：

1. **筛选入口与联动**：
   - 前端筛选入口以**业务员**为主；**保单号**仅用于后端关联与一致性校验（`GET /api/policy-mapping`），不在 UI 直接暴露。
   - 后端 `_apply_filters` 兼容传入“仅中文姓名”与“工号+姓名”两种业务员值；选择业务员后自动归一化所属团队与三级机构，冲突裁决以后端 `业务员机构团队归属.json` 映射为准，前端展示告警（如 `mismatch_count` / `conflicts`）且不做二次口径覆写。
2. **全局指标与标签**：
   - 顶部工具栏通过 `appStore.switchMetric('premium' | 'count')` 控制全局指标，子组件仅消费 `currentMetric`，不维护重复的局部切换状态。
   - UI 全局标签统一为 **“保费 / 件数”**（已废弃“客户数”称谓）。
   - 周对比图例 UI 显示中文 **“当周 / 上周 / 上上周”**；内部数据结构与计算语义保持 `D` / `D-7` / `D-14`，禁止用中文文案替换内部键名。
3. **双口径占比契约 (`POST /api/kpi-windows`)**：
   - `get_kpi_windows` 统一应用 `data_scope` 过滤，并返回 `ratios.<key>.{premium,count}.{day,last7d,last30d}`。
   - 现行认定口径（完整原始字段见 [docs/FIELD_MAPPING.md](../docs/FIELD_MAPPING.md)）：
     - **电销 (`telesales`)**：唯一依据 `终端来源 == '0110融合销售'`；`业务来源` / `客户源` 仅用于核对，不参与认定。
     - **单交 (`single_mandatory`)**：仅以 `险别组合 == '单交'` 为准（已取消回退识别逻辑）。
     - **新保 (`new_policy`)**：`是否续保` 值域为 `新保/转保/续保`，分子仅取 `新保`。
     - **商业险 (`commercial`) / 异地车 (`non_local`) / 新能源 (`new_energy`) / 过户车 (`transfer`) / 清亏业务 (`loss_business`)**：分别由 `backend/data_processor.py` 中对应掩码函数（如 `_mask_commercial`、`_mask_non_local`、`_mask_loss_business`）按 `车险新业务分类=清亏业务` 等字段计算。
   - **健壮性边界**：分母为 0 或数据缺失时统一返回 `0.0`，比例结果裁剪至 `[0, 1]`；前端 `KpiCard.vue` (`valueType: 'percent'`) 仅做格式化（`XX.X%`），不做二次重算。
4. **单位与展示布局**：
   - 保费相关指标（保费、佣金、目标差距）统一按万元整数（`valueType: 'wanInt'`）展示；件数按千分位自然数展示。
   - Dashboard 固定三大分区：**核心KPI**（仅签单保费/签单单量/签单佣金三卡）、**监控占比**、**计划达成**（默认目标差距；`plan_exists=true` 时追加保费达成率/保费缺口）。
   - 周对比趋势增长率阈值：`> +5%` 上升色、` < -5%` 下降色、其余中性色；`D-14` 行无 7 天前对比显示“无对比”或中性符号 `—`。

## 2. Pandas 向量化与代码注释契约

- **日期按天比较**：使用 `Series.dt.normalize()` 对齐到“日”再比较，避免 `Series.dt.date` 与 `NaT`/时区混用。
- **星期索引**：使用向量化 `Series.dt.dayofweek`（周一=0），避免逐行 `apply(lambda ...)`。
- **去重策略**：使用 `Series.duplicated(subset=..., keep='first'|'last')` 掩码反选（保单映射 `keep='first'`，历史合并 `keep='last'`），规避混合类型列问题。
- **参数校验**：分布类接口（如 `POST /api/staff-performance-distribution` 及三类饼图分布接口）校验 `period ∈ {day, last7d, last30d}` 与 `filters` 为 JSON 对象，非法返回 HTTP 400 与 `success: false`。
- **中文注释**：在涉及口径计算、字段掩码、数据去重、状态副作用或接口契约的关键函数处写明中文注释（用途、入参/出参、异常与边界），无需为无复杂度的简单样板函数强加冗余模板。

## 3. 数据字典与隐私合规边界

- 数据字典剖析脚本：`scripts/csv_field_profiler.py`（运行方式：`python3 scripts/csv_field_profiler.py [input_csv] [output_md]`）。
- **敏感字段章节跳过（不生成明细与章节）**：被保险人、投保人、车牌号码/车牌号/号牌号码、车架号码/车架号/VIN、发动机号码/发动机号、批单号、续保单号、行驶证车主（含行驶证持有人/行驶证所有人）。
- **细粒度屏蔽**：“客户名称”保留统计摘要，屏蔽具体文本明细穷举。
- 禁止将真实业务明细或未脱敏样本写入日志、测试快照或 PR 说明。

## 4. 文档同步边界

- 仅当接口契约、核心业务口径或目录结构发生实质变化时，同步更新受影响的规范文档（如 [docs/FIELD_MAPPING.md](../docs/FIELD_MAPPING.md)、[AGENTS.md](../AGENTS.md) 或对应技能 `SKILL.md`），不要求每次常规提交机械修改全部五份开发日志。
- 若本文件条目与 `backend/data_processor.py` / `frontend/src/` 源码存在差异，以源码实测为准并在变更中明确登记。
