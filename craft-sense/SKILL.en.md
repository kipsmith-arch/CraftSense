---
name: craftsense
description: >
  Turn a judgment-heavy workflow into a decision-point skill (Build), or
  calibrate indicators and threshold regions on the decision-point graph (Fit).
  Use when the user wants to author a skill from scratch, from a blog/tutorial/paper,
  revise an existing skill, find where human judgment is required, or tune criteria
  with examples. Also use for phrases like "make me a skill", "lock in this
  workflow", "fit this with my data", "tune the decision thresholds",
  "this skill feels off—fix it",
  「做个技能」「拟合一下」「调阈值」.
---

# Decision-point skills

CraftSense does two separately triggerable jobs: **Build** and **Fit**.

- **Build:** From the user's workflow or materials (blog, tutorial, paper), author a new domain skill in a new directory with `SKILL.md` and any files the body will read. Draft a decision-point graph first (bamboo-joint / 竹节 model; see below).
- **Fit:** On an **existing** decision-point skill, use user-provided data (no fixed schema) to calibrate only **`indicators` / `regions`** (including `title`) in the machine YAML, sync the skill body, append a fit log, and re-render the graph. Do not change `trigger` or `actions[].next` (topology).

Read-only examples: `examples/decision-graph.md`, `examples/fit-log.md`, `examples/decision-log.jsonl`. Renderer: `scripts/render_decision_graph.py`. Decision-log check: `scripts/check_decision_log.py`.

Do not edit this CraftSense instruction file unless the user is maintaining CraftSense itself.

Pick up wherever the user already is:

- They want a new skill, or drop a tutorial/paper to turn into one → **Build**: clarify intent, write the graph plus a draft, then trial a few realistic utterances.
- They already have a decision-point skill and say "fit with this data / tune thresholds / Fit" → **Fit**.
- They have a draft and want trials or prose/structure edits → trial run, then revise (Build-side "How to revise"); if the real issue is bad criteria and they have data, switch to Fit.
- They say skip tests and just edit with them → follow along.
- Vague "fix it" with **no** data → Build-side revise; do not start Fit on your own.

## How to talk to the user

Gauge their background. If they do not write programs, briefly gloss terms like assertion, pattern, or trajectory in plain language. If they already know, do not over-explain.

## Clarify what to build

Conversation often already has the answers. Mine prior methods, step order, corrections, and I/O shapes first. Ask only for gaps, confirm, then write.

1. What should the assistant accomplish with this skill?
2. What user utterances should trigger it?
3. What should be delivered when done?
4. Can results be checked objectively? File edits, field extraction, fixed steps → good candidates for a few test prompts. Style/design quality usually needs a human eye—propose an approach and let them decide.

Then boundaries: exceptions, I/O formats, example files, done-criteria, dependencies. Do not draft test prompts until those are clear.

If docs or similar skills are available, skim them before asking; do not dump all research on the user.

## Decision points and the decision-point graph

A decision point is a fork: a **triggering action** has occurred, several reasonable next steps remain, and someone must choose by which **region** the **indicators** fall into.

The graph unit is a **bamboo joint** (竹节; one entry under YAML `joints`):

- **Internode / trigger (`trigger`):** the concrete action that grew the flow up to this joint (what already happened—not a purpose clause like "in order to decide X").
- **Node / decision head:** only **`indicators`**, **`regions`**, and **`actions`**.
- **Each `actions` item:** `when` (region/condition) + `title` (human-facing action name) + `next` (next joint id, or `null` for end).

If there is no new trigger, do **not** open another joint—merge into one decision. Do not chain decision-head to decision-head without a trigger (a new internode) in between.

All human-readable wording comes from each field's **`title`**. Formal conditions live under `regions` / `when` for machines; the render script **must not** paraphrase expressions into prose.

Full example: `examples/decision-graph.md` (story, Mermaid, tables, machine YAML).

### Where to save it

Write the graph to `references/decision-graph.md` in the **domain** skill directory. CraftSense's own copy for authors is `examples/decision-graph.md`. The new skill's `SKILL.md` must say when to read the graph. Default domain skill language is **Chinese**; use English (or another language) only when the user asks.

File shape (fixed order):

