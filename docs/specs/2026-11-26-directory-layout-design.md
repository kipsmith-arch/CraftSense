# 项目目录结构设计（共置说明 · 一眼可读）

**日期：** 2026-11-26  
**状态：** 已认可  

**范围：** 根目录职责、说明放哪、实验测评怎么摆（含重复跑与校准/检验集）。本轮只定设计，不搬家。

---

## 1. 要解决什么

- 根目录不能一眼看懂；`data/` 与 `datasets/` 撞名。
- 说明分散：`docs/resources/` 与各处 README 叠床架屋。
- 实验测评没有位置；对照是**三份技能一张表**；技能与运行结果要分开放；拟合有效性用未见过的 holdout 检验；多次实验默认不换技能。

## 2. 三条原则

1. **目录名负责导航** — 打开仓库就能猜每个顶层文件夹干什么。  
2. **说明跟目录走（方案 B）** — 怎么用某个目录，写在该目录的 `README.md`；`docs/` 只留「为何这样设计」的规格与计划。  
3. **测评回答固定问题** — 见下一节；输入在 `datasets/`，输出在 `experiments/`。

## 3. 实验测评（核心）

### 3.1 比什么

同一任务、同一材料，并排三份技能：

| 版本名 | 含义 |
|--------|------|
| `craftsense-build` | CraftSense **只构建**，未拟合 |
| `craftsense-fit` | CraftSense 构建后 **再拟合** |
| `skill-creator` | **skill-creator** 用同一任务与材料生成 |

从对照表读两问：

- **拟合靠不靠谱：** 构建稿 → 拟合稿（在**检验集**上是否更贴金标/停准）。  
- **是否优于 skill-creator：** 两份 CraftSense 相对 skill-creator（同在**检验集**上）。

### 3.2 校准集与检验集（锁定）

拟合若只在「训练过的案例」上好看，说明不了有效。

| 集合 | 用途 | 谁可以看 |
|------|------|----------|
| **校准集** `calib` | 仅供 `craftsense-fit` 做拟合（调观测指标/阈值） | 拟合过程可读；**打分对照时不用** |
| **检验集** `holdout` | 三份技能并排打分、写 `comparison.md` | 三个版本都只在此集上比；拟合**不得**用其调参 |

要求：

- 两集划分事先锁定，写入 `datasets/`；对照表注明用的是 holdout。  
- `craftsense-build` 与 `skill-creator` 生成时也不要把 holdout 当「改技能」的材料（可声明未见 holdout 标签）。  
- 矩阵级数据若需「拟合用子集 / 检验用子集」，同样在 `datasets/` 按任务分开指针，规则同上。

### 3.3 技能固定，结果可重复测（锁定）

**三份技能每个任务只生成一套，多次实验不换技能。**

- 构建 → 拟合 → skill-creator 各做一次，产物放进该任务的 `skills/`。  
- 之后的多次实验：始终加载**同一套**三份技能，在 **holdout** 上打分；变的是运行结果，不是技能正文。  
- 因此：**技能目录与结果目录分开**；不要每个 `run` 里再拷一份技能。  
- 若故意重做生成（换材料、换模型、推翻旧稿），才替换 `skills/`，并在技能侧 `notes.md` 写明原因；这不是「常规多次实验」。

多次跑 holdout 时，判断过程仍可能有波动，**同技能多次结果不必字面相同**；用 `results/run-XX` 分别记下，任务级 `summary.md` 看稳不稳。单次可作观察；对外声称看汇总（或写明「仅单次」）。建议至少 N≥3 次结果跑（N 写在 `summary.md`）。

### 3.4 怎么跑（规程级）

**阶段 A — 出技能（每个任务通常一次）**

1. 定任务与材料；在 `datasets/` 锁定 **calib** 与 **holdout**。  
2. CraftSense **构建** → `skills/craftsense-build/`。  
3. 仅用 **calib** **拟合** → `skills/craftsense-fit/`（fit-log 写明只用校准集）。  
4. **skill-creator** 同任务同材料 → `skills/skill-creator/`。

