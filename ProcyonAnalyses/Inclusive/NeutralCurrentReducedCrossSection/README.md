# Analysis plan: The inclusive neutral-current reduced cross section in e p scattering at 10 × 100 GeV

The inclusive neutral-current cross section of unpolarised electron–proton scattering, as a
function of x and Q², is the measurement every other deep-inelastic observable is normalised
against. This plan establishes how well ePIC measures it at beam energies of 10 GeV on 100 GeV:
in which region of the x–Q² plane the kinematics can be reconstructed well enough to report a
cross section at all, with which reconstruction method in each part of that region, and with what
statistical and systematic uncertainty at a stated integrated luminosity.

The analysis runs in two directions that meet. From the generator: the truth-level cross section
is defined from the event record alone and normalised by the generator's own cross section, so
that it owes nothing to the detector. From the detector: the scattered electron and the hadronic
final state are reconstructed, the kinematics computed by five methods, and the migration between
bins measured. The two meet in the correction that takes reconstructed event counts to the
truth-level cross section, and the plan asks for that correction to be derived on one half of the
simulated sample and shown to close on the other.

Every number this plan produces is a **projection from simulation**. None is a measurement. The
simulated samples contain neutral-current deep-inelastic events only, so the projection is for
the signal process as it was generated and says nothing about backgrounds.

Keys written `like.this` are keys of [`analysis.yaml`](analysis.yaml), which carries every pin and
every number; this document says what they mean.

## Scope

Included:

- The truth-level definition of the event kinematics and of the cross section in a bin, from the
  generator event record.
- The combination of the four Q²-threshold samples into one sample of known normalisation.
- The identification of the scattered electron by the electron finder of the campaign's
  reconstruction, with its efficiency and misidentification rate measured against truth.
- The five kinematic reconstruction methods (electron, Jacquet–Blondel, double-angle, Σ, eΣ),
  implemented at analysis level from the identified electron, shown to reproduce EICrecon's
  when given EICrecon's inputs, and their resolution in x, Q² and y.
- Bin migration: response matrices, purity and stability, the rule that selects a method for each
  bin, and the rule that decides which bins are reported.
- The bin-by-bin correction from reconstructed counts to the truth-level cross section, its
  closure on an independent sample, and its dependence on the shape of the assumed cross section.
- The projected statistical uncertainty at `assumptions.integrated_luminosity`, and the
  systematic uncertainty from each source listed in `systematics`.
- The result tables, three figures drawn from them, and the analysis note.

Not included:

- **QED radiative corrections.** The samples contain the generator's QED radiation from the
  incoming electron; target T0.2 records how much. The result is defined in leptonic variables at
  the level of the samples as generated (convention 1), and no correction to the Born level is
  made. Unfolding radiative effects belongs to a plan of its own.
- **Backgrounds from outside the signal sample**: photoproduction events with a hadron
  misidentified as the scattered electron, beam–gas interactions, and pile-up from the bunch
  structure. The misidentification rate of T1.3 is the rate within deep-inelastic events only.
  No selection cut whose purpose is to reject a background that is not simulated here is applied,
  because its effect could not be tested.
- **Other beam configurations and other targets.** The centre-of-mass energy is fixed, so nothing
  here separates the longitudinal structure function; that needs at least two energies and is a
  separate plan in this area.
- **The extraction of structure functions or parton distributions** from the cross section.
- **Charged-current scattering**, and any dependence on beam polarisation.
- **Bin-centre corrections.** Cross sections are bin-averaged, as the project conventions
  require, and the reduced cross section of a bin is evaluated with the kinematic factor at the
  bin's centre as stated in convention 6.

Material for this plan belongs under `analyses/Inclusive/NeutralCurrentReducedCrossSection/` in
Procyon. The truth-level kinematics of T0.1, the slice combination of T0.3 and the analysis-level
reconstruction methods of T2.1 are needed by every inclusive analysis and belong in the shared
library, so that later plans in this area use them rather than rebuild them.

## Inputs

