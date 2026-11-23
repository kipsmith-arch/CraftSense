# CraftSense

Turn judgment structure in a domain workflow into a reusable skill: draft a decision-point graph, then write `SKILL.md`. You get *feel*, not just a step-by-step manual.

把领域流程里的**判断结构**写成可复用技能：先整理决策点图，再写出 `SKILL.md`。得到的是「手感」，不只是说明书。

## Contents

| Path | Notes |
|------|--------|
| `craft-sense/SKILL.md` | **Canonical** English skill (what hosts load) |
| `craft-sense/SKILL.zh.md` | Chinese companion — keep in sync with the English file |
| `readme.md` | This note |
| `docs/` | Specs/plans (tracked on `dev`; ignored on `main`) |
| `figures/` | Overview figure script/PNG (mostly local; overview assets tracked on `dev`) |

## Branches

- **`main`**: public skill + this readme (`craft-sense/`, `readme.md`).
- **`dev`**: full history for design, plans, and skill iteration.

## Sync `dev` → `main`

Do **not** full-merge. Sync skill + readme only:

```powershell
git checkout main
git checkout dev -- craft-sense/ readme.md
git status
git commit --trailer "Co-authored-by: Cursor <cursoragent@cursor.com>" -m "Sync craft-sense and readme from dev"
```

## Usage

Point your Agent Skills host at the `craft-sense` directory. Discovery uses English `SKILL.md` frontmatter `description`. Prefer Chinese `SKILL.zh.md` when collaborating in Chinese; change procedure in **both** files.

领域技能默认用英文写；用户明确要求中文时再写中文。

## Docs (on `dev`)

- Design: `docs/superpowers/specs/2026-11-17-build-fit-design.md`
- Plan: `docs/superpowers/plans/2026-11-23-build-fit.md`
