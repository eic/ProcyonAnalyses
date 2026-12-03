# Project-wide conventions

These conventions hold in every Procyon analysis unless a plan overrides one explicitly, in its
own conventions section, naming the convention it replaces. They exist so that two analyses can be
compared without first reconciling them. A plan adds what is specific to its observable; it does
not restate these.

## Units

1. Energies, momenta and masses are in GeV with c = 1. Lengths are in mm, times in ns, angles in
   rad. These are the units of the EDM4hep and EDM4eic data models, so no conversion is applied on
   reading.
2. Cross sections are in pb and integrated luminosities in fb⁻¹, unless the table says otherwise
   in its header. A conversion factor between the two appears once, named, never as a bare
   `1000`.
3. Every numerical column of a result table declares its unit. A dimensionless quantity declares
   an empty unit rather than omitting it.

## Frames and beams

4. **The detector frame** is the frame of the event record: right-handed, with the hadron beam
   travelling towards +z and the electron beam along −z. The beams cross at an angle of 25 mrad in
   the x–z plane, the hadron beam carrying negative p_x (the `xAngle=-0.025` of the campaign file
   names).
5. **The head-on frame** is the frame, reached from the detector frame by the boost and rotation
   that EICrecon's inclusive-kinematics algorithms apply, in which the two beams are collinear
   along z with the hadron beam towards +z. Any quantity defined with respect to the beam axis — a
   polar angle, a transverse momentum, a sum of E − p_z over the hadronic final state — is
   evaluated in the head-on frame. Quantities built only from Lorentz invariants need no frame.
6. **Polar angles** are measured from +z, the hadron direction. An electron scattered through a
   small angle therefore has a polar angle close to π.
7. **Truth-level beam four-momenta are taken event by event from the event record**, never from
   the nominal beam energies: the campaign samples carry beam-energy spread, divergence and the
   crossing angle, and a nominal beam would misplace every event.
8. **Reconstructed-level beam four-momenta are the nominal ones of the beam configuration**
   (energies and crossing angle), since that is what a measurement has.

## Kinematic variables

With `k` and `k′` the four-momenta of the incoming and scattered lepton, `P` that of the incoming
hadron, `M` its mass, and `q = k − k′`:

| Symbol | Name in code and tables | Definition |
| --- | --- | --- |
| Q² | `Q2` | −q² |
| x | `x` | Q² / (2 P·q) |
| y | `y` | (P·q) / (P·k) |
| W² | `W2` | (P + q)² |
| ν | `nu` | (P·q) / M |
| s | `s` | (k + P)² |

9. These are the definitions. No mass is neglected in them; an approximation such as Q² = s x y
   is a statement to be derived where it is used, with its neglected terms named.
10. Semi-inclusive variables follow the Trento conventions (A. Bacchetta, U. D'Alesio, M. Diehl,
    C. A. Miller, Phys. Rev. D 70 (2004) 117504): `z` = (P·P_h)/(P·q); `PhT` the hadron's
    transverse momentum with respect to the virtual-photon direction in the target rest frame or
    any frame reached from it by a boost along that direction; `phi_h` and `phi_S` the azimuthal
    angles of the hadron and of the target spin about the virtual-photon direction, measured from
    the lepton scattering plane.
11. A plan that uses a reconstruction method for these variables (electron, Jacquet–Blondel,
    double-angle, Σ, eΣ) names the method; a table column carries the method as a suffix
    (`x_electron`, `Q2_da`).

## Truth level

12. A **final-state particle** is one with generator status 1. A **beam particle** is one with
    generator status 4.
13. The **scattered lepton** is the final-state lepton of the beam lepton's flavour that descends
    from the beam lepton through the generator record's parent–daughter links. It is never
    identified by a kinematic heuristic such as "the highest-energy electron".
14. Leptons are **bare** by default: no photon is recombined with a lepton. A plan that uses
    dressed leptons states the recombination rule.
15. A plan whose observable depends on which weakly decaying hadrons count as stable says which.

## Cross sections and uncertainties

16. A differential cross section in a table is **bin-averaged**: the cross section integrated over
    the bin divided by the bin's volume in the variables it is differential in. A bin-centre
    correction is never applied silently; where a plan wants one it is a target of its own.
17. **Statistical uncertainties of weighted samples** use the sum of squared weights. The
    statistical uncertainty of a simulated sample (its finite size) and the projected statistical
    uncertainty of a measurement at a stated luminosity are different quantities, reported in
    different columns.
18. **Each systematic source is a separate, labelled uncertainty**, with its up and down
    variations kept separately and signed. A total is a derived column; it never replaces the
    breakdown. The table says for each source whether it is correlated across bins.
19. **A projected statistical uncertainty** for integrated luminosity `L` is computed from the
    expected number of selected events at that luminosity. The luminosity is a pinned number in
    `analysis.yaml` and is printed with every result that depends on it.

## Reproducibility

20. **Every stochastic step takes its seed from the workflow configuration.** No step seeds from
    the clock, the process identifier or the hardware.
21. **Sample splits are deterministic functions of the input**, such as the position of a file in
    the name-ordered list of the dataset, never a random draw.
22. **Result tables use the HEPData YAML table format**, one file per table, with
    `independent_variables` and `dependent_variables`, units in the headers and labelled errors.
    A figure is drawn from a table and from nothing else.
