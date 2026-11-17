# CraftSense Build + Fit Design

**Date:** 2026-11-17  
**Status:** Approved for implementation planning  
**Scope:** Extend CraftSense from build-only decision-point skills to a separate Fit capability that calibrates observables and thresholds from user-provided data.

## Problem

CraftSense today only supports authoring a decision-point skill (intent → decision graph → `SKILL.md` → trial run → revise → description tuning). It does not systematically calibrate **what to observe** and **where thresholds sit** against domain examples.

Users often start from a blog, tutorial, or paper, get a decision-point skill via Build, then have domain data (sometimes labeled, sometimes not). Fit should let an LLM iterate on indicators and thresholds without a preset case schema, while leaving graph topology alone.

## Goals

- Add **Fit** as a first-class, separately triggerable capability alongside **Build** (rename of today’s create flow).
- Fit adjusts only **观测指标** and **阈值** on existing decision points.
- Accept human-provided data in arbitrary form; support tasks with and without clear gold outcomes.
- After the user confirms stopping criteria, Fit runs hands-off (对照自检 loops), then returns results for final human acceptance.
- Persist changes in `decision-graph.md`, sync `SKILL.md`, and append `references/fit-log.md`.

## Non-goals

- Changing allowed actions or next-hop topology inside Fit (that returns to Build / 怎么改).
- Prescribing a fixed eval JSON schema for user cases.
- Requiring numeric thresholds in every domain (qualitative thresholds are allowed).
- Replacing Build-time 试跑 with Fit.
- Full skill-creator-style workspace/benchmark harness in this iteration.

## Naming

| Name | Role |
|------|------|
| **Build** | Former create: materials → decision-point skill. |
| **Fit** | Calibrate 观测指标 / 阈值 from user data on an existing skill. |

CraftSense’s own `description` should keep colloquial triggers (“创建”“做个技能”“拟合”“调阈值”) so old phrasing still routes correctly.

## Architecture

```text
材料(博客/教程/论文)
        │
        ▼
   [Build]  →  decision-graph.md（强制：观测指标、阈值）
              + SKILL.md + references/
        │
        │  （可停在这里）
        ▼
用户数据（任意形式，有/无金标）
        │
        ▼
   [Fit]   →  只改图中「观测指标/阈值」
              → 同步 SKILL.md
              → 追加 references/fit-log.md
              → 用户终验
```

- Build and Fit are **independent entry points**. Recommended order is Build then Fit; neither is mandatory after the other.
- Shared artifact: the domain skill directory, especially `references/decision-graph.md`.

## Decision graph format (Build-mandatory)

Each decision point remains an `##` section. Fields:

| Field | Build | Fit |
|-------|--------|-----|
| 看什么 | Write | Usually unchanged; light wording align with indicators OK |
| 按什么判 | Write (qualitative summary) | May tweak wording to match new thresholds; must not change branch philosophy |
| **观测指标** | **Required** | **Editable** |
| **阈值** | **Required** (may start coarse or qualitative) | **Editable** |
| 允许做法 + 下一步 | Write | **Read-only** |

Example:

```markdown
## 带不带伞

- 看什么：天气预报、行程时长、包的空间
- 按什么判：淋湿代价 vs 携带代价
- 观测指标：降雨概率；预计在外小时数；包是否明显偏满
- 阈值：降雨概率 ≥ 40%；在外 ≥ 2h；包满时降雨阈值上调约 10 个百分点
- 带伞 → 结束
- 不带 → 结束
```

Thresholds may be numeric, ranges, ordinal, or qualitative (“明显偏高”). Do not invent false precision.

### Legacy graphs missing the two sections

Fit’s **first round is backfill only**: infer 观测指标 / 阈值 from 看什么 / 按什么判 and available materials; write them into the graph and sync `SKILL.md`; do not run multi-round calibration in that round. Then ask whether to start Fit (or, if data and confirmed stop criteria already exist, proceed into calibration rounds).

## Build (retained behavior + delta)

Keep the current authoring loop:

1. Capture intent (and mine conversation before asking).
2. Distinguish ordinary steps vs decision points.
3. Write `references/decision-graph.md` with the six-field shape above.
4. Write `SKILL.md` + progressive `references/`; require subagent judgment rule at decision points.
5. Trial run (2–3 realistic utterances) and 怎么改.
6. Optional description / trigger tuning.

**Delta vs today’s create:** every new decision point must include 观测指标 and 阈值; capability name and triggers use Build.

## Fit procedure

### Preconditions

