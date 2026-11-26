# CraftSense

Turn judgment structure in a domain workflow into a reusable skill: draft a decision-point graph, then write `SKILL.md`. You get *feel*, not just a step-by-step manual.

把领域流程里的**判断结构**写成可复用技能：先整理决策点图，再写出 `SKILL.md`。得到的是「手感」，不只是说明书。

## Contents

| Path | Notes |
|------|--------|
| `craft-sense/` | 可发布技能正文（英 / 中） |
| `datasets/` | 测评输入：数据与 calib/holdout 案例（数据不入库） |
| `experiments/` | 测评输出：每任务固定三份技能 + 多次运行结果 |
| `docs/` | 规格、计划、示例夹具（`dev`） |
| `figures/` | 设计总览图 |
| `readme.md` | 本说明 |

## Branches

- **`main`**: public skill + this readme (`craft-sense/`, `readme.md`).
- **`dev`**: full history for design, plans, datasets catalog, experiments skeleton.

## Sync `dev` → `main`

Do **not** full-merge. Sync skill + readme only:

```powershell
git checkout main
git checkout dev -- craft-sense/ readme.md
git status
git commit -m "Sync craft-sense and readme from dev"
```

## Usage

Point your Agent Skills host at the `craft-sense` directory and load the skill body that matches the working language (`SKILL.md` or `SKILL.zh.md`).

## Docs & trials (on `dev`)

- Directory layout: `docs/specs/2026-11-26-directory-layout-design.md`
- Build+Fit design: `docs/specs/2026-11-17-build-fit-design.md`
- Plan: `docs/plans/2026-11-23-build-fit.md`
- Data + build materials: `datasets/README.md`
- Experiments: `experiments/README.md`