1. **The container** is `environment.container`, pinned by digest.
2. **The reconstructed samples** are the four datasets with keys `reco_q2_*`: the Pythia 8
   neutral-current samples of campaign 26.07.1 in the `epic_craterlake` configuration, one per
   generator-level Q² threshold `datasets[].parameters.q2_min`. They are Rucio dataset
   identifiers in the `epic` scope and each names the complete set of files of that dataset. The
   files are located through Rucio; they are not on the storage area of the generator-level
   samples.
3. **The generator-level samples** are the four datasets with keys `evgen_q2_*`: the HepMC3 input
   from which the campaign simulated its events, as paths below `EPIC/` on the campaign storage.
   A dataset is the files directly in its directory whose names match
   `datasets[].parameters.file_pattern`; subdirectories hold superseded files and are not part of
   it. These directories carry no campaign tag, so the file manifest with checksums that the
   implementation records for them is what pins them.
4. **The physical constants** are the entries of `external_inputs`, all from one edition of the
   Review of Particle Physics.

## Conventions

The project-wide [conventions](../../../CONVENTIONS.md) hold. This plan adds the following.

1. **The truth-level kinematics are the invariants x, Q² and y of the project conventions,
   computed from the beam electron, the beam proton and the scattered electron of the event
   record.** In the generator-level samples the record is the HepMC3 event; in the reconstructed
   samples it is the generator-particle collection of the same event. The lepton is bare, and
   the scattered electron is the one of the project conventions, reached from the beam electron
   through the parent–daughter links of the record; the first final-state electron of the record
   is not always that particle. Radiation from the lepton line changes nothing in this
   definition: an event's kinematics are those of its beam electron and its scattered electron,
   whatever was radiated between them. Values of x above one can result, and such events are
   kept (convention 4). This avoids the kinematics depending on which reconstruction algorithm's
   notion of "truth" a file happens to store; the truth-level kinematics collection of the
   campaign output takes the first final-state electron and is not used.

2. **Each sample is used only in its own Q² slice, and the slices meet above the thresholds.**
   The four samples overlap: the sample with threshold `q2_min` contains the events above that
   threshold. The threshold is applied by the generator to its own variable and is not sharp in
   the kinematics of convention 1: a sample contains events whose truth-level Q² lies below its
   `q2_min`, and misses events just above it. A sample is therefore trusted only from its
   boundary Bᵢ upward, where Bᵢ is its `q2_min` multiplied by
   `10^(parameters.slicing.guard_cells / bins_per_decade)`, which is an edge of the grid of
   convention 4. An event of the sample with boundary Bᵢ is kept if and only if its truth-level
   Q² is at least Bᵢ and below the boundary Bᵢ₊₁ of the next sample; the lowest sample has no
   lower limit and the highest no upper limit. This avoids double counting, keeps the incomplete
   region just above each threshold out of the combination, and puts the statistics of each
   sample where the cross section it was generated for is.

3. **The weight of an event is its sample's cross section divided by the number of events of that
   sample that were processed.** The cross section of a generator-level sample is the
   generator's own estimate, read from the cross-section record of the last event of each file,
   where the running estimate is most precise, and averaged over the files of the sample weighted
   by their event counts. A reconstructed
   sample takes the cross section of the generator-level sample with the same threshold, and its
   number of processed events is the number of events in the files read, selected or not. This
   avoids any normalisation derived from the events that happen to pass a selection.

4. **The grid.** The x–Q² plane is divided into cells by the edges
   `low · 10^(k / bins_per_decade)` of `parameters.grid`, for whole k up to `high`. Events
   outside the grid in either variable are kept in underflow and overflow cells, so that no event
   is dropped by the binning.

5. **The cross section of a cell** is the sum of the weights of the events whose truth-level
   (x, Q²) lies in it. Its simulation-statistical uncertainty is the square root of the sum of the
   squared weights.

