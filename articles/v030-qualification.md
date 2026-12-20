# Version 0.3.0 — qualified source and reproducibility

## Official v0.3.0 release

**Version 0.3.0 was officially published on GitHub on 19 December
2026.** The [latest published GitHub release is
v0.3.0](https://github.com/stefanosbalaskas/AquaTrajectories/releases/tag/v0.3.0),
tagged at the exact qualified commit. A version-specific archival DOI
and CRAN publication are not claimed. The preserved v0.2.2 CRAN
candidate is separate. This page provides the exact qualified source,
not a moving branch or a new biological-validation claim.

**R API**205 documented exports · 17 habitat additions

**Coverage**100.0000% · 8,768 instrumented records · zero gaps

**Cross-platform**Linux R-devel, Windows and macOS R release · zero
errors, warnings and notes

### Install the exact qualified source

``` r

install.packages("remotes")
remotes::install_github(
  "stefanosbalaskas/AquaTrajectories",
  ref = "v0.3.0"
)
library(aquaTrajectories)
packageVersion("aquaTrajectories")
```

The expected version is 0.3.0. The tag points to exact source commit
`fff8b9e13a3d7fb595f8f7554951514bdb610fc5`, which passed the ten
candidate workflows and 19 active checks in [PR
\#121](https://github.com/stefanosbalaskas/AquaTrajectories/pull/121/checks).
Two production-only jobs were intentionally skipped on the PR. Its Git
tree is identical to the merged [main source
35cc60f](https://github.com/stefanosbalaskas/AquaTrajectories/commit/35cc60fe45aee043deefaf72a7e555bac7f0c61a).
Subsequent website-only changes do not constitute a new measured
coverage run.

To reproduce the earlier research release, install historical
[v0.2.1](https://github.com/stefanosbalaskas/AquaTrajectories/releases/tag/v0.2.1)
instead. New habitat interfaces are not part of that tag.

### Reproducible engineering evidence

| Scope | Executed result | Original evidence |
|----|----|----|
| Source build and strict cross-platform R checks | One source tarball; 3 OS; zero E/W/N | [Run 50202543954](https://github.com/stefanosbalaskas/AquaTrajectories/actions/runs/50202543954) |
| Measured R coverage | 8,768 positive-count expression records in 76 R files | Same exact-source run |
| Habitat numerical oracles | Three operating systems passed | [Run 50202543888](https://github.com/stefanosbalaskas/AquaTrajectories/actions/runs/50202543888) |
| Engineering and scientific-safeguard gate | Passed | [Run 50202543917](https://github.com/stefanosbalaskas/AquaTrajectories/actions/runs/50202543917) |
| Website and browser | Passed | [Run 50202543862](https://github.com/stefanosbalaskas/AquaTrajectories/actions/runs/50202543862) |

CI artifacts may expire. See the [complete research closure
ledger](https://github.com/stefanosbalaskas/AquaTrajectories/blob/main/docs/V030_RESEARCH_CLOSURE.md).
Coverage is measured software execution, not empirical accuracy.

### Explore the new capabilities

[](https://stefanosbalaskas.github.io/AquaTrajectories/reference/aqt_habitat_scene.md)

Scene

#### Import and register

Framed point scenes, transformations and held-out spatial residuals.

[](https://stefanosbalaskas.github.io/AquaTrajectories/reference/aqt_habitat_body_reconstruct.md)

Anatomy

#### Reviewed body geometry

Reconstruct named keypoints with time and ray quality gates.

[](https://stefanosbalaskas.github.io/AquaTrajectories/reference/aqt_habitat_render_gaussians.md)

Visualization

#### CPU reference rendering

Bounded Gaussian previews and documented numerical assumptions.

### Optional Keypoint Draft interoperability

The [Keypoint Draft
guide](https://github.com/stefanosbalaskas/AquaTrajectories/blob/main/docs/KEYPOINT_DRAFT_INTEROP.md)
describes a separate Python environment, pinned upstream v0.9.1, and a
[five-landmark fish
template](https://github.com/stefanosbalaskas/AquaTrajectories/blob/main/research/keypoint_draft/fish-template.json).
The adapter preserves original image coordinates, visibility, hashes,
timestamps and review provenance. The paired route requires two
reviewers and two cameras, and computes a declared straight
snout-to-fork chord, not anatomical total length. It is not an R runtime
dependency.

The [offline
qualification](https://github.com/stefanosbalaskas/AquaTrajectories/actions/runs/50165972530)
used four actual upstream projects on synthetic images: 80 records,
three of four accepted synthetic pairs, 13 rejection cases, zero vision
API calls. Human independence and real fish annotation performance are
not authenticated by that test.

### Physical measurement boundary

The [cloud validation
article](https://stefanosbalaskas.github.io/AquaTrajectories/articles/cloud-validation.md)
retains the original real-image result: 48 CPU inferences, 5/6 bilateral
segmentation eligibility under the best tested configuration, 0/6
accepted physical-reference frames, and no length estimate. A separate
600-cloud synthetic study investigates PCA sensitivity to structured
depth contamination. Neither it nor the 6,000-coordinate CPU DLT oracle
establishes real underwater accuracy. CUDA numerical qualification was
not executed. Previously unused specimens were not acquired within the
declared transfer caps. The external BézierFusion schema audit found 390
undocumented 17-field rows, not verified anatomical coordinates.

### Publication and citation

The official published GitHub release is
[v0.3.0](https://github.com/stefanosbalaskas/AquaTrajectories/releases/tag/v0.3.0).
The original CI artifacts remain linked above. The historical [Zenodo
DOI 10.5281/zenodo.24262905](https://doi.org/10.5281/zenodo.24262905)
belongs to v0.1.1. Cite the exact source you used; no v0.3.0 DOI is
claimed. [Current citation
metadata](https://github.com/stefanosbalaskas/AquaTrajectories/blob/main/CITATION.cff).

[Complete function
atlas](https://stefanosbalaskas.github.io/AquaTrajectories/articles/function-atlas.md)
· [Research evidence
dashboard](https://stefanosbalaskas.github.io/AquaTrajectories/articles/research-evidence-dashboard.md)
· [Scientific
safeguards](https://stefanosbalaskas.github.io/AquaTrajectories/articles/capabilities-and-validation.md)
