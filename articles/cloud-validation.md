# Cloud validation and habitat development

## Development research evidence

**Evidence snapshot: 18 December 2026.** This page documents the
development series 0.3.0.9000 and subsequent engineering release
candidate 0.3.0. It is not a new release, CRAN acceptance, or biological
validation claim. The immutable [v0.2.1
release](https://github.com/stefanosbalaskas/AquaTrajectories/releases/tag/v0.2.1)
remains the recommended released software. The [v0.2.2 CRAN
candidate](https://github.com/stefanosbalaskas/AquaTrajectories/tree/cran/resubmission-0.2.2)
is preserved separately.

**Development API**205 documented exports · 17 habitat additions

**Measured coverage**100.0000% · 8,768 instrumented records · zero gaps

**Physical-reference pilot**0/6 accepted frames · no length estimate

### 1. Software evidence versus scientific evidence

The exact integration source
[7c46f61](https://github.com/stefanosbalaskas/AquaTrajectories/commit/7c46f61c0fd018a9834396bd8ebaffa9a8215b57)
passed the [strict instrumented coverage
workflow](https://github.com/stefanosbalaskas/AquaTrajectories/actions/runs/50020684596).
The measured evidence comprises 8,768 instrumented records across 76 R
files, including 837 records in the five new habitat R files. There were
zero uncovered expressions. These numbers refer to that source, not a
future commit or the historical released version. See [integration
checks](https://github.com/stefanosbalaskas/AquaTrajectories/pull/119/checks)
for the complete qualification state.

The new habitat interfaces support point-scene interoperability,
registration with holdout residuals, proximity, Gaussian previews and
reviewed anatomical geometry. Start with the [17-function habitat
reference](https://stefanosbalaskas.github.io/AquaTrajectories/reference/aqt_habitat_scene.md),
the [complete development function
atlas](https://stefanosbalaskas.github.io/AquaTrajectories/articles/function-atlas.md),
or the [habitat development
protocol](https://github.com/stefanosbalaskas/AquaTrajectories/blob/development/habitat-v030/docs/HABITAT_V030_DEVELOPMENT.md).
No independent underwater geometry, rendering, biological identity or
welfare validation is implied.

### 2. FishSizing: paired real-image segmentation experiment

A fixed 32 MiB recording prefix contained seven complete messages per
stereo camera. Six consecutive left frames were paired using source
header timestamps. The left camera uses GBRG8 and the right RGGB8. The
same six pairs were evaluated under four configurations (48 actual CPU
inferences), using the same pretrained checkpoint and confidence
threshold.

![Bilateral segmentation eligibility in six stereo pairs: A 2, B 2, C 3,
D 5.](../cloud-validation-eligibility.svg)

Bilateral segmentation eligibility in six stereo pairs: A 2, B 2, C 3, D
5.

| Configuration | Eligible images | Eligible stereo pairs |
|:---|---:|---:|
| A: original decoding, direct rectification, 640 | 8/12 | 2/6 |
| B: Bayer correction, direct rectification, 640 | 7/12 | 2/6 |
| C: Bayer correction, full rectification, 640 | 9/12 | 3/6 |
| D: Bayer correction, full rectification, 1024 | 11/12 | 5/6 |

Colour correction alone did not increase bilateral eligibility; the
combined processing changes had the highest observed eligibility in this
recording. The experiment is exploratory, unlabelled, and contains only
one independent specimen. Eligibility is not detection precision,
recall, or anatomical accuracy.

[Encoding
evidence](https://github.com/stefanosbalaskas/AquaTrajectories/actions/runs/49906328593)
· [Paired inference
workflow](https://github.com/stefanosbalaskas/AquaTrajectories/actions/runs/49936765226)
· [Independent source-linked
verifier](https://github.com/stefanosbalaskas/AquaTrajectories/blob/research/cloud-validation-v030/research/validation_closure/verify_bayer.cjs)

### 3. Physical-reference experiment: retain the negative result

Configuration D was frozen before stereo measurement. All 12
segmentation categories reproduced; five pairs passed stereo-support
gates, but their longitudinal axes exceeded the 30-degree optical-axis
tilt limit (angle from the rectified image plane; not elevation relative
to gravity). Frame 5 failed bilateral segmentation.

| Left ordinal | Supported 3D points | Left mask stereo support | Final decision |
|---:|---:|---:|:---|
| 0 | 1,073 | 76.32% | Optical-axis tilt \>30 degrees |
| 1 | 1,155 | 75.79% | Optical-axis tilt \>30 degrees |
| 2 | 1,479 | 76.55% | Optical-axis tilt \>30 degrees |
| 3 | 2,080 | 82.38% | Optical-axis tilt \>30 degrees |
| 4 | 2,610 | 84.25% | Optical-axis tilt \>30 degrees |
| 5 | NA | NA | Segmentation rejected |

**No frame was accepted.** No robust PCA extent or comparison with the
manual anatomical 31.5 cm reference was produced. Native R parity on
accepted real-image points was not executed. The known-answer numerical
triangulation tests are separate from physical validation.

The recording is Dataset A, Fish 0, post-mortem simulated swimming. The
six repeated observations do not constitute six independent animals.
Header timestamp agreement is not independently measured exposure
synchronization. The original spaced-frame negative pilot is also
preserved.

[Original
pilot](https://github.com/stefanosbalaskas/AquaTrajectories/actions/runs/49893760570)
· [Frozen stereo
experiment](https://github.com/stefanosbalaskas/AquaTrajectories/actions/runs/49939829280)
·
[Protocol](https://github.com/stefanosbalaskas/AquaTrajectories/blob/research/cloud-validation-v030/research/bayer_recovery/STEREO_PROTOCOL.md)

### 4. Reproducibility and download boundary

The research workflows run on hosted infrastructure with bounded
acquisition. The verified recording prefix SHA-256 is
`6f0d32608b5754389215934e09fcfb5fc0c43cedd932baed09f9a005351dd07e`. The
actual range transfer was 35,390,465 bytes with zero retries. This
validates the selected prefix, not the complete recording or archive.

| Evidence artifact | SHA-256 |
|:---|:---|
| Paired segmentation | `ee2624747e3a51345b47243da2909f1dc2d7567d0a0dcc6043195a5e2274cc26` |
| Stereo experiment | `39d7ae774d7b8573c697b523b8d5e6135a7e560c3e6d4db81c961b6d2b61c4bf` |
| Integration coverage | `782f59aa4a62c2c40c408da886233fd8d5aedcddc54d2a4a8335ed01c255cfd0` |

GitHub Actions evidence downloads may expire; scripts, source hashes and
compact results remain documented. No source footage, pretrained weights
or raw point clouds are redistributed on this website. The next
scientific step is independent physical measurement with previously
unused specimens and reviewed anatomical endpoints, not tuning the
original thresholds to obtain a favourable result.

[Released-software evidence
dashboard](https://stefanosbalaskas.github.io/AquaTrajectories/articles/research-evidence-dashboard.md)
· [Development evidence
ledger](https://github.com/stefanosbalaskas/AquaTrajectories/blob/integration/v030-main-20261217/docs/V030_CLOUD_INTEGRATION.md)

### 5. Research closure and optional annotation interchange

Subsequent bounded research produced a CPU DLT oracle (6,000 coordinate
comparisons), a 600-cloud synthetic depth-contamination experiment, a
two-reviewer anatomical chord contract, and an executed [Keypoint Draft
interoperability
qualification](https://github.com/stefanosbalaskas/AquaTrajectories/actions/runs/50165972530)
using four actual upstream projects on synthetic images. No real fish
annotation performance or CUDA qualification is implied. A replay of
rejected stereo geometry was blocked by a remote range timeout; neither
selected unused specimen could be accessed within the nested ZIP cap.
The final [BézierFusion annotation
audit](https://github.com/stefanosbalaskas/AquaTrajectories/actions/runs/50201790879)
matched 159 image/depth/label sets, but found 390 undocumented 17-field
rows rather than the stated 13-field format. No metric reconstruction
was attempted.

The bounded research phase is closed. Consult the [final evidence
register](https://github.com/stefanosbalaskas/AquaTrajectories/blob/release/v0.3.0-candidate/docs/V030_RESEARCH_CLOSURE.md)
and [Keypoint Draft usage
guide](https://github.com/stefanosbalaskas/AquaTrajectories/blob/release/v0.3.0-candidate/docs/KEYPOINT_DRAFT_INTEROP.md).
Independent physical validation remains future research, not a software
certification claim.