6. **The reduced cross section of a cell** is

   σᵣ = x_c Q_c⁴ / (2π α² Y₊) · σ_cell / (Δx ΔQ²),  with  Y₊ = 1 + (1 − y_c)²,

   where Δx and ΔQ² are the widths of the cell, x_c and Q_c² are its logarithmic centres (the
   geometric means of its edges), and y_c = Q_c² / (x_c (s₀ − M² − mₑ²)) with s₀ the squared
   centre-of-mass energy of the nominal beam four-momenta of `parameters.beam`, crossing angle
   and masses included. α is `alpha_inverse` inverted, and the cross section is converted from pb
   to GeV⁻² with `hbarc_squared`. This is the reduced cross section of the HERA combination
   (reference 1), which at Born level equals F₂ − (y²/Y₊) F_L + (Y₋/Y₊) x F₃ for electron beams;
   this plan uses the definition only as a kinematic factor and extracts no structure function.
   The relative uncertainty of σᵣ in a cell is that of σ_cell.

7. **An event is selected** if the campaign output contains at least one entry of
   `ScatteredElectronsEMinusPz` for it, the output of the electron finder of the campaign's
   reconstruction. For a given reconstruction method the method must also yield a value
   (convention 9). No other cut is applied.

8. **The scattered-electron candidate** of a selected event is the first entry of its
   `ScatteredElectronsEMinusPz` collection. It is **correctly identified** if, among the
   reconstructed-to-generated particle associations of the campaign output that involve it, the
   one of largest weight links it to the scattered electron of convention 1. The campaign's
   `InclusiveKinematics` collections are not built on this candidate: they take the reconstructed
   particle associated with a generated electron, and so contain no electron identification.

9. **The five reconstruction methods** are the electron, Jacquet–Blondel, double-angle, Σ and
   eΣ methods of references 2 to 5, computed by the analysis-level implementation of T2.1 from
   the scattered-electron candidate and the hadronic final state, with the nominal beam
   four-momenta of `parameters.beam` and with sums formed in the head-on frame, as EICrecon does
   at the campaign's release. The **hadronic final state** of a selected event is every entry of
   `ReconstructedParticles` other than the candidate. A method yields no value for an event in
   which its formula is undefined: the hadronic final state is empty, or its E − p_z sum is not
   positive. In tables the methods are named by the entries of `parameters.methods`. The
   campaign's collections `InclusiveKinematicsElectron`, `InclusiveKinematicsJB`,
   `InclusiveKinematicsDA`, `InclusiveKinematicsSigma` and `InclusiveKinematicsESigma` are the
   reference that T2.1 validates the implementation against, and are used for nothing else.

10. **The two halves.** The files of each reconstructed sample, ordered by name, are assigned
    alternately to half A (even positions, counting from zero) and half B (odd positions).
    Everything that is chosen or derived — the method of each cell, the set of result bins, the
    correction factors — comes from half A alone. Half B is used only to test what half A
    produced. This avoids the correction being tested on the events it was tuned on.

11. **Purity and stability** of a cell, for a method, share a numerator: the weighted selected
    events that were generated in the cell and are reconstructed by that method in the same cell.
    Purity divides it by all selected events reconstructed in the cell; stability divides it by
    all selected events generated in the cell.

12. **The method of a cell** is the method with the highest purity in that cell in half A. Equal
    purities are resolved in favour of the method listed first in `parameters.methods`.

13. **A cell is a result bin** if all of the following hold, with the thresholds of
    `parameters.result_bins`: its lower Q² edge is at least `q2_guard_cells` cells above the
    lowest threshold of the samples; its y_c lies between `y_centre_min` and `y_centre_max`; and,
    for its method in half A, its purity is at least `purity_min`, its stability at least
    `stability_min`, and the number of unweighted selected events reconstructed in it at least
    `simulated_events_min`. The guard cells below the first result bin enter the response matrix,
    so that migration into the result bins from lower Q² is accounted for, and are never reported
    as results: the lowest sample is incomplete below its threshold and just above it
    (convention 2), so migration into the guard cells themselves is incomplete.

14. **The correction factor of a result bin** is the truth-level cross section of the cell
    divided by the cross section of selected events reconstructed in the cell by the cell's
    method, both from the same sample. The corrected cross section of a bin is its reconstructed
    cross section multiplied by its correction factor.

