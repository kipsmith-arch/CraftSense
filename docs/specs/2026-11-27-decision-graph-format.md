# 决策点图格式

**状态：** accepted  
**范围：** 决策点 / 决策点图的落盘形态、渲染、与拟合边界。

样例与脚本（现行权威对照物）：

- `craft-sense/examples/decision-graph.md`
- `craft-sense/examples/fit-log.md`
- `craft-sense/scripts/render_decision_graph.py`

规程正文：`craft-sense/SKILL.md`（中文默认）/ `SKILL.en.md`。

---

## 模型

基本单元是**竹节**（YAML：`joints.<id>`）：

| 部分 | 含义 |
|------|------|
| `trigger` | 节间：触发决策的**具体已发生动作**（不含目的句） |
| `indicators` | 节上指标（含 `title`） |
| `regions` | 节上阈值区间：形式条件 + `title` |
| `actions` | 列表；每项 `when` + `title` + `next`（下一节或结束） |

没有新的 `trigger`（新一截节间）不得另开竹节。禁止决策头直接接决策头。

可读自然语言只来自 **`title`**。渲染脚本不得意译形式条件。

---

## 文件

领域技能：`references/decision-graph.md`。

固定三节：

1. `## 流程` — Mermaid（生成）
2. `## 决策点` — 表（生成）
3. `## 机器可读` — YAML（唯一权威；顶层 `entry` + `joints`）

改 YAML 后：

```text
python craft-sense/scripts/render_decision_graph.py <path>/references/decision-graph.md
python craft-sense/scripts/render_decision_graph.py --self-test
```

渲染脚本在写入前会校验其生成的 Mermaid **子集**（仅 `id["label"]` / `id((label))` / `-->` / `|"label"|`；拒绝菱形、保留字 id、标签内逗号/顿号等）。校验失败则不落盘。完整浏览器版 `mermaid.parse` 依赖 DOM，不作为仓库硬依赖。

---

## 拟合边界

| 可改 | 不可改 |
|------|--------|
| `indicators`、`regions`（含 `title`） | `trigger`、`actions[].next`、拓扑出口集合 |

落盘后必须重新渲染，再同步领域 `SKILL.md`，并追加 `references/fit-log.md`。

技能按图做判断时另写决策日志，格式见 `docs/specs/2026-11-27-decision-log-format.md`。图本身不记录某次案例选了哪条。
