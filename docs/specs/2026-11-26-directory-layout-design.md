# 项目目录结构

**状态：** accepted  
**范围：** 根目录职责、说明放哪、实验测评怎么摆（含重复跑与校准/检验集）。

本文描述**当前约定**。怎么用某个目录，以该目录 `README.md` 为准；本文只定「为何这样摆、硬约束是什么」。

---

## 1. 原则

1. **目录名负责导航** — 打开仓库就能猜每个顶层文件夹干什么。  
2. **说明跟目录走** — 用法写在该目录的 `README.md`；`docs/` 留规格与计划。  
3. **测评回答固定问题** — 输入在 `datasets/`，材料与产出在 `experiments/`。

---

## 2. 实验测评

### 2.1 比什么

同一任务、同一材料，并排三份技能：

| 版本名 | 含义 |
|--------|------|
| `craftsense-build` | CraftSense **只构建**，未拟合 |
| `craftsense-fit` | CraftSense 构建后 **再拟合** |
| `skill-creator` | **skill-creator** 用同一任务与材料生成 |

从对照表读两问：

- **拟合靠不靠谱：** 构建稿 → 拟合稿（在**检验集**上是否更贴金标/停准）。  
- **是否优于 skill-creator：** 两份 CraftSense 相对 skill-creator（同在**检验集**上）。

### 2.2 校准集与检验集

| 集合 | 用途 | 谁可以看 |
|------|------|----------|
| **校准集** `calib` | 仅供 `craftsense-fit` 做拟合（调观测指标/阈值） | 拟合过程可读；**打分对照时不用** |
| **检验集** `holdout` | 三份技能并排打分、写 `comparison.md` | 三个版本都只在此集上比；拟合**不得**用其调参 |

- 两集划分事先锁定，写入 `datasets/`；对照表注明用的是 holdout。  
- `craftsense-build` 与 `skill-creator` 生成时也不要把 holdout 当「改技能」的材料。  
- 矩阵级「拟合用子集 / 检验用子集」同样在 `datasets/` 分开，规则同上。

### 2.3 技能固定，结果可重复测

**三份技能每个任务只生成一套，多次实验不换技能。**

- 构建 → 拟合 → skill-creator 各做一次，产物放进该任务的 `skills/`。  
- 之后多次实验：始终加载**同一套**三份技能，在 **holdout** 上打分；变的是运行结果，不是技能正文。  
- **技能目录与结果目录分开**；不要每个 `run` 里再拷一份技能。  
- 若故意重做生成（换材料、换模型、推翻旧稿），才替换 `skills/`，并在任务 `summary.md` 记一笔原因。

多次跑 holdout 时过程可能有波动，**同技能多次结果不必字面相同**；用 `results/run-XX` 分别记下，任务级 `summary.md` 看稳不稳。对外声称看汇总（或写明「仅单次」）。建议至少 N≥3（N 写在 `summary.md`）。

### 2.4 怎么跑

**阶段 A — 出技能（每个任务通常一次）**

1. 定任务与材料（`experiments/<任务>/materials.md`）；在 `datasets/` 锁定 **calib** 与 **holdout**。  
2. CraftSense **构建** → `skills/craftsense-build/`（写出 `SKILL.md` 等）。  
3. 仅用 **calib** **拟合** → `skills/craftsense-fit/`（fit-log 写明只用校准集）。  
4. **skill-creator** 同任务同材料 → `skills/skill-creator/`。

**阶段 B — 跑结果（可多次，技能不变）**

5. 开 `results/run-XX/`。  
6. 加载 `skills/` 下同一套三份技能，只在 **holdout** 上三列打分 → 本 run 的 `comparison.md`。CraftSense 两臂同时把决策日志写到 `results/run-XX/<臂>/decision-log.jsonl`。  
7. 重复 5–6 共 N 次 → 写任务级 `summary.md`。

未出 holdout 对照（且无跨次汇总就声称稳定结论），不得说「更靠谱」或「更优」。

---

## 3. 说明放哪

| 放哪 | 写什么 | 不写什么 |
|------|--------|----------|
| 根 `readme.md` / `readme.en.md` | 产品简介、加载方式、根目录一览、分支同步（中/英） | 长资源表、某次测评 |
| 子目录 `README.md` | 本目录职责、布局、脚本/开跑约定 | 设计决策史 |
| `experiments/<任务>/materials.md` | 该任务构建用教程/论文 | 矩阵与案例正文 |
| `docs/specs/`、`docs/plans/` | 规格与实施计划 | 使用手册、数据正文、跑分 |
| `craft-sense/examples/` | 决策点图、拟合日志、决策日志样例 | 真实测评结果 |

