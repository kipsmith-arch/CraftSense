---
name: craftsense
description: >
  Turn a judgment-heavy workflow into a decision-point skill (Build), or
  calibrate observables and thresholds from user data (Fit). Use when the user
  wants to author a skill from scratch, from a blog/tutorial/paper, revise an
  existing skill, find where human judgment is required, or tune thresholds
  with examples. Also use for phrases like "make me a skill", "lock in this
  workflow", "fit this with my data", "tune the decision thresholds",
  "this skill feels off—fix it", or the Chinese equivalents
  「做个技能」「拟合一下」「调阈值」.
---

# Decision-point skills

This English file is a complete, standalone procedure—do not require the Chinese edition to operate. A full Chinese edition lives at `SKILL.zh.md` (same structure); keep both in sync when changing procedure. Hosts often load `SKILL.md` by default.

CraftSense does two separately triggerable jobs: **Build** and **Fit**.

- **Build:** From the user's workflow or materials (blog, tutorial, paper), author a new domain skill in a new directory with `SKILL.md` and any files the body will read. Draft a decision-point graph first; every decision point must include **observables** and **thresholds**.
- **Fit:** On an **existing** decision-point skill, use user-provided data (no fixed schema) to calibrate only **observables** and **thresholds**, sync the skill body, and append a fit log. Do not change allowed actions or hops.

Do not edit this CraftSense instruction file unless the user is maintaining CraftSense itself.

Pick up wherever the user already is:

- They want a new skill, or drop a tutorial/paper to turn into one → **Build**: clarify intent, write a graph with observables/thresholds plus a draft, then trial a few realistic utterances.
- They already have a decision-point skill and say "fit with this data / tune thresholds / Fit" → **Fit**.
- They have a draft and want trials or prose/structure edits → trial run, then revise (Build-side "How to revise"); if the real issue is bad thresholds and they have data, switch to Fit.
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

A decision point is a fork: materials are ready, several reasonable next actions remain, and someone must choose using those materials.

Looking up a number, reading a file, or running a deterministic command is an ordinary step—not a decision point. Turning those into decision points produces long if-then chains and the model stops judging.

The decision-point graph links the forks: entry point; for each node, what to look at, how to judge, **observables**, **thresholds**, allowed actions, and next hops (or end). Use it while authoring. **Observables** and **thresholds** are mandatory. Organize the skill body around the user's task. The graph is an authoring aid—do not paste it verbatim into a user-facing report.

Each decision point has six parts:

- What to look at
- How to judge (qualitative summary)
- **Observables** (required at Build; primary Fit edits)
- **Thresholds** (required at Build; may start coarse or qualitative; primary Fit edits)
- Allowed actions
- Next decision point per action, or end

Thresholds may be numeric, ranges, ordinal, or qualitative (e.g. "clearly elevated"). Do not invent false precision.

Example: "should I bring an umbrella?"

Fetching this afternoon's rain probability is just a lookup—not yet a decision point. With ~40% chance, three hours outdoors, and a full bag, you choose: rain chance, time outside, bag space → bring or leave. If the user later adds "buy one if you pass a store", add that branch to the graph.

### Where to save it

Write the graph to `references/decision-graph.md` in the new skill directory. This CraftSense folder has no such file. The new skill's `SKILL.md` must say when to read the graph. Default domain skill language is **English**; use Chinese (or another language) only when the user asks.

One `##` section per decision point (title = name). State the entry point at the top of the file.

```markdown
# Decision-point graph

Enter at "Bring an umbrella?".

## Bring an umbrella?

- Look at: weather forecast, time outdoors, bag space
- Judge by: cost of getting wet vs cost of carrying an umbrella
- Observables: rain probability; expected hours outdoors; whether the bag is clearly full
- Thresholds: rain probability ≥ 40%; outdoors ≥ 2 hours; if bag full, raise rain threshold by ~10 percentage points
- Bring umbrella → end
- Leave it → end
```

If the user adds "buy one at a store", add a branch line under that section.

When graph and body disagree, fix the wrong one. If judgment criteria change, update the graph first, then the skill body. The same order applies when Fit changes observables/thresholds.

## Hand judgment to a subagent

Require this in the new skill: at a decision point, if the environment can spawn a subagent, let it judge. It sees the materials, picks an allowed action, and states a reason. The main loop keeps only that conclusion; materials and deliberation stay with the subagent.

If no subagent is available, judge in the main loop—do not re-summarize for its own sake.

Umbrella example: the subagent returns "Bring the umbrella. Getting wet is worse than carrying one." The main loop continues with only that sentence.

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

Fit is separately triggered. Use it when the user has an existing decision-point skill and data to calibrate judgment. Fit edits **only** observables and thresholds in the graph, then syncs that domain `SKILL.md`. **Do not** change allowed actions or hops. Topology changes → return to Build or "How to revise".

Fit does not replace trial runs. Trials remain human acceptance of feel; Fit calibrates indicators/thresholds toward standards implied by materials when data exists.

### Preconditions

- A usable `references/decision-graph.md` in the domain skill.
- User-provided data (any files or pasted cases). No fixed schema: align to expected outcomes when present; otherwise check narrative/reason coherence.
- Stop criteria confirmed by the user (below). Do not start multi-round threshold edits before that.

### Legacy graphs missing observables or thresholds

