# Reproducible Research v0.2.1 — source-to-report and M10 evidence

## Reproduce AquaTrajectories v0.2.1

For the current published v0.3.0 release and exact installation
instructions, see the [v0.3.0 qualification
guide](https://stefanosbalaskas.github.io/AquaTrajectories/articles/v030-qualification.md).
This article retains the independent v0.2.1 evidence unchanged.

**Official immutable source release:** [AquaTrajectories
v0.2.1](https://github.com/stefanosbalaskas/AquaTrajectories/releases/tag/v0.2.1),
published **23 November 2026**. The released analytical core accepts
externally supplied 2D/3D trajectories and does **not** require a video
detector or identity tracker. The complete source archive and
qualification evidence are attached to the release.

**Public R API**188 documented exported R functions

**Measured coverage**100.0000% instrumented R expressions · zero
uncovered

**Cross-platform source gate**Linux · Windows · macOS

The exact v0.2.1 source archive passed strict `R CMD check` without
errors, warnings or notes on all three operating systems. The measured
`covr` report recorded **100.0000% R executed-expression coverage** and
**zero uncovered expressions**; the release also qualified an
independently reproduced synthetic trajectory-to-report example and **24
workloads per OS** covering 2D/3D analysis. These are software-execution
tests, not fish-detection precision, biological identification or
calibrated underwater XYZ error rates.

### Scientific Core 2.0: the retained research-software foundation

| Workstream (introduced before v0.2.1) | Reusable interface and independent numerical evidence |
|:---|:---|
| 01 — Architecture | Unit-aware 2D/3D analysis without obligatory video; [PRs \#100–102](https://github.com/stefanosbalaskas/AquaTrajectories/pull/102) |
| 02 — Source-preserving QC2 | Original-row eligibility, exclusions, missingness and explicit policy sensitivity; [PR \#103](https://github.com/stefanosbalaskas/AquaTrajectories/pull/103) |
| 03 — Numerical checks | Known-answer and metamorphic testing; [PR \#104](https://github.com/stefanosbalaskas/AquaTrajectories/pull/104) |
| 04 — Publication visualization | Gap-aware figures, provenance and SVG/PDF/PNG/TIFF outputs; [PR \#105](https://github.com/stefanosbalaskas/AquaTrajectories/pull/105) |
| 05 — Research reproducibility | Versioned synthetic known-truth example, independent Python oracle and measured performance workloads; [PR \#106](https://github.com/stefanosbalaskas/AquaTrajectories/pull/106) |

The v0.2.1 tag also contains nine additional public evidence-safeguard
functions and strict coverage/boundary regression tests. Older v0.1.2
results remain historical milestones, not the historical v0.2.1
release’s version numbers.

### Reproduce the locked synthetic 17 rows example

The redistributable source fixture contains 17 rows for three
**invented** fish. It includes missing observations, a frame
discontinuity and an excessive displacement. The known correct answer is
**10 accepted adjacent movements totaling 10 cm**. Its unchanged input
SHA-256 is:

`b940aedc80b9ca0a2355b5fcc1912cc233ecf6318044bed4d7449ca7ee0be2bc`

| Invented track | Original rows | Eligible adjacent steps | Accepted distance |
|:---------------|--------------:|------------------------:|------------------:|
| 0001           |             5 |                       3 |              3 cm |
| 0002           |             6 |                       3 |              3 cm |
| 0003           |             6 |                       4 |              4 cm |
| **Total**      |        **17** |                  **10** |         **10 cm** |

From a checkout of the **exact v0.2.1 tag**, with R, Python 3 and the R
package dependencies installed:

``` sh
git clone --branch v0.2.1 --depth 1 https://github.com/stefanosbalaskas/AquaTrajectories.git
cd AquaTrajectories
R CMD INSTALL .
Rscript scripts/release05_example.R release05-example
python scripts/release05_verify.py --out release05-example
```

The R example writes an original-row QC ledger, publication graphics,
SHA-256 inventory, explanatory report and source-to-figure links. The
independent Python standard-library verifier re-derives the known
movement and inspects exported evidence, without calling R. Use **new
output directories** when rerunning. This is a synthetic software
example; it does not validate real fish trajectories.

### M10: exact-v0.2.1 numerical replay on frozen real inputs

A separately conducted M10 audit installed the exact published v0.2.1 R
archive in an isolated Windows R library and reran the **R analytical
components** of historical M07–M08 using source-hash-verified frozen
five-sequence BrackishMOT tables and the previously archived
reference-matching ledger. It obtained **65/65 R–Python numerical
comparisons**: 59 matching finite values and six mutually undefined
values. This exact-version check supports **numerical reproducibility
conditional on those frozen inputs**, not fresh inference from original
footage.

The recorded analysis contains 6,621 publisher fish-reference
observations and 2,830 external-model track rows. At the primary IoU
0.50 threshold, 374/6,621 published positions matched a track output and
265/6,498 original adjacent reference steps retained a matched
continuous model ID. Conditional position and step errors among these
matches cannot be generalized to unseen fish positions or interpreted as
whole-school biological accuracy.

Read the [bounded M10 evidence
summary](https://github.com/stefanosbalaskas/AquaTrajectories/blob/main/docs/M10_ANALYTICAL_V021_REPLAY_SUMMARY.md)
and [M08 source-based
protocol](https://github.com/stefanosbalaskas/AquaTrajectories/blob/v0.2.1/docs/BRACKISH_MEASUREMENT_VALIDATION_M08.md).
The full original video, annotations and external detector weights are
not redistributed with the site. An independent scientist must acquire
the original data under the source’s licence terms to reproduce the
complete reference-conditional study.

### Performance evidence and limitations

The release ran **24 workloads per OS**, including 2D/3D trajectory path
summaries, group geometry, source-row QC and publication figure
specifications. Actual benchmark elapsed times and memory allocations
depend on the runner environment. A historical v0.1.2 benchmark
recorded, for example, 20,000-row 2D group geometry medians of 3.2856
seconds (Linux), 2.2616 seconds (Windows) and 2.0713 seconds (macOS);
these are **not controlled platform comparisons** and are **not claimed
as newly collected v0.2.1 run times**. Allocated R memory is not maximum
process-resident memory.

For source-specific performance measurement, consult the [historical
v0.2.1 qualification evidence
archive](https://github.com/stefanosbalaskas/AquaTrajectories/releases/tag/v0.2.1).
For the earlier numerical source fixture and historical benchmark
methodology, see the [v0.1.2 Release05
protocol](https://github.com/stefanosbalaskas/AquaTrajectories/blob/v0.1.2/docs/RELEASE05_REPRODUCIBLE_RESEARCH.md).

### Evidence, versions and citation

- [Official v0.2.1 source archive, checksums and cross-platform
  qualification](https://github.com/stefanosbalaskas/AquaTrajectories/releases/tag/v0.2.1)
- [Historical package citation
  metadata](https://github.com/stefanosbalaskas/AquaTrajectories/blob/v0.2.1/CITATION.cff)
- [Research evidence
  dashboard](https://stefanosbalaskas.github.io/AquaTrajectories/articles/research-evidence-dashboard.md),
  [validation
  matrix](https://stefanosbalaskas.github.io/AquaTrajectories/articles/capabilities-and-validation.md),
  [scientific
  status](https://stefanosbalaskas.github.io/AquaTrajectories/articles/scientific-status.md)
- [Website build and Chromium-based browser
  qualification](https://github.com/stefanosbalaskas/AquaTrajectories/actions/workflows/pkgdown-research-portal.yml)

**Release boundary:** the historical Zenodo DOI
[10.5281/zenodo.24262905](https://doi.org/10.5281/zenodo.24262905)
belongs to **v0.1.1**, not v0.2.1. GitHub publication does not imply
CRAN availability or journal acceptance.

**Scientific boundary:** neither the synthetic examples nor the bounded
real-source numerical replay establish independently verified persistent
fish identities, general fish detection accuracy, physically surveyed
underwater XYZ error, externally calibrated uncertainty coverage,
stress/welfare diagnoses, treatment causality or hardware safety.
