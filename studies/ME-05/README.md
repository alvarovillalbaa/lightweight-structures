# ME-05 · Load phase and a lightweight cantilever

**Does preserving the phase of loads change an equal-mass bracket choice?**

Both the independent-peak screen and the phase-preserving design selected **17 mm width** at 300 mm² area. Both gave a worst held-out fourth-power stress-range index of **611.50**, against **642.01** for the continuous square reference. The data support no preference between the two grid methods.

## What was measured

The [ME-02 fixture](ME-02.json) supplies 12 periodic normal and suspension loads. The dynamic part of the tyre reaction and the dynamic suspension force act along assumed perpendicular axes on an 80 mm cantilever. This mapping is a test of phase sensitivity. It does not reconstruct the forces in an actual upright.

Candidate widths use a 1 mm grid. Height maintains fixed area and each second moment must exceed or equal 3800 mm⁴. The reference square has width √300 mm and lies between grid points. Independent sizing minimizes the maximum sum of separate bending amplitudes. Paired sizing minimizes the sum of (stress range / 100 MPa)⁴ for eight lower-frequency cycles, retaining the relative phase at each corner. Four 11.4 Hz blocks and three load factors give 12 challenge cases per design.

An independent bound compares 48 sampled extrema to the continuous first harmonic, including the possible intersample peak. This check exploits the sinusoidal loads. The index omits an S–N curve, material, joints, mean stress and variable-amplitude cycle counting. Its magnitude has no service-life meaning. A useful next test would compare equal objectives with and without phase information using measured multiaxial histories.

## Scope and reproducibility

The [fatigue load-model discussion](https://www.osti.gov/servlets/purl/266874#page=42) illustrates why stress ranges and cycle histories matter. No material data were transferred.
All values are explicit study assumptions or synthetic outputs. Held-out conditions were excluded from selection. They were visible to the author.

[Study protocol](protocol.json) · [Calculation](run.py) · [First result and case records](result.json)

Run `python3.12 -B run.py --verify` in this directory. The standard-library runner recomputes the cases and checks exact JSON bytes, including source, protocol and input hashes. The original runtime was CPython 3.12.14. A different math library can change the last digits. Preserve any discrepancy for investigation. The capture option uses exclusive creation to protect the initial record.