15. **The projected statistical uncertainty** of a result bin, relative, is the inverse square
    root of the expected number of selected reconstructed events: the reconstructed cross section
    of the bin, from both halves together, multiplied by
    `assumptions.integrated_luminosity`.

16. **A systematic shift** of a result bin for a variation is the corrected cross section with
    the variation applied to the reconstructed events and the nominal correction factors, divided
    by the nominal corrected cross section, minus one. Upward and downward variations are kept
    separately and signed.

17. **The hard scattering of an event is located by the links of the event record alone.** The
    *lepton line* is the chain of electrons of convention 1, from the beam electron to the
    scattered electron, and its *vertices* are the end vertices of those electrons. The
    *hard-scattering vertex* is the vertex of the lepton line that has an incoming particle
    besides the line's electron: the point at which the line meets the hadron side. No generator
    status code enters, so the definition does not depend on how a generator, or the converter
    that wrote the record, numbers the steps of an event. A photon is *emitted from the lepton
    line* if it is an outgoing particle of one of the line's vertices; what descends from such a
    photon is not counted again. The emission is *before* the hard scattering at a vertex that
    precedes the hard-scattering vertex along the line, *after* it at a vertex that follows, and
    *at* it when the photon leaves the hard-scattering vertex itself, where the record does not
    say which incoming particle radiated it. An event can belong to more than one of these three
    classes. An event whose lepton line does not have exactly one hard-scattering vertex is
    *unclassified* and belongs to none of them. This convention was written after the table of
    T0.2 had been produced once, on the smallest file of each sample, with the hard-scattering
    vertex identified as here; the pull request that added it records what had been seen.

## Layer 0: the truth level and its normalisation

Tier: generator. Inputs: the four `evgen_q2_*` datasets.

- **T0.1 — Truth-level kinematics from the event record.** Implement convention 1 for HepMC3
  events. Deliverable `truth_event_counts`: for each sample, the number of events, and the
  smallest and largest truth-level Q², x and y, and the fraction of events whose truth-level Q²
  is below the sample's `q2_min`. The quantity `max_fraction_below_threshold` is the largest of
  these fractions over the samples. It compares the kinematics of this plan with the variable the
  generator itself cut on: the two are not identical (convention 2), but an implementation that
  follows the wrong lepton puts far more events below threshold than the bound allows.

- **T0.2 — Radiation from the lepton line.** Implement convention 17. Deliverable
  `lepton_line_radiation`: for each sample, the number of events; the number and the fraction of
  events in which a photon is emitted from the lepton line before the hard scattering, after it,
  and at it, each class separately; the number and the fraction of unclassified events; and the
  fraction of events whose truth-level x exceeds one. No event is left out or stops the
  workflow for its classification: an unclassified event stays in the denominator of every
  fraction. It carries no criterion: it documents the level at which the result is defined.

- **T0.3 — Sample cross sections, weights, and the slice combination.** Implement conventions 2
  and 3. Deliverable `slice_weights`: for each sample, its cross section, its number of events,
  its event weight, and the Q² range it is used in. For each pair of adjacent samples, compare
  their cross sections as a function of Q² alone, summed over x, in the Q² intervals of the grid
  that lie in the upper sample's slice, where both samples have events, by a χ² over those
  intervals with simulation-statistical uncertainties; the quantity
  `slice_overlap_min_p_value` is the smallest of the resulting p-values. It tests that the samples
  are consistently normalised before one of them is discarded in each slice.

- **T0.4 — The truth-level cross section on the grid.** Implement conventions 4 to 6 on the
  combined sample. Deliverable `truth_cross_section`: for every cell, its edges and centres, the
  cross section, the reduced cross section, and the simulation-statistical uncertainty. The
  quantity `total_cross_section_pull` is the absolute difference between the sum of the cross
  sections of all cells, underflow and overflow included, and the cross section of the sample
  with the lowest threshold, divided by the simulation-statistical uncertainty of that
  difference. It tests that the combination neither loses nor duplicates cross section.

