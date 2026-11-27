# 拟合日志（样例）

路径约定：领域技能目录下 `references/fit-log.md`。本文件是 CraftSense 自带样例。

与现行决策点图一致：拟合**只改**机器 YAML 里某节竹节的 **`indicators` / `regions`**（含 `title`）。  
改完必须：`render_decision_graph.py` → 同步领域 `SKILL.md` → 本日志追加一轮。  
**不要**在拟合轮记录或实施对 `trigger`、`actions[].next`、动作集合的改动（那是构建/怎么改）。

```markdown
# 拟合日志

## 元信息
- 开始时间 / 关联材料 / 决策点图路径（`references/decision-graph.md`）
- 用户确认的停准：…
- 数据概要：用户给了什么（路径/形态），有无金标（描述即可，不强迫固定格式）

## 第 N 轮
- 改动类别：`regions` | `indicators`（每轮仅一类）
- 涉及竹节：`joint_…`（可多节，但改动类别仍只能一类）
- 自检摘要：通过/存疑/冲突（计数或列举；写明卡在哪个 `region` / `indicator`）
- 改动：
  - 路径用机器键，例如 `joint_carry_quant.regions.R_high` 或 `joint_forecast.indicators.p_rain`
  - 写清形式条件怎么变；若 `title` 一并改了，单独写一句
- 材料未写 / 由数据推断：…（若无则写「无」）
- 依据案例：…（标识或短摘录）
- 同步：
  - decision-graph.md 机器 YAML
  - 已运行 `scripts/render_decision_graph.py`（流程/决策点已重生）
  - SKILL.md：…（何处）
- 是否继续：未达停准 / 已达停准 / 无实质改善故停
```

## 示例：第 1 轮

- 改动类别：`regions`
- 涉及竹节：`joint_carry_quant`
- 自检摘要：冲突 2（落入 `R_mid` 且 `bag_full` 时仍被映射到「不带伞出门」，与金标不符）
- 改动：
  - `joint_carry_quant.regions.R_high`：包满时带伞线 `0.50` → `0.45`
  - 同步 `R_high.title`（文案中的 0.50 改为 0.45）
- 材料未写 / 由数据推断：无
- 依据案例：case-03、case-07
- 同步：
  - decision-graph.md 机器 YAML
  - 已运行 `render_decision_graph.py`
  - SKILL.md「判断怎么写」示例中的概率
- 是否继续：未达停准