1. **`## 流程`** — Mermaid (generated; do not hand-edit)
2. **`## 决策点`** — tables (generated; do not hand-edit)
3. **`## 机器可读`** — sole authority: fenced `yaml` (Build/Fit edit only here)

After writing or editing the machine YAML, run:

```text
python craft-sense/scripts/render_decision_graph.py <domain-skill>/references/decision-graph.md
```

Missing `title` must fail the renderer.

When graph and body disagree, fix the wrong one. For criteria changes: edit `indicators` / `regions` in YAML → render → sync judgment text and examples in `SKILL.md`.

## Hand judgment to a subagent

Require this in the new skill: at a decision point, if the environment can spawn a subagent, let it judge. It sees the materials, picks an allowed action, and states a reason. The main loop keeps only that conclusion; materials and deliberation stay with the subagent.

If no subagent is available, judge in the main loop—do not re-summarize for its own sake.

In the sample "carry by probability" match: the subagent picks one `actions` row from the current region and returns the action plus a short reason. The main loop keeps only that conclusion.

## Decision log

A generated domain skill appends one machine-readable record at every decision point, so a later pass can see the chosen action, the indicator values, and whether to edit a region or an indicator. Example: `examples/decision-log.jsonl`. Spec: `docs/specs/2026-11-27-decision-log-format.md`.

Copy the Chinese section from `SKILL.md` into the new skill (the caller supplies the path). Keep the JSON keys in English. Use the English section below only when the user asked for an English domain skill.

```markdown
## Decision log

After judging a decision point, append one JSON line to the path the caller gave (otherwise `decision-log.jsonl` in the working directory). The caller must pass `case_id`. Record only this conclusion. Do not write deliberation, gold labels, or matrix dumps. Do not put the log under `references/`.

If no region matches: set `region` and `chosen` to `null`, `terminal` to `true`, and say in `reason` which indicator blocked. Do not invent an action that is not on the graph.

When the case table has a label column, the terminal action `title` uses that column's vocabulary (`suggested_action` for QC, `gold_label` for annotation).

Every line has these keys: `schema` (`craftsense.decision-log/v1`), `case_id`, `seq` (1..n per case with no gaps), `terminal` (true only on the last line of that case), `judge` (`subagent` or `main`), `joint_id`, `trigger` (`{id, title}`), `decision` (`{id, title}`), `indicators` (every indicator key on that joint; null when unreadable), `region` (`{id, title}` or null), `options` (every action on that joint, graph order, each `{when, title, next}`), `chosen` (the selected `{when, title, next}`, or null when no region matched), `reason` (one or two sentences), `evidence` (array of short excerpts, may be empty). Copy `title` strings from the graph verbatim.
```

When a subagent can be spawned, it fills this record and the main loop only appends the line. Otherwise set `judge` to `main` and use the same fields.

Check:

```text
python craft-sense/scripts/check_decision_log.py <log.jsonl> --graph <domain-skill>/references/decision-graph.md
```

## Writing the skill

Write what you agreed. Frontmatter `description` controls discovery—state what it does and when to use it. Prefer trigger-rich wording over a bare purpose line. Put when-to-use in `description`, not scattered in the body.

Use imperatives. Prefer reasons over ALL-CAPS bans; knowing why enables judgment.

When output must follow a shape, give a fill-in template. Prefer concrete examples over abstract rules.

You and the user iterate on a few examples for speed. A skill that only works on those examples is useless. If one case keeps failing, try another framing—do not add a one-off ban for that single example.

Keep the body short. Long detail goes in `references/` with explicit when-to-read pointers. Do not leave unread files. Paths mentioned in the body must exist. For several related situations, the body only says how to choose; each situation gets its own file.

Only include behavior the user asked for. After drafting, cut useless sentences.

## Trial runs

After a draft, propose two or three realistic utterances; run them after the user agrees.

Prefer paired runs with/without the skill (or vs the previous version). If you cannot spawn a parallel run, walk the prompts yourself and show issues and outputs—then lean harder on the user's critique.

Ask for feedback on concrete outputs, not "is it fine?". Silence on a case means accept it. Specific criticism → fix the general problem behind it next round.

## Fit

