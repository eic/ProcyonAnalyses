# Analysis plan: <title, equal to `title` in analysis.yaml>

<Two or three paragraphs: what is measured, why, and how the analysis is built up. Say what kind
of result it is — a prediction, a projection or a measurement — in a sentence of its own.>

Keys written `like.this` are keys of [`analysis.yaml`](analysis.yaml), which carries every pin and
every number; this document says what they mean.

## Scope

Included:

- <Each thing the plan asks for, one per item.>

Not included:

- **<Thing a reader might expect>.** <Why not, and which plan or area it belongs to.>

Material for this plan belongs under `analyses/<Area>/<AnalysisName>/` in Procyon. <Name the
targets whose output other plans will need, which therefore belong in the shared library.>

## Inputs

1. **The container** is `environment.container`, pinned by digest.
2. **<Each dataset or group of datasets>**, by the keys of `datasets`, with what it is and what
   guarantees that it does not change.
3. **<Each external input>**, by the keys of `external_inputs`.

## Conventions

The project-wide [conventions](../../../CONVENTIONS.md) hold. This plan adds the following.

1. **<The convention, as a statement.>** <What it means precisely, and which error it avoids.>

## Stack

<Only for a plan with a `stack` block; delete otherwise. For each entry: what the stack lacks,
which targets stand in for it, and what replaces the stand-in (`replacement`). Then the
transition: `replace` or `keep`, and why. The quantity `<quantity_key>` of `equivalence` is <its
definition: which two versions are compared, on which events, by which measure>.>

## Blinding

<Only for a plan with a `data` tier; delete otherwise. What is hidden (`blinding.hidden`), what
may be looked at before unblinding, and the conditions for unblinding.>

## Layer 0: <what this layer establishes>

Tier: <generator | simulation | data>. Inputs: <dataset keys>.

- **T0.1 — <Title, equal to the target's `title`>.** <What to build and what it must show.>
  Deliverable `<deliverable_id>`: <its content>. The quantity `<quantity_key>` is <its
  definition>. <What independent thing it is compared against, so that the check can fail.>

## Layer 1: <...>

- **T1.1 — <...>.**

## References

1. <Authors, title, journal reference, arXiv number.>
