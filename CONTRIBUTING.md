# Contributing

This repository holds the human-curated analysis plans for
[Procyon](https://github.com/eic/Procyon). A plan is the definitive specification of one
analysis: it says what we want measured and what must be shown, in enough detail that an AI
contributor and its reviewers can act on it without guessing. Writing and reviewing plans is where
a physicist's judgement is worth the most, so that is what this repository asks of you.

There are three ways to contribute, in rough order of how much they ask of you:

- **Register an intention** to work on some targets of an existing plan. See
  [Coordinating work](README.md#coordinating-work-intentions).
- **Report a problem** with a plan's content, using the **Plan issue** template, or with how this
  repository operates, using the **Meta** template.
- **Open a pull request** adding a new plan or revising an existing one. The rest of this document
  is mostly about that.

Reviewing someone else's plan is welcome at any time and needs no permissions. Substantive
review from someone who has done the kind of analysis the plan describes is the thing we are
shortest of.

## Advice on writing a plan

Read these before you start, in this order:

1. **[Writing an analysis plan](README.md#writing-an-analysis-plan)** in the README. This is the
   standing checklist and it is what reviewers will hold your pull request against.
2. **[CONVENTIONS.md](CONVENTIONS.md).** Your plan inherits these; it states only what it adds or
   overrides.
3. **An existing plan** from the [list in the README](README.md#analysis-plans), in an area close
   to yours.

Then copy [`Template/`](Template/) to `ProcyonAnalyses/<Area>/<AnalysisName>/` and fill it in.

A few points the checklist does not spell out:

- **Start from what exists.** Before writing a target, find out what the pinned campaign output
  already contains and what the benchmark repositories already compute. A plan whose lowest layer
  is far above what exists makes agents thrash.
- **Verify every identifier.** Resolve each dataset identifier at the pinned campaign, each
  container digest at the registry, and each citation at its source. An identifier written from
  memory is the most common defect in a plan and the cheapest to prevent.
- **Write the criteria before you can know the answer.** If you have already run a version of
  the analysis, the temptation is to set each threshold just below what you got. Set it where you
  would have set it beforehand, and say in the pull request that prior results exist.
- **A plan for an analysis you have already done is welcome**, and is a good way to make it
  reproducible. Write it so that someone could implement it fresh, and treat your existing code as
  a cited source, not as the specification.
- **Do not tail off into an under-specified ambitious extension.** If the last section gestures
  at something much larger, it is a different plan. Leave it out.
- **Attribute AI assistance.** Most plans here will be written with AI help, and that is fine,
  but this repository is human-curated, so say which models you used in the pull request
  description. The same goes for review comments written with AI assistance: mark them,
  conventionally with a :robot: prefix. Nobody should post a plan or a review comment they have
  not read carefully themselves.
- **Help find an expert.** If you can name someone who knows the measurement, say so on the pull
  request. That is often the difference between a plan merging and sitting.

## Opening a pull request

Open the pull request against `main`. A new plan has `status: draft` in its `analysis.yaml`.

**A plan pull request touches only its own directory under `ProcyonAnalyses/`**, plus the
generated lists that `python3 .github/scripts/check_plans.py --fix` rewrites: the plan list in
`README.md` and the plan dropdowns of the issue templates. Run it before you push; the `build`
check fails if the lists are stale.

It merges once a member of `@eic/procyon-analysis-reviewers` approves it and `build` passes.

## Review and approval

A plan is reviewed like a proposal to an analysis review committee, before the analysis exists.
The reviewer's question is whether an implementer who follows the plan exactly, and makes no
choice of their own, produces a result the reviewer would stand behind.

- **The author** applies the `awaiting-review` label when opening the pull request and each time
  they have finished responding to a round of review.
- **A reviewer** replaces it with `awaiting-author` when leaving a review that asks for changes.
- **Reply to every review thread**, even the ones you agree with, and resolve the ones you are
  confident you have dealt with. Leave a thread open if you disagree or are unsure.

**Activating a plan.** A draft becomes implementable when a pull request changes its `status` to
`active`. That change is the reviewer's statement that the plan is ready to be executed without
further choices, so it is made in a pull request a reviewer approves, either the one that adds the
plan or a later one.

**Changing an active plan.** Once implementation has started, a change to a selection, a binning
or a criterion is a change made with results in view. Say in the pull request what was seen and
why the change is not tuned to it. Loosening an acceptance criterion that an implementation has
failed needs a physics argument, not the observation that it failed.

**Unblinding**, for a plan with a `data` tier, is a pull request that sets `blinding.unblinded`
to `true`, with the evidence that each unblinding condition holds.

**Completing a plan** is a pull request that moves its directory to `Completed/`, after the
maintainers have judged the results against it.

## Permissions

- `@eic/procyon-analysis-reviewers` owns plan content and approves plan pull requests.
- `@eic/procyon-humans` owns the infrastructure: the workflows, the scripts, the schema and
  `CONVENTIONS.md`. It also owns [`StackRequests/`](StackRequests/README.md), because a request
  to an upstream project speaks for the whole project.