**阶段 B — 跑结果（可多次，技能不变）**

5. 开 `results/run-XX/`。  
6. 加载 `skills/` 下同一套三份技能，只在 **holdout** 上三列打分 → 本 run 的 `comparison.md`（可附逐案明细）。  
7. 重复 5–6 共 N 次 → 写任务级 `summary.md`。

未出 holdout 对照（且无跨次汇总就声称稳定结论），不得说「更靠谱」或「更优」。

---

## 4. 说明放哪

| 放哪 | 写什么 | 不写什么 |
|------|--------|----------|
| 根 `readme.md` | 产品简介、加载方式、**根目录一览**、分支同步 | 长资源表、某次测评 |
| 子目录 `README.md` | 本目录职责、布局、脚本/开跑约定 | 设计决策史 |
| `docs/specs/`、`docs/plans/` | 规格与实施计划 | 使用手册、数据正文、跑分 |
| `docs/fixtures/` | 规程**示例**夹具 | 真实测评结果 |
| ~~`docs/resources/`~~ | **取消**；材料说明并入 `datasets/README.md` | — |

谁找什么：加载元技能 → 根 readme / `craft-sense/`；数据与 calib/holdout → `datasets/`；测评三份技能 → `experiments/<任务>/skills/`；某次打分 → `experiments/<任务>/results/run-XX/`；跨次结论 → `summary.md`；设计为何 → `docs/`。

---

## 5. 目标根树

```text
craftsense/
├── readme.md
├── craft-sense/
├── datasets/                      # 测评输入（数据不入库）
│   ├── README.md
│   ├── manifest.json
│   ├── *.py
│   ├── raw/
│   ├── verified/                  # 核查通过的矩阵等
│   └── cases/                     # 按任务划分的案例
│       └── <任务短名>/            # 例：scrna-qc
│           ├── calib/             # 校准集（只给拟合用）
│           └── holdout/           # 检验集（只给三方打分用）
├── experiments/                   # 测评输出
│   ├── README.md                  # 技能固定、结果可重复、calib/holdout 约定
│   └── <任务短名>/                # 例：scrna-qc（按任务，不按日期）
│       ├── summary.md             # 跨次结果汇总
│       ├── skills/                # 三份技能（任务内固定一套）
│       │   ├── craftsense-build/
│       │   ├── craftsense-fit/
│       │   └── skill-creator/
│       └── results/               # 运行结果（与技能分开）
│           ├── run-01/
│           │   └── comparison.md  # 本 run：三列在 holdout 上
│           └── run-02/
│               └── …
├── docs/
│   ├── specs/
│   ├── plans/
│   └── fixtures/
└── figures/
```

| 路径 | 一句话 |
|------|--------|
| `craft-sense/` | 对外加载的 CraftSense 正文 |
| `datasets/` | 矩阵 + 按任务的 calib/holdout 案例 |
| `experiments/` | 按任务：`skills/` 一套三份技能 + `results/` 多次打分 |
| `docs/` | 规格、计划、示例夹具 |
| `figures/` | 设计图 |
| 根 `readme.md` | 门面 + 目录地图 |

### `datasets/cases/` 约定

```text
datasets/cases/scrna-qc/
├── calib/          # 或 calib.csv 等；拟合专用
│   └── …
└── holdout/        # 或 holdout.csv 等；打分专用
    └── …
```

- 取代原先笼统的 `fit_cases/` 单池：必须能分清校准与检验。  
- README / manifest 写明各任务两集路径与划分规则（随机种子、分层方式等）。  
- 大表不入库；目录与说明可入库。

### `experiments/<任务>/` 约定

