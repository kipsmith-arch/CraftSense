# 实验测评目录

本目录存放测评任务：构建材料、固定三份技能、多次运行结果。  
矩阵与案例在 `datasets/`；各任务教程/论文在 `<任务>/materials.md`。

设计依据：`docs/specs/2026-11-26-directory-layout-design.md`。

## 布局

```text
experiments/
├── README.md                 # 本说明
└── <任务短名>/               # 例：scrna-qc
    ├── materials.md          # 本任务构建材料（教程/论文链接）
    ├── summary.md            # 跨次结果汇总
    ├── skills/               # 三份技能（任务内固定一套）
    │   ├── craftsense-build/ # 生成后含 SKILL.md（及 references/ 等）
    │   ├── craftsense-fit/
    │   └── skill-creator/
    └── results/              # 运行结果（与技能分开；有跑分再建 run-XX）
        ├── run-01/
        │   ├── comparison.md
        │   ├── craftsense-build/decision-log.jsonl
        │   └── craftsense-fit/decision-log.jsonl
        └── run-02/
```

## 约定（必守）

1. **三份技能一张表**：`craftsense-build`（只构建）、`craftsense-fit`（构建后再拟合）、`skill-creator`（同任务同材料）。  
2. **拟合只用** `datasets/splits/.../calib.h5ad` + `datasets/cases/<任务>/calib/`；**打分只用** `holdout` 矩阵 + `cases/<任务>/holdout/`。禁止用全量 `verified/` 调参。  
3. **技能与结果分开放**：多次实验只新增 `results/run-XX/`，不复制、不改动 `skills/`（除非故意重做生成）。  
4. 单次 `results/run-XX/comparison.md` 可作观察；对外声称「更靠谱 / 更优」看任务级 `summary.md`（建议至少 3 次结果跑）。  
5. **打分怎么算「对」**：按该任务的参考材料与金标/停准自定，写在本任务目录（例如 `rubric.md` 或 `summary.md` 开头），**不要**指望仓库里有一份全局打分表。  
6. 不把大矩阵拷进本目录；数据路径写在 `summary.md` / `materials.md` / 各次 `comparison.md`。没有 `SKILL.md` 即表示该技能尚未生成。  
7. **CraftSense 的运行轨迹**：`craftsense-build` 与 `craftsense-fit` 把决策日志写到 `results/run-XX/<臂>/decision-log.jsonl`（格式见 `craft-sense/references/decision-log-format.md`）。`skill-creator` 不要求这份日志。打分仍写同一次运行的 `comparison.md`。日志不放进 `skills/`。

## 怎么开一场任务

1. 在 `datasets/` 准备好矩阵与该任务的 calib/holdout。  
2. 新建或沿用 `<任务>/`（含 `materials.md`、`summary.md`、`skills/`、`results/`）。  
3. 阶段 A：生成三份技能写入 `skills/`（写出 `SKILL.md` 等）。  
4. 阶段 B：多次在 holdout 上打分，每次一个 `results/run-XX/`。  
5. 写 `summary.md`。

现成任务：`scrna-qc/`、`scrna-annotation/`。

## 本地 Agent 工作区

`experiments/.agents/` 供本机分别挂载 / 调用 CraftSense 与 skill-creator（及其中间产物），**已加入 `.gitignore`，不入库**。测评用的定稿三份技能仍落在各任务的 `skills/` 下。