## Layer 1: the simulated sample and the scattered electron

Tier: simulation. Inputs: the four `reco_q2_*` datasets.

- **T1.1 — The truth level of the simulated events.** Implement convention 1 for the
  generator-particle collection of the reconstructed samples, apply conventions 2 to 5, and
  compare the truth-level cross section of every cell with that of T0.4. The simulated events
  are a subset of the generator-level sample, so the variance of the difference in a cell is the
  variance of the simulated-sample estimate minus that of the generator-level estimate. The
  quantity `simulated_truth_p_value` is the p-value of the χ² over all cells populated in both.
  Deliverable `simulated_truth_comparison`: the two cross sections and their difference per cell.
  It tests that the simulated subset is unbiased and that the two event-record interfaces agree.

- **T1.2 — Efficiency of electron identification.** Deliverable `electron_efficiency`: for
  every truth-level cell, the fraction of weighted events that are selected, and the fraction
  that are selected with a correctly identified candidate (conventions 7 and 8), each with its
  simulation-statistical uncertainty.

- **T1.3 — Misidentification.** Deliverable `electron_misidentification`: for every cell in the
  kinematics reconstructed by the electron method, the fraction of weighted selected events whose
  candidate is not correctly identified, with its simulation-statistical uncertainty.

## Layer 2: kinematic reconstruction

Tier: simulation.

- **T2.1 — The five methods, validated against EICrecon.** Implement convention 9. To validate
  the implementation, run it on EICrecon's own inputs instead of the candidate: as electron, the
  reconstructed particle that the event's `InclusiveKinematicsElectron` record points to as the
  scattered electron, and as hadronic final state, the particles that the event's
  `HadronicFinalState` record lists as its hadrons. Deliverable `kinematics_reproduction`: for
  each method and each of x, Q² and y, the number of events that have the corresponding EICrecon
  record and the fraction of them in which the value so computed agrees with that record within
  the relative tolerance `parameters.reproduction_tolerance`. The quantity
  `kinematics_reproduction_fraction` is the smallest of these fractions. It tests the formulas,
  the frame and the beam four-momenta on inputs that are identical by construction, so that any
  difference in the nominal analysis is due to the electron candidate alone.

- **T2.2 — Resolution.** Deliverable `kinematic_resolution`: for every truth-level cell, each
  method and each of x, Q² and y, the median of the ratio of reconstructed to truth-level value
  minus one, and half the width of the central interval containing the fraction
  `parameters.resolution_interval` of the weighted events. Medians and central intervals are
  used because the distributions have tails that make a mean and a standard deviation describe
  the tails rather than the core.

## Layer 3: migration and the result bins

Tier: simulation. Inputs: half A, except where half B is named.

- **T3.1 — Response matrices.** Deliverable `response_matrix`: for each method, the cross
  section of selected events as a function of truth-level cell and reconstructed cell, underflow
  and overflow cells included, together with the cross section of events generated in each cell
  that are not selected.

- **T3.2 — Purity and stability.** Deliverable `purity_stability`: for every cell and each
  method, the purity and the stability of convention 11 with their simulation-statistical
  uncertainties.

- **T3.3 — The method map and the result bins.** Apply conventions 12 and 13. Deliverable
  `result_bins`: for every cell, its method, the values entering each criterion of convention
  13, and whether it is a result bin. The quantity `result_bin_count` is the number of result
  bins. The quantity `result_bin_min_purity_half_b` is the smallest purity, evaluated on half B
  with the method chosen on half A, over the result bins; it tests that the choice of method did
  not select an upward fluctuation.

## Layer 4: correction and closure

Tier: simulation.

- **T4.1 — Correction factors.** Apply convention 14 to half A. Deliverable
  `correction_factors`: for every result bin, the correction factor and its
  simulation-statistical uncertainty.

- **T4.2 — Closure.** Apply the correction factors of T4.1 to the reconstructed cross sections
  of half B and compare the corrected cross sections with the truth-level cross sections of half
  B. Deliverable `closure`: per result bin, both cross sections and their difference divided by
  its simulation-statistical uncertainty, which includes that of the correction factor. The
  quantity `closure_p_value` is the p-value of the χ² over the result bins.

