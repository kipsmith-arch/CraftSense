# CraftSense

Turn judgment structure in a domain workflow into a reusable skill: draft a decision-point graph, then write `SKILL.md`. You get *feel*, not just a step-by-step manual.

Chinese readme: `readme.md` (default).

## Contents

| Path | Notes |
|------|--------|
| `craft-sense/` | Publishable skill body (`SKILL.md` Chinese default, `SKILL.en.md` English) |
| `datasets/` | Evaluation inputs: matrices and calib/holdout cases (data not in git) |
| `experiments/` | Evaluation: materials, three fixed skills per task, multiple result runs |
| `docs/` | Specs and plans (`dev`) |
| `figures/` | Local design figures (not in git) |
| `readme.md` / `readme.en.md` | This documentation (zh / en) |

## Branches

- **`main`**: public skill + readmes (`craft-sense/`, `readme.md`, `readme.en.md`)
- **`dev`**: design, plans, datasets catalog, experiments

## Sync `dev` → `main`

Do **not** full-merge. Sync skill + readmes only:

```powershell
git checkout main
git checkout dev -- craft-sense/ readme.md readme.en.md
git status
git commit -m "Sync craft-sense and readme from dev"
```

## Usage

Point your Agent Skills host at the `craft-sense` directory and load the skill body that matches the working language (`SKILL.md` Chinese default, or `SKILL.en.md`).

## Docs & trials (on `dev`)

- Directory layout: `docs/specs/2026-11-26-directory-layout-design.md`
- Decision-graph format: `craft-sense/references/decision-graph-format.md`
- Decision-log format: `craft-sense/references/decision-log-format.md`
- Decision-graph / fit-log / decision-log examples: `craft-sense/examples/`
- Data catalog: `datasets/README.md`
- Experiments: `experiments/README.md`