谁找什么：加载元技能 → 根 readme / `craft-sense/`；数据与 calib/holdout → `datasets/`；任务构建材料 → `experiments/<任务>/materials.md`；测评三份技能 → `experiments/<任务>/skills/`；某次打分 → `results/run-XX/`；跨次结论 → `summary.md`；设计为何 → `docs/`。

---

## 4. 根树

```text
craftsense/
├── readme.md                      # 中文默认
├── readme.en.md
├── craft-sense/
├── datasets/                      # 测评输入（数据不入库）
│   ├── README.md
│   ├── manifest.json
│   ├── *.py
│   ├── raw/
│   ├── verified/                  # 核查通过的全量矩阵
│   ├── splits/<数据 id>/          # calib.h5ad · holdout.h5ad
│   └── cases/                     # 按任务划分的案例
│       └── <任务短名>/
│           ├── calib/
│           └── holdout/
├── experiments/                   # 测评：材料 + 技能 + 结果
│   ├── README.md
│   └── <任务短名>/                # 按任务，不按日期
│       ├── materials.md
│       ├── summary.md
│       ├── skills/
│       │   ├── craftsense-build/
│       │   ├── craftsense-fit/
│       │   └── skill-creator/
│       └── results/
│           └── run-XX/
│               ├── comparison.md
│               ├── craftsense-build/decision-log.jsonl
│               └── craftsense-fit/decision-log.jsonl
├── docs/
│   ├── specs/
│   └── plans/
└── figures/
```

| 路径 | 一句话 |
|------|--------|
| `craft-sense/` | 对外加载的 CraftSense 正文；`examples/` 为图、拟合日志与决策日志样例 |
| `datasets/` | 矩阵 + 按任务的 calib/holdout 案例 |
| `experiments/` | 按任务：材料、`skills/` 一套三份、`results/` 多次打分 |
| `docs/` | 规格与计划 |
| `figures/` | 本地设计图（不入库） |
| 根 `readme.md` / `readme.en.md` | 门面 + 目录地图（中/英） |

### `datasets/cases/`

```text
datasets/cases/scrna-qc/
├── calib/          # 拟合专用
└── holdout/        # 打分专用
```

- 必须能分清校准与检验。  
- README / manifest 写明各任务两集路径与划分规则（随机种子、分层方式等）。  
- 大表不入库；目录与说明可入库。

### `experiments/<任务>/`

```text
experiments/scrna-qc/
├── materials.md
├── summary.md
├── skills/
│   ├── craftsense-build/          # 未生成则无 SKILL.md
│   │   ├── SKILL.md
│   │   └── references/decision-graph.md
│   ├── craftsense-fit/            # 拟合只用 calib
│   │   ├── SKILL.md
│   │   └── references/
│   │       ├── decision-graph.md
│   │       └── fit-log.md
│   └── skill-creator/
│       └── SKILL.md
└── results/                       # 有跑分再建 run
    └── run-XX/
        ├── comparison.md          # 仅 holdout；可写模型等元信息
        ├── craftsense-build/
        │   └── decision-log.jsonl
        └── craftsense-fit/
            └── decision-log.jsonl
```

| 东西 | 放哪 |
|------|------|
| 构建材料 | 任务级 `materials.md` |
| 三份技能正文 | `skills/<方法>/`（以 `SKILL.md` 为准） |
| 拟合过程 | `craftsense-fit/references/fit-log.md`；重做原因写任务 `summary.md` |
| 单次打分结果 | `results/run-XX/comparison.md`（**只基于 holdout**） |
| CraftSense 运行轨迹 | `results/run-XX/craftsense-build/decision-log.jsonl` 与 `craftsense-fit/` 下同名文件。格式见 `craft-sense/references/decision-log-format.md`。`skill-creator` 不写这份日志 |
| 跨次是否站得住 | 任务级 `summary.md` |
| 校准/检验案例 | `datasets/cases/<任务>/`；experiments 只写路径 |

其它：

- 任务目录、run 编号用稳定短名；**目录名不加日期**。  
- 常规多次实验**只新增 `results/run-XX`**，不复制、不改动 `skills/`。  
- 不复制大矩阵进 `experiments/`。  
- 轻量 Markdown 可入库；大产物与原始日志默认不入库。

---

## 5. 硬约束

- `main` 只公开：`craft-sense/` + 根 `readme.md` / `readme.en.md`。  
- 矩阵/案例数据永不入库。  
- 不引入新顶层品牌路径。
