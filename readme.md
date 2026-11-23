# CraftSense

把领域流程里的**判断结构**写成可复用技能：先整理决策点图，再写出 `SKILL.md`。得到的是「手感」，不只是步骤说明书。

## 仓库内容

| 路径 | 说明 |
|------|------|
| `craft-sense/SKILL.md` | CraftSense 技能正文（主交付） |
| `readme.md` | 本说明 |
| `docs/` | 设计稿与实现计划等（在 `dev` 跟踪；`main` 忽略） |
| `figures/` | 设计总览图脚本与导出（默认不入库） |

## 分支

- **`main`**：只保留对外技能与本说明（`craft-sense/`、`readme.md`）。
- **`dev`**：设计、计划与技能迭代的完整历史。

## 从 `dev` 同步到 `main`

不要整支 `merge`。只同步技能与说明：

```powershell
git checkout main
git checkout dev -- craft-sense/ readme.md
git status
git commit -m "从 dev 同步 craft-sense 与 readme"
```

## 使用

将 `craft-sense` 作为技能目录交给支持 Agent Skills 的宿主；触发语与规程见 `craft-sense/SKILL.md` 开头的 `description` 与正文。

## 相关文档（见 `dev`）

- 设计：`docs/superpowers/specs/2026-11-17-build-fit-design.md`
- 实现计划：`docs/superpowers/plans/2026-11-23-build-fit.md`
