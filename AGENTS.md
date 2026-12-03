# Procyon analysis plans

Read [`README.md`](README.md) before doing anything in this repository. It is normative, not
background: the **Writing an analysis plan** section is the standing checklist that all plan
content is held against, and it covers how a plan relates to the software stack (use the stack's
implementations, never wait for it, never push work to it).

Read [`CONVENTIONS.md`](CONVENTIONS.md) and [`CONTRIBUTING.md`](CONTRIBUTING.md) as well before
opening or reviewing a pull request.

## What an agent may and may not do here

This repository is human-curated. An agent working on Procyon reads it and does not write to it:
never open a pull request or an issue here on your own initiative, because reviewing a plan change
needs human attention. If an implementation reveals a defect in a plan — an ambiguity, a
contradiction between `README.md` and `analysis.yaml`, a dataset identifier that does not
resolve, a criterion that cannot be evaluated — say so in the code repo, on the pull request or
issue you are working on, and leave the plan to a human.

A human may ask an agent to help draft or revise a plan. Then the result is the human's
contribution: they read all of it, they open the pull request, and its description says which
models were used. A plan written this way starts as `status: draft`.

Never change `status` from `draft` to `active`, and never set `blinding.unblinded`. Both record a
human decision.

## Reviewing a pull request

Generic praise is not helpful and wastes the author's time. Don't open with an assessment of how
good the PR is, don't summarise back what it does, and don't pad each finding with a compliment.
Get straight to the defects that need fixing, most important first, and say concretely what is
wrong and what would fix it. Check every dataset identifier, container digest and literature
citation against its source rather than against your memory of it.
