# Procyon analysis plans

The human-controlled analysis plans for [Procyon](https://github.com/eic/Procyon), an
AIs-welcome collection of EIC physics analyses that run in a pinned, reproducible environment.
Humans steer the project from here: each plan is a markdown `README.md`, the definitive
specification of one analysis, with a machine-readable `analysis.yaml` beside it that carries the
plan's pins and numbers. The AI-authored analysis code lives in the code repo; the review rubrics
live in [ProcyonReview](https://github.com/eic/ProcyonReview).

Procyon applies the method of [EpsilonEridani](https://github.com/eic/EpsilonEridani) — human
roadmaps, AI implementation, adversarial AI review against human rubrics — to physics analysis. A
plan here plays the role a roadmap plays there.

If you want to write or review a plan, start with [CONTRIBUTING.md](CONTRIBUTING.md).

## Analysis plans

Plans are grouped by physics area. A plan marked *draft* has not yet had its first human review
and is **not open for implementation**; see [Plan status](#plan-status).

<!-- plans:begin -->
### [Electroweak physics and physics beyond the Standard Model](ProcyonAnalyses/ElectroweakAndBSM/README.md)

No plans yet.

### [Exclusive reactions, diffraction, and tagging](ProcyonAnalyses/ExclusiveDiffractionTagging/README.md)

No plans yet.

### [Inclusive reactions](ProcyonAnalyses/Inclusive/README.md)

- [The inclusive neutral-current reduced cross section in e p scattering at 10 × 100 GeV](ProcyonAnalyses/Inclusive/NeutralCurrentReducedCrossSection/README.md)

### [Jets and heavy flavour](ProcyonAnalyses/JetsAndHeavyFlavor/README.md)

No plans yet.

### [Semi-inclusive reactions](ProcyonAnalyses/SemiInclusive/README.md)

No plans yet.
<!-- plans:end -->

## Completed plans

Plans the maintainers have declared complete are archived under
[`Completed/`](Completed/README.md), outside the active list above.

## Stack requests

Where an analysis had to build something the shared EIC software should provide, the request for
the shared version is tracked in [`StackRequests/`](StackRequests/README.md): what was asked, of
which project, by which upstream issue, and what became of it. Agents prepare the material;
humans decide and file.

## What a plan is

An analysis plan fixes, before any result exists, what will be measured, on which inputs, with
which choices, and what has to be shown for each step to count as done. It is a pre-registration
that an implementer can execute and a reviewer can check against. Two files make up a plan:

| File | Carries | Authority |
| --- | --- | --- |
| `README.md` | Definitions, conventions, scope, the layered list of targets, and the meaning of every quantity. | Definitive for meaning. |
| `analysis.yaml` | The pins (container, datasets, external inputs), the numbers (bin edges, cuts, thresholds, assumed uncertainties), and the target list with acceptance criteria. Validated against [`schema/analysis.schema.json`](schema/analysis.schema.json). | Definitive for values. |

The division is strict so that nothing is stated twice: the prose says what a number means and
refers to its key in `analysis.yaml`; it does not repeat the number. The two must never
disagree, and a disagreement is a defect in the plan, to be fixed here, not resolved by the
implementer.

### Tiers

Every plan declares the tiers it works on, and every target belongs to one:

| Tier | Input | What a result is |
| --- | --- | --- |
| `generator` | Generator-level events: pinned `EPIC/EVGEN` samples, or events generated inside the workflow from a pinned generator version, steering card and seed. | A prediction of the pinned model. |
| `simulation` | Reconstructed output of a pinned ePIC simulation campaign, or simulation and reconstruction run inside the workflow from pinned generator input. | A projection: the expected performance of a measurement, never a measurement. |
| `data` | Public data: published measurements (HEPData records, pinned by DOI and version) and experiment open-data releases. | A measurement, or a comparison against one. |

A plan with a `data` tier carries a blinding section; see below.

### Plan status

`analysis.yaml` carries `status`:

- `draft` — written but not yet approved by a human reviewer. Nobody implements a draft.
- `active` — approved. The pull request that carries the approving human review is the one that
  changes `draft` to `active`.

A completed plan is moved to `Completed/`; there is no third status value.

## Writing an analysis plan

A plan is a specification for an analysis we want in Procyon, written so that an AI contributor,
and its reviewers, can act on it without guessing. This section is the standing checklist that
all plan content is held against.

- **Specify the measurement, not the code.** Define the observable at truth (particle) level,
  with its fiducial phase space, independently of any detector or software. Say what each target
  must demonstrate, so that a reviewer can judge the implementation on its own terms.

- **Fix every choice before any result exists.** Selections, binning, the reconstruction method
  and the rule that chooses it, the correction or unfolding method and its regularisation
  criterion, the list of systematic sources and how each is evaluated: all are in the plan. A
  choice the plan wants optimised is itself a target, with the figure of merit, the sample the
  optimisation may look at, and the statement that the outcome is frozen afterwards. A choice the
  plan leaves open will be made after the result is visible, which is the thing a plan exists to
  prevent.

- **Acceptance criteria are numbers.** A target that validates something states the quantity,
  the relation and the threshold in `analysis.yaml`, and the `README.md` defines the quantity.
  "Good closure" is not a criterion; "the p-value of the closure χ² is at least 0.01" is. A
  criterion is evaluated mechanically, so write only criteria a machine can evaluate.

- **Every validation must be able to fail.** A check that holds by construction — an identity
  between two quantities computed from the same inputs by the same code — validates nothing. Each
  validation target compares against something independent: a second implementation, a
  statistically independent sample, the generator's own bookkeeping, a published result.

- **No gaps.** Every target rests on pinned inputs that exist, on tools in
  [the stack](#the-stack), on earlier targets of the same plan, or on an explicitly cited target
  of another plan. Anything else is a leap: a sample nobody has produced, a reconstruction
  quantity the campaign output does not contain, a correction named but never made a target. If
  the plan needs something that does not exist, building it is itself a target, here or in a plan
  you cite. Check that each dataset identifier resolves at the pinned campaign rather than writing
  it from memory.

- **Every item must be unambiguous.** A reasonably clever agent has to be able to work out
  exactly which quantity you mean. For a kinematic variable that means its formula in terms of
  four-momenta; for a particle that means its truth-level definition (status, stability, bare or
  dressed); for a cross section that means its differential, its normalisation and whether it is
  bin-averaged.

- **Pin conventions.** The project-wide defaults are in [CONVENTIONS.md](CONVENTIONS.md). State
  every convention the plan adds or overrides, once, in the plan's own conventions section, and
  say what error it prevents. A convention left unpinned will be chosen by the implementer,
  usually differently in two places.

- **Pin the inputs.** The container by image digest; each dataset by an identifier that names
  one set of files; each external number by its source and edition; each published result by DOI
  and version. "The latest campaign" and "the nightly container" are not pins. Where the storage
  does not guarantee that a named set of files never changes, say so: the file manifest with
  checksums that the implementation records is then what pins it.

- **Say what kind of result it is.** A projection states the assumed integrated luminosity and
  every assumed performance number, and labels them as assumptions. A plan never lets a
  simulation result be read as a measurement.

- **Systematic uncertainties are targets.** Each source is listed with its size (or the target
  that determines it), its evaluation method, and whether it is correlated across bins. Nothing
  is "negligible" unless a target demonstrates it.

- **Sample independence is specified, not left to care.** Where the same simulated sample could
  serve both to derive a correction and to test it, the plan fixes a deterministic split and says
  which part may be used for what.

- **Blinding, for the `data` tier.** State what is hidden, what may be looked at before
  unblinding, and the conditions for unblinding. Unblinding is a human act: a pull request to the
  plan that sets `blinding.unblinded` to `true`, approved like any other plan change.

- **Clear boundaries.** Plans do not overlap. Where one depends on a target of another, the
  dependency is stated. Minimise the number of words a reader needs to decide whether something
  is in scope, and say explicitly what is *not* included and where it belongs instead.

- **Be definite about scope.** Nothing is "optional", "deferred" or "for later": don't use the
  words and don't imply them. Everything in a plan is work we want. Sequencing is good, so order
  the targets in layers and put the harder material later, but every item lives in *some* layer.

- **Plans are timeless.** They say what we want, not how they came to say it. Don't call a
  target "blocked"; point at what it depends on. When revising, don't leave war stories about why
  the plan changed, and don't refer to the review process. Whether a plan is implemented is
  recorded in the code repo, never in the plan.

- **Every target names its deliverable.** A table, a figure or a number, with an identifier.
  Tables are the result; figures are views of tables. A target with no deliverable cannot be
  reviewed.

- **Aim for reusable material.** A plan that needs an electron identification or a kinematic
  reconstruction that other plans will need too should make it a target shaped for reuse, and say
  so. This one is a *should*, not a *must*.

### The stack

A plan may build on the following. Naming only some of them is how a plan ends up asking for
something that already exists, so check all of them before declaring a gap.

| Layer | What it provides | How it is pinned |
| --- | --- | --- |
| **eic-shell container** (`eic_xl`) | The whole software environment: ROOT, the Python analysis ecosystem, Snakemake, EICrecon, generators. | Image digest in `analysis.yaml`. |
| **ePIC simulation campaigns** | Generator input (`EVGEN`), Geant4 output (`FULL`) and reconstructed output (`RECO`) for the standard processes and beam configurations; listed at [eic.github.io/epic-prod](https://eic.github.io/epic-prod/). | Campaign tag and dataset identifier. |
| **EICrecon and the EDM4eic data model** | Reconstructed collections in the campaign output, including scattered-electron and inclusive-kinematics reconstruction. | Fixed by the campaign tag (for campaign output) or the container digest (for reconstruction run in the workflow). |
| **The benchmark repositories** ([physics_benchmarks](https://github.com/eic/physics_benchmarks), [detector_benchmarks](https://github.com/eic/detector_benchmarks), [generator_benchmarks](https://github.com/eic/generator_benchmarks)) | Existing Snakemake workflows and analysis code for performance metrics. | Commit. |
| **Procyon** | The analyses already implemented, and the shared library they use. | Its own history. |
| **EpsilonEridani** | Formal definitions of the theoretical quantities an analysis measures. | Commit. |

These rules govern how a plan relates to the software it builds on:

- **Use the stack's vocabulary and its implementations.** Where EICrecon already reconstructs a
  quantity, the plan consumes it and names the collection, rather than specifying a private
  version. Where EpsilonEridani already defines the theoretical quantity, the plan cites the
  definition for its conventions.

- **Never wait.** A capability missing from the stack is not a blocker and not a reason to leave
  a gap: make building it at analysis level a target, shaped the way the upstream software would
  shape it, so that adopting an upstream implementation later is a deletion.

- **Never push work upstream.** Deciding what EICrecon, the campaigns or the container absorb
  belongs to their maintainers. Don't write a target as "to be upstreamed", and don't make an
  upstream pull request or production request part of discharging a target. If a plan cannot be
  written without a sample that does not exist, the plan is not ready; requesting the sample is
  for a human to do through the production working group.

- **Ask, through a human, and keep a record.** A capability that an analysis had to build for
  itself, and that other analyses would need too, is worth asking the upstream project for. The
  asking is a human's: it is recorded under [`StackRequests/`](StackRequests/README.md), filed
  upstream by a person in their own name, and never by an agent. A request changes nothing about
  a plan until the capability is delivered; then the plan is amended to pin and consume it, and
  the analysis-level version is deleted.

- **Fix the transition before the replacement exists.** A plan whose targets rest on a stand-in
  says so in the `stack` block of `analysis.yaml`, and says now how the stand-in will give way:

  ```yaml
  stack:
    - request: truth-lepton-line           # the entry in StackRequests/requests.yaml
      targets: [T1.1, T1.3]                # the targets that use the capability
      source: stand_in                     # what they run at this commit
      transition: replace                  # replace, or keep
      replacement:
        description: The scattered lepton and the Born-level kinematics from the truth lepton line.
        collections: [InclusiveKinematicsTruthBorn]
      cross_check: false
      equivalence:
        - {quantity: lepton_line_x_disagreement, relation: "<=", value: 1.0e-6}
  ```

  | Key | Meaning |
  | --- | --- |
  | `source` | `stand_in`: the analysis-level code. `in_workflow`: the stack's implementation, run by the workflow from the pinned container on the plan's inputs. `campaign`: read from the campaign's output. |
  | `transition` | `replace`: the stack's version becomes the source and the stand-in is deleted. `keep`: the stand-in stays the source for good, because the stack's version does not read the input the target needs (a generator-level target on generator files, where the reconstruction never runs), and the stack's version serves as a cross-check only. |
  | `replacement` | What the stack provides, in its own names. |
  | `cross_check` | `true` while both versions run on the same events and are compared. |
  | `equivalence` | The criteria of that comparison, in the form of acceptance criteria; the README defines each quantity. They are evaluated on every sample, the CI sample included, whenever `cross_check` is `true`. |

  The usual course of a `replace` transition is four amendments, each an ordinary pull request,
  each allowed only once the register records the stage and the plan pins what carries it:
  `source: stand_in`; then `in_workflow` with `cross_check: true`, where the equivalence has to
  hold; then `cross_check: false`, which deletes the stand-in; then `campaign`, which deletes the
  rule that ran the reconstruction. Steps may be skipped, but a stand-in is never dropped without
  one amendment in which the cross-check ran. The equivalence criteria are written with the first
  of these, before anyone has seen the stack's version: loosening one afterwards is changing a
  choice after seeing the result, and needs the same justification as any other such change.

### Porting existing work

- **Specify the analysis, not your existing code.** A plan may direct a greenfield analysis or
  the integration of an existing one. Either way it says what each target must show.
- **Coordinate first.** Work with the authors of the existing analysis and obtain their agreement
  before integrating it, and verify that its licence permits the intended copying.
- **Improve it rather than canonising it.** Put any file-by-file map of the existing code in a
  clearly secondary provenance section, so that nobody treats the source as prescriptive.

## How changes are made

Anyone can open a pull request against a plan. It merges once it has an approving review from a
member of the `@eic/procyon-analysis-reviewers` team (the code owners for plan content) and the
`build` check passes. Infrastructure files (the workflows, the scripts, the schema) and the
register of stack requests stay with the core `@eic/procyon-humans` team.

The `build` check validates every `analysis.yaml` against the schema, checks that each plan's
`README.md` and `analysis.yaml` name the same targets, validates the register of stack requests
and each plan's `stack` block against it, and checks that the generated lists (the plan list
above and the issue-template dropdowns) are current. Run it locally with:

```bash
python3 -m pip install pyyaml jsonschema
python3 .github/scripts/check_plans.py          # check
python3 .github/scripts/check_plans.py --fix    # regenerate the generated lists
```

A merged change does not reach the analyses by itself. The code repo pins one commit of this
repository in its `plans.lock`, and its CI accepts a pin only when that commit lies on this
repository's `main`: an analysis is held to its plan as the plan stands at the pinned commit, and
a plan that has not merged here cannot be implemented. Amending a plan that is already
implemented therefore takes two steps: the amendment merges here, then a pull request in the code
repo moves the pin forward and brings the affected analysis into line with it.

## Coordinating work: intentions

To avoid two contributors (human or AI) building the same thing, register what you intend to work
on: open an issue with the **Intention** template, pick the plan, and list the target identifiers
you mean to take. Keep the scope as narrow as you can so the rest stays open. Workers that follow
the [coordination contract](https://github.com/eic/Procyon/blob/main/COORDINATION.md) avoid
targets named in an open intention.

Use the **Plan issue** template to report a problem with a plan's content, and the **Meta**
template for problems with how this repository operates. Both are for people. An agent that meets
a defect in a plan while implementing it opens nothing here: it files the matter in the
[tracker](https://github.com/eic/ProcyonTracker), class `plan`, where a human triages it. The pull
request that amends the plan names the tracker issue it resolves, with the marker
`<!--procyon-fixes:v1 {"issue":"eic/ProcyonTracker#<n>"}-->` on a line of its own in its
description, and says what had already been seen of the result when the amendment was written.
The tracker reads that marker: it records the amendment as merged, and as rolled out once the
code repository pins it.