- **T4.3 — Dependence on the assumed cross section.** Reweight every event of half B by
  `(x / x_ref) ^ exponent`, with x the truth-level value and the two numbers from
  `parameters.stress_reweight`, correct the reweighted reconstructed cross sections with the
  unmodified factors of T4.1, and compare with the reweighted truth-level cross sections.
  Deliverable `stress_test`: per result bin, the ratio of corrected to truth-level reweighted
  cross section minus one. This is the bias a bin-by-bin correction incurs when the true cross
  section differs in shape from the simulated one, and it is the size of the systematic source
  `model_dependence`.

## Layer 5: projected uncertainties

Tier: simulation.

- **T5.1 — Statistical projection.** Apply convention 15. Deliverable
  `statistical_projection`: per result bin, the expected number of selected reconstructed events
  and the projected relative statistical uncertainty.

- **T5.2 — Systematic shifts.** For each entry of `systematics`, apply its `evaluation` and
  convention 16. The three detector sources vary an input of the reconstruction methods by the
  amount of the named entry of `assumptions`, upward and downward, and recompute the kinematics
  of every selected event with the implementation of T2.1: the energy of the scattered-electron
  candidate, its polar angle, and the energy of every particle of the hadronic final state.
  Deliverable `systematic_shifts`: per result bin and source, the upward and downward shifts.

- **T5.3 — The uncertainty summary.** Deliverable `uncertainty_summary`: per result bin, the
  projected statistical uncertainty, the larger magnitude of the two shifts of each systematic
  source, and their sum in quadrature. The table states for each source whether it is correlated
  across bins, from `systematics[].correlated`.

## Layer 6: results

Tier: simulation.

- **T6.1 — The result table.** Deliverable `reduced_cross_section`: per result bin, the edges
  and centres in x and Q², y_c, the method, the truth-level cross section and reduced cross
  section of T0.4, and the uncertainties of T5.3 as labelled relative errors. The header states
  the beam configuration, the campaign, the integrated luminosity and every entry of
  `assumptions`.

- **T6.2 — Figures.** Each drawn from the named table and nothing else. Deliverable
  `figure_kinematic_coverage`: the result bins in the x–Q² plane, marked by method, from
  `result_bins`. Deliverable `figure_reduced_cross_section`: the reduced cross section against Q²
  for each x, with projected statistical and total uncertainties, from `reduced_cross_section`.
  Deliverable `figure_uncertainty_breakdown`: the relative uncertainty from each source against
  Q² for each x, from `uncertainty_summary`.

- **T6.3 — The analysis note.** Deliverable `analysis_note`: a document, built by the workflow,
  that states the definitions of this plan, shows every deliverable above, and reports the value
  of every acceptance quantity beside its criterion.

## References

1. H1 and ZEUS Collaborations, *Combination of measurements of inclusive deep inelastic e±p
   scattering cross sections and QCD analysis of HERA data*, Eur. Phys. J. C 75 (2015) 580,
   arXiv:1506.06042.
2. F. Jacquet and A. Blondel, in *Proceedings of the Study of an ep Facility for Europe*,
   DESY 79/48 (1979) 391.
3. S. Bentvelsen, J. Engelen and P. Kooijman, in *Proceedings of the Workshop on Physics at
   HERA*, vol. 1 (1992) 23.
4. U. Bassler and G. Bernardi, *On the kinematic reconstruction of deep inelastic scattering at
   HERA: the Σ method*, Nucl. Instrum. Meth. A 361 (1995) 197.
5. U. Bassler and G. Bernardi, *Structure function measurements and kinematic reconstruction at
   HERA*, Nucl. Instrum. Meth. A 426 (1999) 583.
6. R. Abdul Khalek et al., *Science requirements and detector concepts for the Electron-Ion
   Collider: EIC Yellow Report*, Nucl. Phys. A 1026 (2022) 122447, arXiv:2103.05419.
