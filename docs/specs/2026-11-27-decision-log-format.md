# 决策日志格式

**状态：** accepted  
**范围：** CraftSense 构建出的领域技能，在运行中每走过一个决策点留下的记录。用来对照案例、看指标取值、决定下一轮改区间还是改指标。

直接生成的技能不要求写这份日志。实验里和它们比高下，仍看检验集上的 `comparison.md`。

样例与校验：

- `craft-sense/examples/decision-log.jsonl`
- `craft-sense/scripts/check_decision_log.py`

规程正文：`craft-sense/SKILL.md`（中文默认）/ `SKILL.en.md`。决策点图本身见 `docs/specs/2026-11-27-decision-graph-format.md`。

---

## 何时记一条

领域技能走到一个决策点（一张图上的一节竹节）并做完判断，就追加一条。普通步骤不记。

一次案例可以有多条，按走过的竹节顺序编号。主循环继续时只带着选中的动作；材料和推敲过程不进入日志。

---

## 文件

UTF-8，JSONL：每行一个 JSON 对象，中间不留空行。追加写入，不把多条排成漂亮的多行 JSON。

路径由调用方传入。未传入时写工作目录下的 `decision-log.jsonl`。

不要把运行日志放进领域技能的 `references/`。测评时：

```text
experiments/<任务>/results/run-XX/craftsense-build/decision-log.jsonl
experiments/<任务>/results/run-XX/craftsense-fit/decision-log.jsonl
```

一次运行一个新文件。同一文件里，同一个 `case_id` 只走一遍。技能目录在多次打分之间保持不动。

案例标识由调用方传入，写入 `case_id`。本仓库测评用案例表的 `cell_id`。试跑没有案例表时，用读者能认出的短标签，例如 `trial-1`。文件可以为空，表示这次没有走到决策点；案例已经跑过却得到空文件，就是没按规程记。

金标留在案例表里。日志不写金标，不贴矩阵，不贴推理全文。`reason` 与每条 `evidence` 各不超过 400 字。

---

## 一条记录

顶层只许下列键，且每条都要出现。`title` 与图中对应字段逐字相同。`when` / `next` 与图中该动作相同（`next` 没有下一节时为 `null`）。

| 键 | 内容 |
|----|------|
| `schema` | 固定为 `craftsense.decision-log/v1` |
| `case_id` | 调用方给的案例标识，非空字符串 |
| `seq` | 该 `case_id` 在本文件中从 1 连续递增 |
| `terminal` | 该案例最后一条为 `true`，前面的为 `false` |
| `judge` | `subagent` 或 `main` |
| `joint_id` | 当前竹节 id |
| `trigger` | `{id, title}` |
| `decision` | `{id, title}` |
| `indicators` | 该竹节的全部指标键。值是标量；这次没读到则写 `null`。图上 `null: true` 的指标，`null` 是一种合法观测；其余指标出现 `null` 表示没读到，不当成区间条件里的空值 |
| `region` | 落入的 `{id, title}`。没有任何区间套住时为 `null` |
| `options` | 该竹节全部动作，顺序与图一致。每项 `{when, title, next}` |
| `chosen` | 选中的 `{when, title, next}`。没有落入区间时为 `null` |
| `reason` | 一两句结论 |
| `evidence` | 短摘录字符串数组，可以为 `[]` |

没有落入任何区间时：`region` 与 `chosen` 都是 `null`，`terminal` 为 `true`，`reason` 写明卡在哪个指标。不要自造图上没有的动作。

`chosen.next` 指向下一节时，下一条的 `joint_id` 就是这个 id，且 `terminal` 为 `false`。`chosen.next` 为 `null` 时，这条就是该案例的最后一条。

有案例表判定列时，终态动作的 `title` 与该列使用同一套字符串，方便直接对照：

| 任务 | 案例表列 |
|------|----------|
| `scrna-qc` | `suggested_action` |
| `scrna-annotation` | `gold_label` |

没有判定列的技能（例如带伞样例）用图里原有的动作 `title`。

---

## 生成的技能

构建领域技能时，把「决策日志」写进它的 `SKILL.md`：到决策点就按上表追加一行，并写明日志路径从调用方来。字段清单内嵌在技能正文里，运行时不依赖本规格文件。

子 agent 能开时，由它填这条记录；主循环只追加这一行并带着 `chosen` 继续。开不了时，`judge` 写 `main`，字段相同。

---

## 用来优化

把 `case_id` 对上案例表。用 `terminal: true` 那条的 `chosen.title` 比判定列。

| 日志里看到的 | 下一步 |
|--------------|--------|
| 同一个 `joint_id` + `region.id` 反复对不上判定列 | 改该区间的形式条件与 `title` |
| 对不上的案例里，某个指标挤在分界两侧 | 收紧、放宽、拆开或更换指标 |
| 图上有的指标整列都是 `null` | 先让技能真正读到它，再谈改区间 |
| `region` 为 `null`，或判定列的字符串不在该竹节任何 `options[].title` 里 | 补区间或补出口。这一类改动要动 `trigger` 或 `actions[].next` |

校验脚本不重算区间表达式。它只核对记录的形状，以及（给出决策点图时）这些 id、标题、动作是否来自这张图。

```text
python craft-sense/scripts/check_decision_log.py <日志.jsonl> --graph <领域技能>/references/decision-graph.md
python craft-sense/scripts/check_decision_log.py --self-test
```
