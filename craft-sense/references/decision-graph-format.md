# 决策点图格式

决策点图写在领域技能的 `references/decision-graph.md`。它记录流程里的岔路：触发已经发生，仍有多种合理下一步，按指标落入的区间选一个动作。

---

## 竹节

基本单元是**竹节**（YAML 里 `joints` 下的一项）。

| 部分 | 含义 |
|------|------|
| `trigger` | 节间：把流程长到这一节的**具体已发生动作**。不写「要去干什么」这种目的句 |
| `indicators` | 节上指标 |
| `regions` | 节上区间：形式条件 + `title` |
| `actions` | 候选动作。每项 `when` + `title` + `next`（下一节竹节 id，或 `null` 结束） |

没有新的 `trigger`，就不要另开一节，合并进同一决策点。禁止决策头直接接决策头，中间必须有新的触发。

人读的字只来自各字段的 `title`（指标、区间、动作、触发、决策名都要有）。形式条件写在 `regions` / `when` 里。渲染不得把表达式改写成另一句散文。

---

## 文件

三节，顺序固定：

1. `## 流程` — Mermaid。脚本生成，不要手改。
2. `## 决策点` — 表。脚本生成，不要手改。
3. `## 机器可读` — 唯一权威：一个 `yaml` 围栏。只改这里。

顶层是 `entry`（入口竹节 id）和 `joints`。`entry` 必须是 `joints` 里的一项。每节竹节都有 `trigger`、`decision`、`indicators`、`regions`、`actions`。

```yaml
entry: joint_id
joints:
  joint_id:
    trigger:
      id: something_happened
      title: 已经发生的具体动作
    decision:
      id: which_way
      title: 这一岔在决定什么
    indicators:
      p_rain:
        type: float
        null: true
        title: 降雨概率（0 到 1；读不到则为空）
      time_aligned:
        type: bool
        title: 预报是否对上行程时段
      qual_desc:
        type: enum
        values: [none, weak, strong]
        title: 定性描述（无 / 弱 / 强）
    regions:
      R_ok:
        title: 定量可用
        all:
          - p_rain != null
          - time_aligned == true
      R_bad:
        title: 不可用
        not_any: [R_ok]
    actions:
      - when: R_ok
        title: 按定量预报继续
        next: joint_next
      - when: R_bad
        title: 走退路
        next: null
```

`type` 用 `float`、`bool` 或 `enum`。`enum` 要写 `values`。`null: true` 表示这个指标可以没有读数。

`regions` 用 `all`（条件都成立）或 `not_any`（列出的区间都不成立）。`actions[].when` 可以是区间 id，也可以是一组条件（例如 `all`）。`next` 是另一节竹节的 id，或 `null`。

`trigger`、`decision`、每个指标、每个区间、每个动作都要有 `title`。缺了，渲染应失败。

改完机器 YAML 后，用渲染脚本重写前两节。脚本只接受它自己能画出的 Mermaid：`id["label"]`、`id((label))`、`-->`、`|"label"|`。菱形、保留字 id（如 `end`）、标签里的逗号、顿号、引号、括号，都会让写入失败。不要手改前两节来绕过这个校验。

图和技能正文对不上时，改错的那一份。

---

## 改哪些字段

改判据时只改 `indicators` 与 `regions`（含对应 `title`）。改完重新渲染，再同步技能正文里的判断说明与例子。

`trigger` 与 `actions[].next` 不动。要改出口或跳转，就重画竹节，不要在原图上补一条捷径。