```text
experiments/scrna-qc/
├── summary.md                         # 多次 results 汇总结论
├── skills/                            # 技能：固定一套，与结果分开
│   ├── craftsense-build/
│   │   ├── notes.md
│   │   ├── SKILL.md
│   │   └── references/decision-graph.md
│   ├── craftsense-fit/
│   │   ├── notes.md                   # 拟合只用 .../cases/.../calib
│   │   ├── SKILL.md
│   │   └── references/
│   │       ├── decision-graph.md
│   │       └── fit-log.md
│   └── skill-creator/
│       ├── notes.md
│       └── SKILL.md
└── results/                           # 结果：多次实验，技能不变
    ├── run-01/
    │   ├── notes.md                   # 本次加载了哪套 skills、模型等
    │   └── comparison.md              # 仅 holdout 三列对照
    └── run-02/
        ├── notes.md
        └── comparison.md
```

| 东西 | 放哪 |
|------|------|
| 三份技能正文 | `skills/<版本>/`（任务内一份，多次实验共用） |
| 技能怎么生成的 | 各技能目录 `notes.md`；拟合过程在 `craftsense-fit/.../fit-log.md` |
| 单次打分结果 | `results/run-XX/comparison.md`（**只基于 holdout**） |
| 跨次是否站得住 | 任务级 `summary.md` |
| 校准/检验案例 | `datasets/cases/<任务>/`；experiments 只写路径 |

其它：

- 任务目录、run 编号稳定短名；**目录名不加日期**。  
- 常规多次实验**只新增 `results/run-XX`**，不复制、不改动 `skills/`。  
- 输入不复制大矩阵进 `experiments/`。  
- 轻量 Markdown 可入库；大产物与原始日志默认不入库。

---

## 6. 硬约束

- `main` 只公开：`craft-sense/` + 根 `readme.md`。  
- 矩阵/案例数据永不入库。  
- 不改本轮技能规程正文；不引入新顶层品牌路径。

---

## 7. 相对现状（落地时再做）

| 现状 | 目标 |
|------|------|
| 空壳 `data/` | 删除 |
| `docs/resources/` | 并入 `datasets/README.md` 后删除 |
| `fit_cases/` 单池 | 改为 `cases/<任务>/{calib,holdout}/` |
| 无 `experiments/` | 按任务 → `skills/`（一套三份）与 `results/run-XX/`（多次打分）+ `summary.md` |
| 根 readme 目录表偏散 | 与目标树一致的短表 |

### 落地检查清单

1. [x] 去掉空壳 `data/`  
2. [x] resources → `datasets/README.md`，删 `docs/resources/`  
3. [x] `datasets/cases/` 布局与 README 说明 calib/holdout；旧 `fit_cases` 已移除  
4. [x] 建 `experiments/README.md` + `scrna-qc` / `scrna-annotation` 骨架  
5. [x] 改根 `readme.md` 目录一览  
6. [x] 全局改链接；核对 `.gitignore`  
7. [x] 打分细则：**不**单写全局量表；按任务依据构建材料与金标/停准，写在该任务目录（如 `experiments/<任务>/rubric.md` 或 `summary.md` 前置节）。开跑某任务时再补。  
8. [ ] `dev` 提交 — 待维护者明示后再提交；`main` 仍只同步技能 + readme  

---

## 8. 根 readme 目录一览（落地文案骨架）

| 路径 | 职责 |
|------|------|
| `craft-sense/` | 可发布技能正文（英 / 中） |
| `datasets/` | 测评输入：数据与 calib/holdout 案例（数据不入库） |
| `experiments/` | 测评输出：每任务固定三份技能 + 多次运行结果 |
| `docs/` | 规格、计划、示例夹具（`dev`） |
| `figures/` | 设计总览图 |

---

## 9. 本轮验收

- [x] 三份技能一张表；打分只用 holdout；拟合只用 calib。  
- [x] **技能与结果分开放**：`skills/` 一套固定，`results/run-XX/` 多次打分；多次实验不复制技能。  
- [x] 跨次结论看 `summary.md`。  
- [x] 本轮未改现有路径与脚本（仅设计稿）。  
- [x] 维护者认可（2026-11-26）；落地另开任务。