Fit is separately triggered. Use it when the user has an existing decision-point skill and data to calibrate judgment. Fit edits **only** **`indicators` / `regions`** (including `title`) in the machine YAML, syncs domain `SKILL.md`, appends the fit log, and **re-runs the renderer**. **Do not** change `trigger` or `actions[].next`. Topology or action-set changes → Build / "How to revise".

Fit does not replace trial runs. Trials remain feel acceptance; Fit calibrates indicators/regions toward standards implied by materials when data exists.

Sample log: `examples/fit-log.md`.

### Preconditions

- A usable `references/decision-graph.md` in the domain skill (three-section shape with machine YAML).
- User-provided data (any files or pasted cases). No fixed schema.
- Stop criteria confirmed by the user. Do not start multi-round region edits before that.

### Stop criteria (before iterating)

1. Extract success bars and suggested indicators/regions from materials.
2. If unclear → search domain norms; propose checkable stop statements.
3. Show sources and draft stop criteria; user confirms.
4. If stop criteria conflict with data during Fit → pause; do not silently replace the ruler.

No universal numeric KPI. Examples: "all labeled cases cohere under current regions"; "no major contradictions and one round with no material change".

### Fit method (how to change indicators / regions)

Procedural calibration—not a numeric solver.

**Priority:**

1. **`regions` first** — tighten/loosen formal conditions on current indicators; sync region `title`.
2. **Redefine indicators** — split/merge so regions hang cleanly; sync `title`.
3. **Add indicators** — when cases keep needing an unlisted quantity.
4. **Replace indicators last** — only when the current set fails across multiple cases and another quantity works; log removals/additions.

**Round budget:** one primary class per round (`regions` **or** `indicators`).

**Allowed vs forbidden:**

- Allowed: add/remove/split/merge/replace `indicators`; adjust `regions` conditions and `title`s.
- Forbidden: edit `trigger`; edit `actions[].next` or topology exits; one-off patches; indicators unsupported by materials *and* data.

**Unpublished priors:** mark new/replaced fields as **“not in materials / inferred from data”**. Wrong option set → Build / How to revise.

### Iteration

1. Load graph, domain `SKILL.md`, data, stop criteria, existing `references/fit-log.md` if any.
2. Case-wise self-check across joints; record chosen `actions` row and blocking indicator/region.
3. Propose edits only to `indicators` / `regions`.
4. Write: machine YAML → `render_decision_graph.py` → sync `SKILL.md` → append `references/fit-log.md`.
5. Stop on stop criteria or a round with no material improvement; hand results to the user.

### Fit log format

Path: `references/fit-log.md` under the domain skill. See `examples/fit-log.md`.

### Fit anti-patterns

- Not enough data → say what is missing; leave the graph alone.
- Missing exits / wrong hops → do not fix topology inside Fit.
- Do not hand-edit the generated flow/tables instead of YAML + render.
- Do not use Fit as a substitute for feel issues in trial runs.

## How to revise

1. Generalize from concrete feedback. Do not add a restriction that only patches one example.
2. Shorten the skill. Watch the run, not only the final answer. Delete lines that cause wasted work, then re-trial.
3. Write the "why" in. User notes may be short or heated—clarify intent, then encode it.
4. If the same script is rewritten every trial, move it to `scripts/` and call it.
5. User has data and the issue is mainly bad indicators/regions → switch to **Fit**; do not only tweak prose without updating `regions` in YAML.
6. If Fit reveals missing exits or wrong hops → stop Fit; return here or rebuild the graph. Fit must not change topology.

Re-trial after edits. Stop when the user is satisfied, feedback is empty, or further edits stop helping.

## Make it easier to trigger

Skills are selected via `description`. After Build or revise, offer a trigger check.

Prepare ~20 utterances: half should trigger, half should not. Make them sound human—filenames, context, typos. Avoid empty prompts like "format the data".

Should-trigger lines cover varied phrasings, including cases that never name the skill. Should-not lines are near-misses (similar words, different task). "What's for lunch?" is too easy a negative for the umbrella skill; "does this jacket look good?" is closer.

Show the set to the user for edits, then update `description` from failures. Simple one-step asks often never load a skill—test prompts should be substantial enough to warrant one.

Show before/after `description` and why you changed it.
