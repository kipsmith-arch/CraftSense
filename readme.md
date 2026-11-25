# CraftSense

Turn judgment structure in a domain workflow into a reusable skill: draft a decision-point graph, then write `SKILL.md`. You get *feel*, not just a step-by-step manual.

把领域流程里的**判断结构**写成可复用技能：先整理决策点图，再写出 `SKILL.md`。得到的是「手感」，不只是说明书。

## Contents

| Path | Notes |
|------|--------|
| `craft-sense/SKILL.md` | Full English skill (hosts often load this filename) |
| `craft-sense/SKILL.zh.md` | Full Chinese skill — standalone; keep in sync with English |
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

Point your Agent Skills host at the `craft-sense` directory. Use either `SKILL.md` (English) or `SKILL.zh.md` (Chinese)—each is complete on its own. Change procedure in **both** when editing.

Using the English skill: domain skills default to English. Using the Chinese skill: domain skills default to Chinese. Follow the user's language request if they override.

## Docs (on `dev`)

- Design: `docs/specs/2026-11-17-build-fit-design.md`
- Plan: `docs/plans/2026-11-23-build-fit.md`
