# 决策日志格式

领域技能每走过一个决策点，追加一条记录。用来事后看选了哪条、指标取了什么值、该改区间还是改指标，还是要补出口。

普通步骤不记。一次案例可以有多条，按走过的竹节顺序编号。主循环继续时只带着选中的动作。材料和推敲过程不进入日志。

---

## 文件

UTF-8，JSONL：每行一个 JSON 对象，中间不留空行。追加写入。

路径由调用方传入。未传入时写工作目录下的 `decision-log.jsonl`。这是运行记录，不要写进 `references/`。

一次运行一个新文件。同一文件里，同一个 `case_id` 只走一遍。

`case_id` 由调用方传入，非空字符串。没有案例表时，用读者能认出的短标签，例如 `trial-1`。文件可以为空，表示这次没有走到决策点。案例已经跑过却得到空文件，就是没按本格式记。

金标留在案例表里。日志不写金标，不贴矩阵，不贴推理全文。`reason` 与每条 `evidence` 各不超过 400 字。

---

## 一条记录

顶层只许下列键，且每条都要出现。`title` 与决策点图里对应字段逐字相同。`when` / `next` 与图中该动作相同（`next` 没有下一节时为 `null`）。

| 键 | 内容 |
|----|------|
| `schema` | 固定为 `craftsense.decision-log/v1` |
| `case_id` | 调用方给的案例标识 |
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

能另开 subagent 时，由它填这条记录，主循环只追加这一行。开不了时，`judge` 写 `main`，字段相同。

有案例表判定列时，终态动作的 `title` 与该列使用同一套字符串。没有判定列时，用图里原有的动作 `title`。

---

## 用来改图

把 `case_id` 对上案例表。用 `terminal: true` 那条的 `chosen.title` 比判定列。

| 日志里看到的 | 下一步 |
|--------------|--------|
| 同一个 `joint_id` + `region.id` 反复对不上判定列 | 改该区间的形式条件与 `title` |
| 对不上的案例里，某个指标挤在分界两侧 | 收紧、放宽、拆开或更换指标 |
| 图上有的指标整列都是 `null` | 先让技能真正读到它，再谈改区间 |
| `region` 为 `null`，或判定列的字符串不在该竹节任何 `options[].title` 里 | 补区间或补出口。这一类改动要动 `trigger` 或 `actions[].next` |

---

## 样例

下面两行是同一案例走完两节竹节。第一行的 `chosen.next` 等于第二行的 `joint_id`。

```jsonl
{"schema":"craftsense.decision-log/v1","case_id":"trial-umbrella","seq":1,"terminal":false,"judge":"subagent","joint_id":"joint_forecast","trigger":{"id":"forecast_opened","title":"打开天气应用并看到今天下午的预报"},"decision":{"id":"forecast_usability","title":"这份预报能不能用、属于哪一类"},"indicators":{"p_rain":0.4,"time_aligned":true,"expired":false,"qual_desc":"none"},"region":{"id":"R_quant","title":"定量可用：有降雨概率，时段对齐且未过期"},"options":[{"when":"R_quant","title":"按定量预报继续","next":"joint_carry_quant"},{"when":"R_qual","title":"按定性描述继续","next":"joint_carry_qual"},{"when":"R_unusable","title":"走预报不可用的退路","next":"joint_fallback"}],"chosen":{"when":"R_quant","title":"按定量预报继续","next":"joint_carry_quant"},"reason":"降雨概率读得到，时段对上且未过期。","evidence":["预报页：今天下午降雨概率 0.4"]}
{"schema":"craftsense.decision-log/v1","case_id":"trial-umbrella","seq":2,"terminal":true,"judge":"subagent","joint_id":"joint_carry_quant","trigger":{"id":"trip_context_checked","title":"核对在外时长、包是否偏满、路上是否好买伞"},"decision":{"id":"carry_by_probability","title":"按降雨概率决定怎么携带"},"indicators":{"p_rain":0.4,"hours_out":3,"bag_full":true,"shop_on_way":false},"region":{"id":"R_mid","title":"中等风险：未达高风险，但概率至少 0.20"},"options":[{"when":"R_high","title":"带伞出门","next":null},{"when":{"all":["R_mid","shop_on_way == true"]},"title":"先不带，路过再买","next":null},{"when":{"all":["R_mid","shop_on_way == false"]},"title":"不带伞出门","next":null},{"when":"R_low","title":"不带伞出门","next":null}],"chosen":{"when":{"all":["R_mid","shop_on_way == false"]},"title":"不带伞出门","next":null},"reason":"概率 0.4 未到包满时的带伞线，但已不低于 0.20，路上不方便买伞。","evidence":["在外 3 小时","包偏满","路上不方便买伞"]}
```