- A domain skill directory with a usable `decision-graph.md`.
- User-provided data (any files or pasted cases). No required schema: if a case has an expected outcome, align to it; if not, judge narrative/reason coherence.
- Stopping criteria **confirmed by the user** (see below).

### Stopping criteria (before iteration)

1. Extract from user materials (blog / tutorial / paper / in-skill sources): success bars, acceptance language, suggested indicators/thresholds.
2. If unclear → host agent **web-searches** domain norms; propose concrete, checkable stop statements (not vague “as good as possible”).
3. Present sources (material vs search) and draft stop criteria → user edits and confirms.
4. If during Fit the stop criteria conflict with the data, **pause and ask**; do not silently replace the ruler.

CraftSense defines this **process**, not a universal numeric KPI. Examples of operable stops (domain-specific wording left to materials/search/user): “all labeled cases coherent under current thresholds”; “no major contradictions on unlabeled cases and one round with no material change.”

### Iteration (hands-off after stop criteria confirmed)

1. **Load:** graph, `SKILL.md`, user data, confirmed stop criteria, existing `fit-log` if any.
2. **对照自检:** For each usable case, apply current indicators + thresholds at the relevant decision point(s); record chosen branch, coherence vs case, which indicator/threshold blocked alignment.
3. **Propose:** Changes only to 观测指标 / 阈值 (add/remove indicators, tighten/loosen thresholds, refine qualitative wording). Forbidden: editing allowed actions or next hops.
4. **Write:** Update `decision-graph.md` → sync corresponding judgment text and example numbers/phrasing in `SKILL.md` → append a round to `references/fit-log.md`.
5. **Stop** when confirmed stop criteria are met, or one full round yields no material improvement / no substantive edits → hand final graph, sync highlights, and fit-log summary to the user for acceptance.

### Fit vs 试跑

Fit does not replace Build’s trial-run loop. Trial run remains qualitative human acceptance of the skill. Fit is for calibrating indicators/thresholds when data is available.

### Anti-patterns

- Insufficient data → explain what is missing; leave graph unchanged rather than forcing edits.
- Failures that need new branches or different hops → do not fix inside Fit; recommend Build / 怎么改.
- No one-off thresholds that only patch a single case; generalize into indicator or threshold updates (same spirit as current 怎么改).

## `references/fit-log.md`

Create if missing. Suggested shape:

```markdown
# Fit 日志

## 元信息
- 开始时间 / 关联材料
- 用户确认的停准：…
- 数据概要：用户给了什么（路径/形态），有无金标（描述即可）

## Round N
- 自检摘要：通过/存疑/冲突（计数或列举）
- 改动：观测指标…；阈值…
- 依据案例：…（标识或短摘录）
- 同步：decision-graph.md；SKILL.md 何处
- 是否继续：未达停准 / 已达停准 / 无实质改善故停
```

Final acceptance package: last-round summary + indicator/threshold diff vs pre-Fit.

## Trigger routing

- “做个技能 / 从这篇教程写技能 / 创建决策点技能” → **Build**.
- “用这些数据拟合 / 调观测指标和阈值 / fit” → **Fit**.
- Vague “改一改” without data → Build / 怎么改, not Fit.
- Fit with missing two sections → backfill round first.

## Testing intent (design-level)

1. Umbrella mini-domain: Build graph with both sections → Fit on mixed labeled/unlabeled cases → only those sections change; fit-log readable.
2. Non-numeric tutorial: qualitative thresholds still allow stop-criteria confirmation and at least one self-check round.
3. Legacy graph without the two sections: backfill does not alter actions/hops.

## Implementation sketch (out of scope for coding now)

Primary deliverable is updating CraftSense’s own `SKILL.md` (under the skill directory used by the project) to:

- Rename create framing to Build.
- Mandate 观测指标 / 阈值 in the graph section.
- Add a Fit section covering stop criteria, loop, sync rules, fit-log, and routing.
- Optionally refresh `figures/draw_design_overview.py` / overview figure to show Build + Fit.

No new runtime package or eval harness in this design.

## Decisions log (brainstorming)

- Optimize **A**: indicators and thresholds only; not topology.
- Data: human-provided, **no preset schema**; labeled and unlabeled both supported.
- Human role during iteration: **A** hands-off; final acceptance by user; stop criteria user-gated.
- Self-check: **对照式自检** on provided cases.
- Stop criteria: materials → else web search → **user decides**.
- Entry points: **B** Build and Fit separately triggerable.
- Artifacts: **B+C** sync `SKILL.md` and keep `fit-log`.
- Graph: Build **requires** the two Fit-editable sections.
- Naming: **Create → Build**.
