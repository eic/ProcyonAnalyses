# Procyon analysis plans

Read [`README.md`](README.md) before doing anything in this repository. It is normative, not
background: the **Writing an analysis plan** section is the standing checklist that all plan
content is held against, and it covers how a plan relates to the software stack (use the stack's
implementations, never wait for it, never push work to it, ask through a human).

Read [`CONVENTIONS.md`](CONVENTIONS.md) and [`CONTRIBUTING.md`](CONTRIBUTING.md) as well before
opening or reviewing a pull request.

## What an agent may and may not do here

This repository is human-curated. An agent working on Procyon reads it and does not write to it:
never open a pull request or an issue here on your own initiative, because reviewing a plan change
needs human attention. If an implementation reveals a defect in a plan — an ambiguity, a
contradiction between `README.md` and `analysis.yaml`, a dataset identifier that does not
resolve, a criterion that cannot be evaluated — say so in the code repo, on the pull request or
issue you are working on, file it in the [tracker](https://github.com/eic/ProcyonTracker) under the
class `plan` as that repository's README describes, and leave the plan to a human. The tracker
issue states the options and everything that has already been seen; it does not choose, least of
all by what a choice does to a result.

A human may ask an agent to help draft or revise a plan. Then the result is the human's
contribution: they read all of it, they open the pull request, and its description says which
models were used. A plan written this way starts as `status: draft`.

Never change `status` from `draft` to `active`, and never set `blinding.unblinded`. Both record a
human decision.

The same holds for [`StackRequests/`](StackRequests/README.md). Whether Procyon asks another
project for something is a human decision, and the asking is done by a person: never add or
change an entry there on your own initiative, and never open an issue, a pull request or a
production request in an upstream project. If the stack lacks something your target needs,
declare it in the code repo as its contract describes, and leave the request to a human.

## Reviewing a pull request

Generic praise is not helpful and wastes the author's time. Don't open with an assessment of how
good the PR is, don't summarise back what it does, and don't pad each finding with a compliment.
Get straight to the defects that need fixing, most important first, and say concretely what is
wrong and what would fix it. Check every dataset identifier, container digest and literature
citation against its source rather than against your memory of it.
