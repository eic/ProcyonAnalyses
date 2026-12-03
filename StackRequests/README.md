# Stack requests

The register of capabilities that Procyon asks the shared EIC software to provide, so that an
analysis consumes them from the stack instead of carrying its own version.

A plan never waits for the stack: where a capability is missing, a target builds it at analysis
level, shaped the way the upstream software would shape it (see **The stack** in the
[README](../README.md#the-stack)). That keeps the analysis moving, but it leaves a private copy of
something every other analysis would need too. A stack request is how that copy gets replaced:
a human asks the upstream project for the shared version, and this register records the ask and
what became of it.

## Who does what

| Step | Who | Where |
| --- | --- | --- |
| Declare the gap and its local stand-in | the implementing agent | `procyon/stack_gaps.yaml` in the [code repo](https://github.com/eic/Procyon), in the pull request that adds the stand-in |
| Decide that it is worth asking for | a member of `@eic/procyon-humans` | an entry here, `status: proposed` |
| Ask the upstream project | a human, in their own name | the upstream project's tracker, or the production working group for a sample |
| Record the ask and its outcome | a human | the entry's `upstream` and `status` |
| Adopt the delivered capability | a human amends each plan in `plans`; an agent then brings the analysis into line | the plan's pins and targets here, then a `plans.lock` bump in the code repo |

**Agents never file upstream.** An agent does not open an issue, a pull request or a production
request in EICrecon, EDM4eic, the container, the simulation campaigns or the benchmark
repositories, and does not edit this register on its own initiative. What an agent contributes is
the material a human files: the specification of the capability, a validated reference
implementation, and the tables that validate it. `python3 scripts/stack_request.py <id>` in the
code repo assembles those into a draft for the human to read, correct and submit.

**A request is never a dependency.** No target is written as "to be upstreamed", and no target's
acceptance depends on an upstream project accepting or delivering anything. A plan is complete
with its analysis-level implementation; a delivered request only lets a later amendment make it
smaller.

## The register

[`requests.yaml`](requests.yaml) holds one entry per capability, ordered by `id`, validated
against [`schema/stack-requests.schema.json`](../schema/stack-requests.schema.json) by the `build`
check.

| Key | Meaning |
| --- | --- |
| `id` | The gap's identifier, lowercase words joined by hyphens. It is the identifier the code repo declares the stand-in under, so the two files join on it. Never reused and never renamed. |
| `title` | One line naming the capability as the upstream project would name it. |
| `home` | Where a shared implementation would belong: `EICrecon` (a reconstruction algorithm or collection), `EDM4eic` (a data-model type or field), `container` (software to be added to `eic_xl`), `campaign` (a sample, a production setting or an output collection), `benchmarks` (one of the benchmark repositories), or `other`, with the project named in `notes`. |
| `status` | See below. |
| `plans` | The plans that need the capability, by `id`. |
| `upstream` | The URL of the upstream issue, pull request or production request. |
| `provides` | What shows that the capability has arrived, in a form a machine can look for: `version`, the first release of the home project that carries it, and `collections`, the output collections that carry it, as the reconstruction names them. Optional, and filled in as it becomes known. |
| `delivery` | Where each delivery stage was reached: `released`, `in_container`, `in_campaign`. |
| `notes` | Anything a later reader needs: why a request was declined or withdrawn, how the delivered interface differs from the one asked for. |

### Status

| Status | Meaning | Requires |
| --- | --- | --- |
| `proposed` | The maintainers agree the gap is real and worth asking for. Nothing has been filed. | no `upstream` |
| `requested` | A human has filed it upstream. | `upstream` |
| `accepted` | The upstream project has agreed to provide it, or is working on it. | `upstream` |
| `released` | A release of the home project carries it. | `delivery.released` |
| `in_container` | A container image carries that release. A workflow can run the stack's version itself. | `delivery.in_container` |
| `in_campaign` | A simulation campaign was produced with it. A workflow can read it from the campaign's output. | `delivery.in_campaign` |
| `declined` | The upstream project will not provide it. The analysis-level implementation stays. | `upstream`, `notes` |
| `withdrawn` | Procyon no longer asks: the need went away, or the gap turned out not to be one. | `notes` |

### Delivery comes in stages

A capability does not arrive all at once. A reconstruction algorithm is first merged and released,
then built into a container, and only later run over a campaign; months can separate the three.
The status is the furthest stage reached, and `delivery` records each one:

```yaml
- id: truth-lepton-line
  title: Scattered lepton and radiated photons found by following the generator's lepton line
  home: EICrecon
  status: in_container
  plans: [Inclusive/NeutralCurrentReducedCrossSection]
  upstream: https://github.com/eic/EICrecon/pull/3101
  provides:
    version: "1.44.0"
    collections: [InclusiveKinematicsTruthBorn, ScatteredElectronTruthDressed]
  delivery:
    released: EICrecon v1.44.0
    in_container: 26.12.0-stable
```

A stage that does not apply is left out: a tool added to the container has no `released` stage
here, and a sample has only `in_campaign`.

The code repo's weekly `stack` job compares the register with what it finds — the upstream pull
request merged and released, the newest container, the newest campaign — and fails when the
register is behind, naming the evidence. It changes nothing: a human reads the evidence and
moves the entry.

### What each stage allows a plan

A delivery stage changes no analysis by itself. A plan says, in its `stack` block, what its
targets run; the stage only limits what the plan may say.

| Register status | A plan's `stack` entry may have |
| --- | --- |
| up to `released` | `source: stand_in` |
| `in_container` | also `source: in_workflow`, or `cross_check: true`, once the plan pins that container |
| `in_campaign` | also `source: campaign`, once the plan's datasets are from that campaign |

So a delivered capability is adopted by amending each plan in `plans`, by the usual pull request:
move the pin, then change `source`. The transition itself, and the criterion the stack's version
must meet against the stand-in, were written into the plan before the stack's version existed
(see **The stack** in the [README](../README.md#the-stack)). Once the code repo's `plans.lock`
reaches a plan that no longer runs the stand-in, the stand-in is a duplicate of the stack: the
pull request that moves the pin deletes it, and removes its declaration from
`procyon/stack_gaps.yaml`. The code repo's layout check enforces that.

## Adding or changing an entry

Open a pull request against `requests.yaml`. Entries are owned by `@eic/procyon-humans`, because
a request speaks for the project to another project's maintainers.

- Add an entry when a declared gap, or a gap a plan author already knows of, is worth asking for.
  Take `id` from the code repo's declaration if there is one; otherwise choose it here, and the
  implementation will use it.
- File upstream yourself, under your own name, following the upstream project's contribution
  guide. Say that the request comes from Procyon, link the plan, and attach or link the draft.
  Then record the URL and move the entry to `requested`.
- Do not file for a capability that already exists in the stack at a newer version than a plan
  pins. That is a plan amendment (move the pin), not a request.
