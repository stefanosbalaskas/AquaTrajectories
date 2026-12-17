# Development integration: habitat and cloud-validation evidence

## Version boundary
The released version remains [v0.2.1](https://github.com/stefanosbalaskas/AquaTrajectories/releases/tag/v0.2.1). The v0.2.2 CRAN resubmission candidate is preserved on `cran/resubmission-0.2.2` at 48a4b6a4e537c2299da7c2001fb8a789f86edc47, which has an identical file tree to the pre-integration main commit 07d6aa18e7bb7813a6ac461d69ccf5ebeae4054a. This integration is development version 0.3.0.9000 (205 documented exports), not a CRAN submission or a new released version. The historical v0.2.2 source qualification remains reproducible on its own ref; the development candidate requires its own cross-platform R checks and measured coverage. Released v0.2.1 coverage does not transfer to new code.

## Evidence ledger
- [Original FishSizing pilot, run 49893760570](https://github.com/stefanosbalaskas/AquaTrajectories/actions/runs/49893760570): 0/6 accepted stereo frames. Preserve as a negative experiment.
- [Encoding audit, run 49906328593](https://github.com/stefanosbalaskas/AquaTrajectories/actions/runs/49906328593): source prefix establishes left GBRG8 and right RGGB8.
- [Paired Bayer diagnostic, run 49936765226](https://github.com/stefanosbalaskas/AquaTrajectories/actions/runs/49936765226): 48 actual CPU inferences on six pairs from one recording, one specimen. Eligible bilateral pairs A/B/C/D: 2/6, 2/6, 3/6, 5/6. Colour correction alone did not increase bilateral eligibility. Not labelled detection accuracy.
- [Frozen configuration D stereo experiment, run 49939829280](https://github.com/stefanosbalaskas/AquaTrajectories/actions/runs/49939829280): source c0c489b79b7d50226e50818d9e77f689e017dc4d. All 12 prior segmentation categories reproduced. Five pairs passed stereo support but failed the longitudinal-axis elevation gate; one pair failed segmentation. **Zero accepted frames**, no physical extent estimate, and no native R parity on accepted real-image points. Numerical triangulation qualification on known-answer fixtures is separate.
- The paired and stereo artifact ZIP SHA-256 values were independently verified: ee2624747e3a51345b47243da2909f1dc2d7567d0a0dcc6043195a5e2274cc26 and 39d7ae774d7b8573c697b523b8d5e6135a7e560c3e6d4db81c961b6d2b61c4bf respectively. GitHub artifacts may expire; the compact findings and source provenance are recorded here. No raw image, weights, or source recording redistribution.

| Prefix frame | Stereo supported points | Left mask support | Decision |
|---|---:|---:|---|
| 0 | 1073 | 76.32% | Axis elevation >30 degrees |
| 1 | 1155 | 75.79% | Axis elevation >30 degrees |
| 2 | 1479 | 76.55% | Axis elevation >30 degrees |
| 3 | 2080 | 82.38% | Axis elevation >30 degrees |
| 4 | 2610 | 84.25% | Axis elevation >30 degrees |
| 5 | NA | NA | Bilateral segmentation failed |

The manual 31.5 cm anatomical reference is not equivalent to robust PCA extent. There is only one independent specimen. These findings do not establish physical underwater accuracy, independent exposure synchronization, biological generalization or welfare effects. Further exploratory diagnosis should quantify axis orientation and depth variation without changing the historical gate; prospective validation requires unused specimens and independently reviewed physical endpoints.

## Reproduction and safeguards
See [habitat development](HABITAT_V030_DEVELOPMENT.md), [cloud validation](../research/cloud_validation/README.md), [Bayer recovery](../research/bayer_recovery/README.md), and [stereo protocol](../research/bayer_recovery/STEREO_PROTOCOL.md). Research scripts are excluded from the R source archive via .Rbuildignore. Network-heavy jobs stay opt-in on the research ref. No automatic release/tag or CRAN upload is part of integration.
