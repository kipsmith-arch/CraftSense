# 决策日志格式

**状态：** accepted  
**范围：** 测评运行时决策日志放哪。记录里有哪些字段，以 `craft-sense/references/decision-log-format.md` 为准。

直接生成的技能不要求写这份日志。实验对照仍看检验集上的 `comparison.md`。

样例与校验：

- `craft-sense/examples/decision-log.jsonl`
- `craft-sense/scripts/check_decision_log.py`

---

## 放哪

```text
experiments/<任务>/results/run-XX/craftsense-build/decision-log.jsonl
experiments/<任务>/results/run-XX/craftsense-fit/decision-log.jsonl
```

不要把运行日志放进 `skills/`。技能目录在多次打分之间保持不动。

本仓库案例表的标识是 `cell_id`，写入日志的 `case_id`。终态动作的 `title` 与该任务的判定列用同一套字符串：

| 任务 | 案例表列 |
|------|----------|
| `scrna-qc` | `suggested_action` |
| `scrna-annotation` | `gold_label` |

```text
python craft-sense/scripts/check_decision_log.py <日志.jsonl> --graph <领域技能>/references/decision-graph.md
python craft-sense/scripts/check_decision_log.py --self-test
```
