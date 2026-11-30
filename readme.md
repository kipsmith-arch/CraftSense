# CraftSense

把领域流程里的**判断结构**写成可复用技能：先整理决策点图，再写出 `SKILL.md`。得到的是「手感」，不只是说明书。

英文说明见 `readme.en.md`。

## 目录

| 路径 | 说明 |
|------|------|
| `craft-sense/` | 可发布技能正文（`SKILL.md` 中文默认，`SKILL.en.md` 英文） |
| `datasets/` | 测评输入：数据与 calib/holdout 案例（数据不入库） |
| `experiments/` | 测评：材料、每任务固定三份技能、多次运行结果 |
| `docs/` | 规格与计划（`dev`） |
| `figures/` | 本地设计图（不入库） |
| `readme.md` / `readme.en.md` | 本说明（中 / 英） |

## 分支

- **`main`**：对外技能 + readme（`craft-sense/`、`readme.md`、`readme.en.md`）
- **`dev`**：设计、计划、datasets 目录说明、experiments

## 从 `dev` 同步到 `main`

不要整支合并。只同步技能与 readme：

```powershell
git checkout main
git checkout dev -- craft-sense/ readme.md readme.en.md
git status
git commit -m "Sync craft-sense and readme from dev"
```

## 用法

把 Agent Skills 指到 `craft-sense` 目录，按工作语言加载：`SKILL.md`（中文默认）或 `SKILL.en.md`。

## 文档与测评（在 `dev`）

- 目录布局：`docs/specs/2026-11-26-directory-layout-design.md`
- 决策点图格式：`craft-sense/references/decision-graph-format.md`
- 决策日志格式：`craft-sense/references/decision-log-format.md`
- 决策点图 / 拟合日志 / 决策日志样例：`craft-sense/examples/`
- 数据目录说明：`datasets/README.md`
- 实验测评：`experiments/README.md`