First round is **backfill only**: infer both fields from "look at / judge by" and materials; write them into the graph and sync the body; do not multi-round Fit in that round. Then ask whether to start Fit—or proceed if data and stop criteria are already ready.

### Stop criteria (before iterating)

1. Extract success bars, acceptance language, and suggested indicators/thresholds from user materials (blog / tutorial / paper / in-skill sources).
2. If unclear → host agent web-searches domain norms; propose checkable stop statements (not vague "as good as possible").
3. Show sources (material vs search) and draft stop criteria; user edits and confirms.
4. If stop criteria conflict with data during Fit → pause and ask; do not silently replace the ruler.

No universal numeric KPI. Operable examples (wording is domain/user-specific): "all labeled cases are coherent under current thresholds"; "no major contradictions on unlabeled cases and one round with no material change".

### Fit method (how to change observables and thresholds)

This is a **procedural** calibration method—not least squares, Bayesian optimization, or another numeric solver. The agent proposes edits from case-wise self-check under the rules below.

**Priority (try earlier steps before later ones):**

1. **Thresholds first** — tighten / loosen / refine qualitative wording on the *current* observables.
2. **Redefine observables** — split a coarse indicator or merge redundant ones so thresholds have a clear place to hang.
3. **Add observables** — when cases keep depending on something the graph never lists.
4. **Replace observables last** — only when self-check shows the old indicator cannot explain the cases and another quantity can, across multiple cases. Log what was removed, what was added, and which cases justified it.

**Round budget:** Each Fit round makes **one primary change class** (either thresholds *or* the observable set—not both as a grab bag). Record the class and rationale in the fit log.

**Allowed vs forbidden:**

- Allowed: add / remove / split / merge / replace observables; adjust thresholds (numeric, range, ordinal, or qualitative).
- Forbidden: edit allowed actions or hops; one-off thresholds or indicators that only patch a single case; inventing indicators unsupported by materials *and* data.

**When inferring unpublished priors** (materials omit what the cases imply): mark new or replaced observables/thresholds as **“not in materials / inferred from data”** in the fit log so the user can review them as candidate tacit knowledge. Still do not change candidate actions inside Fit—suggest Build / How to revise if the option set is wrong.

### Iteration (hands-off after stop criteria confirmed)

1. Load: graph, domain `SKILL.md`, user data, confirmed stop criteria, existing `references/fit-log.md` if any.
2. Case-wise self-check: apply current observables + thresholds at relevant decision points; record chosen branch, coherence vs case, which indicator/threshold blocked alignment.
3. Propose: follow **Fit method** above; edits only to observables / thresholds. Forbidden: allowed actions or hops.
4. Write: update `references/decision-graph.md` → sync judgment text and example numbers/phrasing in domain `SKILL.md` → append a round to `references/fit-log.md` (create if missing). Include change class (thresholds vs observables) and any “inferred from data” marks.
5. Stop when confirmed stop criteria are met, or one full round yields no material improvement. Hand final graph, sync highlights, and fit-log summary to the user for acceptance.

### Fit log format

Path: `references/fit-log.md` under the domain skill.

```markdown
# Fit log

## Meta
- Start time / related materials
- User-confirmed stop criteria: …
- Data summary: what the user provided (paths/shape), whether gold labels exist (describe; no forced schema)

## Round N
- Change class: thresholds | observable set (one class per round)
- Self-check summary: pass / doubtful / conflict (counts or list)
- Changes: observables…; thresholds…
- Not in materials / inferred from data: … (or "none")
- Cases used: … (ids or short excerpts)
- Synced: decision-graph.md; where in SKILL.md
- Continue?: stop criteria unmet / met / no material improvement → stop
```

### Fit anti-patterns

- Not enough data to support any threshold change → say what is missing; leave the graph alone.
- Real issue is missing branches or wrong hops → do not fix topology inside Fit; suggest Build / How to revise.
- Do not use Fit as a substitute for discussing feel issues in trial runs.

## How to revise

1. Generalize from concrete feedback. Do not add a restriction that only patches one example.
2. Shorten the skill. Watch the run, not only the final answer. Delete lines that cause wasted work, then re-trial.
3. Write the "why" in. User notes may be short or heated—clarify intent, then encode it.
4. If the same script is rewritten every trial, move it to `scripts/` and call it.
5. User has data and the issue is mainly bad criteria/thresholds → switch to **Fit**; do not only tweak prose while leaving old thresholds on the graph.
6. If Fit reveals missing branches or wrong hops → stop Fit; return here or rebuild the graph. Fit must not change topology.

Re-trial after edits. Stop when the user is satisfied, feedback is empty, or further edits stop helping.

## Make it easier to trigger

Skills are selected via `description`. After Build or revise, offer a trigger check.

Prepare ~20 utterances: half should trigger, half should not. Make them sound human—filenames, context, typos. Avoid empty prompts like "format the data".

Should-trigger lines cover varied phrasings, including cases that never name the skill. Should-not lines are near-misses (similar words, different task). "What's for lunch?" is too easy a negative for the umbrella skill; "does this jacket look good?" is closer.

Show the set to the user for edits, then update `description` from failures. Simple one-step asks often never load a skill—test prompts should be substantial enough to warrant one.

Show before/after `description` and why you changed it.
