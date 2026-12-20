<div align="center">

<img src="man/figures/logo.png" alt="AquaTrajectories hexagonal package logo" width="220">

# AquaTrajectories

**Aquatic movement science · From video observations to reproducible research**

An open-source **R-first scientific-analysis and visualization package for trajectories that researchers already have**: unit-aware 2D/3D movement, trajectory quality control, schooling geometry, functional and statistical methods, conditional uncertainty, publication figures and reproducibility. Optional Python video/tracker adapters are available but **no detector, tracker or video file is required to use the analytical core**.

[![R](https://img.shields.io/badge/R-%E2%89%A5%204.1.0-276DC3?logo=r&logoColor=white)](DESCRIPTION)
[![Official release](https://img.shields.io/badge/release-v0.3.0-169D91)](https://github.com/stefanosbalaskas/AquaTrajectories/releases/tag/v0.3.0)
[![Zenodo v0.3.0 DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25429639.svg)](https://doi.org/10.5281/zenodo.25429639)
[![License](https://img.shields.io/badge/license-MIT-177D82)](LICENSE)
[![Development API](https://img.shields.io/badge/API-205%20R%20functions-147F97)](NAMESPACE)
[![Site](https://img.shields.io/badge/docs-pkgdown%20website-1E647F)](https://stefanosbalaskas.github.io/AquaTrajectories/)

**[Evidence safeguards (main)](docs/EVIDENCE_SAFEGUARDS_V1.md)** · **[Zenodo v0.3.0 DOI](https://doi.org/10.5281/zenodo.25429639)** · **[GitHub v0.3.0 release](https://github.com/stefanosbalaskas/AquaTrajectories/releases/tag/v0.3.0)** · **[Cite this software](CITATION.cff)** · **[Documentation website](https://stefanosbalaskas.github.io/AquaTrajectories/)** · **[R reference](https://stefanosbalaskas.github.io/AquaTrajectories/reference/index.html)** · **[Research articles](https://stefanosbalaskas.github.io/AquaTrajectories/articles/index.html)** · **[Interactive synthetic explorer](https://stefanosbalaskas.github.io/AquaTrajectories/synthetic-explorer.html)** · **[Release](https://github.com/stefanosbalaskas/AquaTrajectories/releases)**

</div>

> [!NOTE]
> **Official [v0.3.0 release](https://github.com/stefanosbalaskas/AquaTrajectories/releases/tag/v0.3.0) (205 documented R exports):** Published 19 December 2026 at the exact qualified source commit `fff8b9e13a3d7fb595f8f7554951514bdb610fc5`. Habitat interoperability and exploratory cloud-validation workflows extend the historical v0.2.1 release. The v0.2.2 CRAN candidate remains on `cran/resubmission-0.2.2`. The FishSizing stereo pilot retained zero of six frames; no physical fish-length accuracy is established. See the [development evidence and limitations](docs/V030_CLOUD_INTEGRATION.md).

> [!NOTE]
> **Historical research-software release v0.2.1: source-qualified code and an independently reproducible synthetic trajectory-to-report example (not biological validation).** [v0.2.1 Zenodo DOI: 10.5281/zenodo.24460617](https://doi.org/10.5281/zenodo.24460617) · [Versioned GitHub release](https://github.com/stefanosbalaskas/AquaTrajectories/releases/tag/v0.2.1) · [Citation metadata](CITATION.cff).

## v0.3.0 engineering qualification and research evidence

The exact 0.3.0 candidate passed 19 active checks and ten workflows and was merged without changing its Git tree. [Version-specific qualification and installation](https://stefanosbalaskas.github.io/AquaTrajectories/articles/v030-qualification.html). See the [complete research closure and evidence register](docs/V030_RESEARCH_CLOSURE.md) and [optional Keypoint Draft interoperability guide](docs/KEYPOINT_DRAFT_INTEROP.md). These research scripts remain outside the R package archive. Independent physical accuracy and CUDA validation are not established. The latest published version is v0.3.0. The version-specific archival DOI is [10.5281/zenodo.25429639](https://doi.org/10.5281/zenodo.25429639).

| Research milestone | Verified outcome |
|:--|:--|
| Development R API | 205 documented exports, 17 habitat additions |
| Exact integration source `7c46f61` | 100.0000% instrumented expression coverage; zero uncovered records |
| Real-image paired CPU inference | 48 calls; bilateral eligibility 2/6 → 5/6 under combined changes |
| Frozen physical-reference stereo pilot | 0/6 accepted; no anatomical length estimate |

**[Development research page](https://stefanosbalaskas.github.io/AquaTrajectories/articles/cloud-validation.html)** · **[Source evidence and limitations](docs/V030_CLOUD_INTEGRATION.md)** · **[Development function atlas](https://stefanosbalaskas.github.io/AquaTrajectories/articles/function-atlas.html)** · **[Integration checks](https://github.com/stefanosbalaskas/AquaTrajectories/pull/119/checks)**.

Historical v0.2.1 evidence remains distinct from the v0.3.0 qualification. The v0.2.2 CRAN candidate is preserved on its own branch. These same-specimen segmentation and geometry results do not establish independently validated fish-length accuracy.

> [!IMPORTANT]
> **Scientific accuracy and welfare claims require independent validation.** Implemented software and synthetic checks do **not** establish independently verified fish identities, real-video accuracy across species, physically calibrated underwater XYZ accuracy, biological welfare or stress states, empirically validated joint uncertainty, or safe hardware actuation. The video runner requires **externally supplied fish-trained weights**; multiview workflows require measured calibration, clock evidence and justified correspondences. Read the [scientific roadmap](docs/SCIENTIFIC_ROADMAP.md) and [release audit](docs/RELEASE_CANDIDATE_0_1_0.md).

> [!NOTE]
> **The research documentation website is live:** [AquaTrajectories documentation](https://stefanosbalaskas.github.io/AquaTrajectories/). CRAN submission qualification is underway; the package is **not yet on CRAN**. Until CRAN accepts a source package, install the official tagged GitHub release below.

> [!NOTE]
> **v0.2.1 exact-source qualification:** 188 exported R functions; 100.0000% instrumented R coverage with zero uncovered expressions; strict `R CMD check` on Linux, Windows and macOS. The separate **M10 historical M07–M08 R analytical replay** on Windows passed 65/65 R–Python comparisons (59 matching finite values, six matching undefined values) against frozen BrackishMOT analytical inputs. This did **not** rerun video inference or independently certify biological identity, physical timing, underwater XYZ or fish welfare. [Release evidence](https://github.com/stefanosbalaskas/AquaTrajectories/releases/tag/v0.2.1) · [M10 scope and methods](docs/M10_ANALYTICAL_V021_REPLAY_SUMMARY.md).

## In the v0.2.1 release — evidence safeguards for defensible trajectory research

The eight-part scientific-safeguards upgrade was merged in [PR #109](https://github.com/stefanosbalaskas/AquaTrajectories/pull/109) and is included in the **official v0.2.1 release**: **188 documented R exports in 15 reference categories**, including nine evidence functions. Version v0.1.2 (179 exports) remains an immutable historical release.

| Scientific concern | Implemented safeguard |
| :--- | :--- |
| **Analysis choices change an answer** | `aqt_compare_specifications()` compares pooled, fragment-, track- and time-window-weighted estimates, with denominators and sign-reversal flags. |
| **Axes have incompatible units** | `aqt_measurement_contract()` distinguishes pixels and source-reported measurements from calibrated XYZ; `aqt_source_3axis_preview()` offers display-only mixed-axis figures. |
| **Pseudoreplication and unsupported inference** | `aqt_inference_readiness()` distinguishes recording, fragment, verified animal and independently replicated tank evidence. |
| **Unequal spatial coverage** | `aqt_spatial_support()` checks common-grid, equal-window comparisons and minimum observation support. |
| **Image-geometry confounding** | `aqt_geometry_bias_audit()` reports descriptive relationships with box geometry, position and confidence. |
| **Apparent effects arise without intervention** | `aqt_placebo_boundaries()` checks within-recording contrasts without mislabelling them as independent hypothesis tests. |
| **Figures lose their interpretive caveats** | `aqt_evidence_report()` and `aqt_evidence_export()` create cautious, source-linked summaries, outputs and SHA-256 manifests. |
| **Examples break across environments** | The synthetic regression example is qualified through R scripts and R Markdown rendering on Windows, Linux and macOS. |

**[Methods, assumptions and synthetic worked example](docs/EVIDENCE_SAFEGUARDS_V1.md)** · **[Evidence functions in the R reference](https://stefanosbalaskas.github.io/AquaTrajectories/reference/index.html)** · **[Merged implementation and tests (PR #109)](https://github.com/stefanosbalaskas/AquaTrajectories/pull/109)**

To use the **published v0.2.1 evidence functions**, install the immutable tag:

```r
remotes::install_github("stefanosbalaskas/AquaTrajectories", ref = "v0.2.1")
library(aquaTrajectories)
stopifnot(as.character(packageVersion("aquaTrajectories")) == "0.2.1")
source(system.file("examples", "evidence_guardrails.R",
                   package = "aquaTrajectories"))  # SYNTHETIC data
```

**Scope:** these safeguards identify sensitivity, inadequate support and measurement limitations; they do not authenticate fish identities, validate physical 3D measurements, or establish feeding causality. No original SmartFish research workbooks, video, proprietary results or manuscript were published.

## Explore the toolkit

| Research workflow | Included analysis and interfaces | Research guide |
| :--- | :--- | :--- |
| **Video to observations** | Native fish-track objects, PyAV/YOLO/ByteTrack runner contract, original frame PTS, imports, provenance and annotation plans | [Video integration](docs/PYAV_YOLO_BYTETRACK_RUNNER.md) · [Tracker formats](docs/MOT_FRAME_PTS_INGESTION.md) |
| **Multiview and underwater 3D** | Stereo rig and clock checks, refraction-aware reconstruction and reviewable cross-camera geometric hypotheses | [Refractive tracks](docs/REFRACTIVE_TRACK_RECONSTRUCTION.md) · [Flat-port optics](docs/FLATPORT_CAMERA_GEOMETRY.md) |
| **Movement and fish schools** | Paths, kinematics, school distances and geometry, voxel occupancy and tank views | [School geometry](docs/SCHOOL_SPATIAL_METHODS.md) |
| **Events and behavioural models** | Event alignment, independently tank-replicated analysis, functional curves, changepoints and conditional HMMs | [Event inference](docs/EVENT_INFERENCE_CONTRACT.md) · [Functional curves](docs/FUNCTIONAL_EVENT_TANK_CURVES.md) |
| **Scientific validation** | Detection and identity metrics, independently reviewed fish annotations, surveyed XYZ targets and explicit uncertainty scenarios | [Validation contract](docs/VALIDATION_CONTRACT.md) · [Underwater benchmarks](docs/UNDERWATER_REFERENCE_TARGET_PROTOCOL.md) |
| **Evidence safeguards (v0.2.1)** | Estimator robustness, unit contracts, experimental-unit audits, spatial support, geometry bias, falsification and source-linked reports | [Evidence safeguards](docs/EVIDENCE_SAFEGUARDS_V1.md) · [PR #109](https://github.com/stefanosbalaskas/AquaTrajectories/pull/109) |
| **Visualization and ACI** | Publication figure families, 3D storyboard views, synthetic browser explorer and descriptive animal–computer interaction telemetry | [Figure guide](docs/PUBLICATION_VISUALIZATION_SUITE.md) · [ACI measurements](docs/ACI_CLOSED_LOOP_TELEMETRY.md) |

<p align="center">
  <img src="https://raw.githubusercontent.com/stefanosbalaskas/AquaTrajectories/gh-pages/workflow.svg" alt="Illustrated fish-research workflow from video through reconstruction and analysis to independently validated findings" width="94%">
</p>

### The research documentation portal

The current pkgdown site documents **205 exported R functions** in **16 scientific reference categories**,  reproducible research articles, original scientific illustrations, and a **browser-only five-fish synthetic explorer with a teachable identity/occlusion mode** with XY, XZ, YZ and conceptual 3D views. Synthetic examples demonstrate software behaviour, not real fish-tracking accuracy or tank measurement precision.

**[All 22 plotting functions — illustrated](https://stefanosbalaskas.github.io/AquaTrajectories/articles/all-plot-functions.html)** · **[All functions](https://stefanosbalaskas.github.io/AquaTrajectories/articles/function-atlas.html)** · **[Workflows](https://stefanosbalaskas.github.io/AquaTrajectories/articles/workflows-atlas.html)** · **[Five-figure workbook](https://stefanosbalaskas.github.io/AquaTrajectories/articles/five-figure-workbook.html)** · **[Dataset structures](docs/REAL_DATASET_STRUCTURE_AUDIT.md)**

## Scientific Core 2.0 — bring your own trajectory data

Historical v0.1.1 (155 R exports) and v0.1.2 (179 exports) remain immutable. The **current v0.3.0 release contains 205 documented exports**, with QC2, scientific safeguards and reproducible numerical examples. Video recording and fish detection are not prerequisites for analysis.

```r
library(aquaTrajectories)

# An existing long CSV with session_id, camera_id, track_id, time_s, x, y
tr <- aqt_import_csv("my_scientific_tracks.csv", units="cm",
                     coordinate_system="tank")

# Non-destructive sensitivity to explicit gap and movement thresholds
qc <- aqt_qc_sensitivity(tr, gap_limits_s=c(.1,.2,.5),
                         speed_limits=c(5,10))
print(qc$summary)
print(qc$ledger)  # all source rows retained per policy

# Publication-ready vector/raster outputs; original CSV never modified
aqt_figure_export(function() aqt_plot_paths(tr), "figure_01",
                  formats=c("pdf","png"), width=7, height=5, dpi=300,
                  source_file="my_scientific_tracks.csv")
```

See [Scientific Core 2.0 architecture, validation boundaries and tests](docs/SCIENTIFIC_CORE_2_0.md). QC sensitivity is **not** an empirically calibrated confidence interval; no original observations are silently imputed.

## Locked synthetic source-to-report example (also included in v0.2.1)

The release contains a **locked, publicly redistributable 17-row synthetic
trajectory example**, including explicit missing samples, nonadjacent source
frames and an excessive displacement. Native R QC and publication graphics
produce **10 eligible steps, 10 cm** of independently known Euclidean movement
across three fish. A separate stdlib-only Python implementation recomputes
the eligible source pairs from the original CSV and verifies every export
hash and plotting decision. No real fish, hardware or proprietary data are needed.

```bash
Rscript scripts/release05_example.R release05-example
python scripts/release05_verify.py --out release05-example
Rscript scripts/release05_benchmark.R release05-benchmark
```

Actual `covr` execution coverage and 24 measured two-/three-dimensional
runtime and memory-allocation workloads on Linux, Windows and macOS are
retained as GitHub Actions evidence. The measurements are **environment-specific
performance baselines, not promises of elapsed time on all hardware**.
[Historical Release05 protocol, original source and benchmark limitations](docs/RELEASE05_REPRODUCIBLE_RESEARCH.md) · [Historical v0.2.1 reproducibility guide](https://stefanosbalaskas.github.io/AquaTrajectories/articles/reproducible-research-release.html).

## Genuine fish-video research demonstration (Milestone 05)

A reproducible GitHub Actions study now carries a **real Oxford fish-tank recording**
through external frozen EfficientDet-D2 v2 detections and genuine ByteTrack outputs,
source-video/PTS SHA-256 authentication, the common tracking-data bundle,
reviewed R trajectory QC, qualified movement analysis and actual PNG/vector-PDF
scientific reports.

The original one-fish trial contains **149 frames and 177 predicted tracker observations**.
The camera tracker generated competing identities in **46 frames**, so the
research-design audit **preserves every original row but excludes all 92 ambiguous
rows**; 85 source positions and 63 valid adjacent movement intervals remain
for conditional **pixel-based, per-tracker-ID** description. Four qualified figures
are published; eight unsupported figures are withheld.

This is a **real-data integration demonstration, not independent identity tracking
accuracy or a newly untouched generalization test**. The original video was exposed
during development; source-reviewed detection labels are not prediction-blind
ground truth, and no calibrated physical units, schooling, event effects or
biological welfare claims are made. The Milestone 05 job reuses an archived
authentic model inference run rather than claiming a new model forward pass.

**[Full real-data scientific protocol and limitations](docs/REAL_OXFORD_RESEARCH_DEMONSTRATION_M05.md)**
· **[Download evidence and R publication figures from the successful GitHub Action](https://github.com/stefanosbalaskas/AquaTrajectories/actions/workflows/real-fish-research-demonstration.yml)**

## Quick start

Install the published **v0.3.0 GitHub release** (CRAN availability is not claimed):

~~~r
install.packages("remotes")
remotes::install_github("stefanosbalaskas/AquaTrajectories", ref = "v0.3.0")

library(aquaTrajectories)

# Synthetic random walks for demonstrating APIs, NOT observed fish.
set.seed(42)
tracks <- aqt_simulate_tracks(n_fish = 5, n_frames = 200)

aqt_plot_paths(tracks)
movement <- aqt_kinematics(tracks, max_gap_s = 0.1)
school <- aqt_group_metrics(tracks, max_gap_s = 0.1)
~~~

For real footage, independently validate detection weights, original video timestamps, camera geometry and fish identity annotations before interpreting movement, depth or treatment effects.

## Research readiness at a glance

| Scope | Current meaning |
| :--- | :--- |
| **Public R API** | 205 documented R exports in the v0.3.0 tag; exact-source `covr` instrumented execution coverage 100%, zero uncovered expressions |
| **Visualizations** | Five publication figure families, descriptive 2D/3D plotting, tank storyboards and explicitly synthetic demonstrations |
| **Video ingestion** | Optional runner and native R import/benchmark contracts; model training and real-video detector accuracy are not supplied or certified |
| **Multiview reconstruction** | Calibrated-geometry and refraction-aware algorithms; independent underwater XYZ accuracy and reliable biological ID recovery remain unverified |
| **Movement, HMMs and ACI** | Bounded movement/behaviour analyses and observed device telemetry; not an automatic fish-welfare classifier or a certified hardware-control product |
| **Uncertainty** | Explicit scenario-based sensitivity methods; no blanket claim of empirically calibrated joint confidence coverage |

**Scientific safeguards:** camera-local track IDs are not permanent fish identities; image-only tracking does not observe physical depth; missing frames must not be silently interpolated; and independent tanks, not individual video frames, define experimental replication.

## Research materials

**[v0.2.1 release notes](docs/RELEASE_NOTES_0_2_1.md)** · **[M10 analytical replay evidence](docs/M10_ANALYTICAL_V021_REPLAY_SUMMARY.md)** · **[Historical Release05 protocol](docs/RELEASE05_REPRODUCIBLE_RESEARCH.md)** · **[Release notes](NEWS.md)** · **[Scientific roadmap](docs/SCIENTIFIC_ROADMAP.md)** · **[Release evidence](docs/RELEASE_CANDIDATE_0_1_0.md)** · **[Public dataset structures](docs/REAL_DATASET_STRUCTURE_AUDIT.md)** · **[Issues](https://github.com/stefanosbalaskas/AquaTrajectories/issues)**

This **MIT-licensed research software** repository excludes private animal videos, private annotations, proprietary detector weights, access credentials and third-party datasets unless explicitly distributable under their own licenses.

---

## Detailed methods and engineering history

The complete wave-by-wave technical record below is preserved from the original README. These are implementation notes with explicit conditions and limitations, **not** a claim that all independent empirical validation milestones have been satisfied.

<details>
<summary><strong>Expand the full technical record and module examples</strong></summary>

## Publication visualization suite (five figure families)

The development branch adds five static, publication-oriented R plotters:

- `aqt_plot_feeding_states()`: descriptive four-panel feeding-index and supplied phase labels
- `aqt_plot_calibration_comparison()`: held-out 3D target error histograms and spatial error maps
- `aqt_plot_occupancy_timeseries()`: tank-equal-weight occupied-area trajectories and descriptive SD/SE bands
- `aqt_plot_speed_response()`: intervention-aligned speed series and paired-tank epoch summaries
- `aqt_plot_heading_rose()`: circular XY movement headings with optional preloaded source-frame rasters

All five use **base R graphics**, can be exported to vector PDF or 300-dpi TIFF,
and return invisible summaries suitable for independent statistical analysis.
They are deliberately descriptive: generated plots do not constitute
independent validation of feeding behaviour, real underwater metrology,
experimental randomization, biological welfare, or fish identity.

Reproducible input and gallery examples:
[Publication visualization guide](docs/PUBLICATION_VISUALIZATION_SUITE.md)
and `inst/examples/publication_visualization_gallery.Rmd`.

## Publication-style 3D fish trajectory storyboard

A new static four-panel visual reproduces the essentials of cumulative
3D swimming-path figures: consistent physical tank axes, grey historical
segments, light/dark blue recent motion, time labels, measured segment
speed, and cumulative **observed** distance. It is an axonometric view
of supplied physical XYZ, not a depth estimate from one camera.

```r
# xyz is a single-scope aqt_tracks with x/y/z in cm or m.
pdf("fish_four_panels.pdf",width=11,height=8)
diagnostics <- aqt_plot_trajectory_storyboard3d(
  xyz, recent_s=2,max_gap_s=.1,
  tank_limits=list(x=c(0,22),y=c(0,8),z=c(0,11)))
dev.off()
```

These example tank bounds are not independently measured. See
[the storyboard manual](docs/TRAJECTORY_3D_PUBLICATION_STORYBOARD.md).
Three original optional rgl plot renderers have also been repaired;
the added graphics tests need to pass before merge.

## First-wave example

~~~r
library(aquaTrajectories)
x <- aqt_simulate_tracks(n_fish = 5, n_frames = 200)
kin <- aqt_kinematics(x, max_gap_s = 0.1)
school <- aqt_group_metrics(x, max_gap_s = 0.1)
aqt_plot_paths(x)
event <- aqt_event_table(data.frame(
  session_id = "S01", event_id = "routine_event", start_s = 3, end_s = 4
))
aligned <- aqt_align_events(kin, event)
~~~

The simulator produces purely synthetic random walks, not biologically calibrated fish behaviour.

## Core scientific guarantees

Camera- and session-scoped track IDs are not permanent animal identities. A 2D trajectory has unknown depth, not z = 0. Missing positions and long intervals are not silently interpolated. Pinhole stereo triangulation requires externally matched points and is inappropriate for uncorrected refraction. Camera-clock alignment is not physical exposure synchronization. Tank-level experimental replication and independent welfare validation remain necessary.

See docs/SCIENTIFIC_ROADMAP.md for planned advanced functionality and status.


## Wave 2: independently evaluated detectors and trackers

This development branch adds validation of independent fish detections
and individual identity assignments. The two accuracy problems are separate.

- Detection: aqt_detection_boxes(), aqt_box_iou(),
  aqt_detection_match(), aqt_detection_metrics(), aqt_detection_ap(),
  and aqt_detection_map(). Includes precision, recall, F1, IoU and
  confidence-ranked 101-point AP/mAP; NOT full COCO benchmark semantics.
- Identity tracking: aqt_tracking_observations(), aqt_tracking_match(),
  aqt_tracking_metrics(). Reports framewise matches, optimal global IDF1,
  adjacent ID switches and positional RMSE per session and camera.
  HOTA / official CLEAR MOT are NOT implemented.
- Ground-truth scope: aqt_evaluation_frames() makes sparse manual
  annotation explicit. Include manually reviewed empty frames.
- Provenance: aqt_provenance_new(), aqt_provenance_verify().
  File digests provide change detection, not authentication.
- Human corrections: aqt_apply_identity_corrections() maintains the
  original IDs and reviewer-provided correction log.

### Minimal validation demonstration

~~~r
truth <- data.frame(
  session_id="S1",camera_id="top",frame_id="0",class_id="fish",
  xmin=0,ymin=0,xmax=20,ymax=10
)
prediction <- transform(truth,confidence=.94)
aqt_detection_metrics(truth,prediction,confidence_threshold=.25)
aqt_detection_map(truth,prediction,iou_thresholds=c(.5,.75))

reference <- data.frame(session_id="S1",camera_id="top",
  frame_id=0:2,track_id="A",x=0:2,y=0)
estimate <- transform(reference,track_id=c("1","1","3"))
aqt_tracking_metrics(reference,estimate,max_distance=.1)
~~~

For assumptions, reference-label requirements, and scope limitations,
see docs/VALIDATION_CONTRACT.md.


## Wave 3A: calibrated known-correspondence stereo trajectories

Two (or more) named projection matrices define aqt_rig_new().
Use aqt_rig_project() and aqt_rig_baseline() for camera geometry.
aqt_reconstruct_3d() joins externally known cross-camera fish matches
at their actual, synchronized observation timestamps; 3D results carry
reprojection RMSE, camera timestamp differences and source fish IDs.
aqt_reconstruction_quality() summarizes those diagnostics.
aqt_voxel_occupancy() provides observed XYZ sample counts in predefined
physical-volume cells, and aqt_plot_reconstruction_qc() plots geometry/
clock diagnostics.

This stage is **strict known-correspondence pinhole stereo**, not automatic
cross-view matching, through-glass calibration, fisheye correction or
refraction-aware underwater tracking. It rejects rigs declaring a
refractive interface rather than silently producing invalid XYZ positions.

### Minimal synthetic stereo demonstration

~~~r
P1 <- cbind(diag(3),c(0,0,0))
P2 <- cbind(diag(3),c(-1,0,0))
rig <- aqt_rig_new(list(TOP=P1,SIDE=P2),units="cm",
                   optical_path="air_only")

top <- aqt_tracks(data.frame(session_id="S1",camera_id="TOP",
  track_id="top1",time_s=0,x=.5,y=.25))
side <- aqt_tracks(data.frame(session_id="S1",camera_id="SIDE",
  track_id="side1",time_s=0,x=.25,y=.25))
pairs <- data.frame(session_id="S1",id_a="top1",id_b="side1",
  time_a_s=0,time_b_s=0,fish_id="fishA")

xyz <- aqt_reconstruct_3d(top,side,pairs,rig)
print(xyz[,c("x","y","z","reprojection_rmse_px")])

occupancy <- aqt_voxel_occupancy(xyz,
  list(x=c(0,5),y=c(0,2),z=c(0,5)))
~~~

A low reprojection residual does not prove correct fish matching,
biological identity, or metric underwater accuracy.

## Wave 3B: geometry hypotheses and conditional 3D uncertainty

The native R package can now enumerate and rank plausible fish observation
pairs across two calibrated camera views WITHOUT automatically declaring a
permanent fish identity. Use aqt_view_candidates(), aqt_candidate_rank()
and aqt_correspondences_from_review() for an auditable review-to-reconstruction
pipeline. The raw source camera timestamps and identifiers remain traceable.

aqt_stereo_pixel_mc() and aqt_reconstruction_pixel_uncertainty() propagate
an explicitly assumed Gaussian image-localization error into 3D XYZ
sensitivity intervals. These are NOT validated confidence intervals, and
exclude identity switches, refraction, timing and camera calibration errors.

See docs/CROSSVIEW_UNCERTAINTY.md for the runnable example and full limits.



## Wave 4A: event windows and replicated tank-level analysis

- aqt_event_epoch_summary(): user-defined windows relative to actual event
  onset, with gap-safe sample or time-weighted behavioural means.
- aqt_design_audit(): count independent experimental tanks by treatment,
  and reject treatment switching under a simple between-tank design.
- aqt_tank_event_contrast(): differences in tank-level before/after
  responses between two treatment groups, resampling **tanks**, not
  individual fish or 30-fps video frames.
- aqt_plot_tank_changes(): paired per-tank before/after graphics.

These methods do not claim causal identification or small-sample
bootstrap interval calibration. See docs/EVENT_INFERENCE_CONTRACT.md.


## Wave 4B: coherent path-error scenarios and movement sensitivity

AquaTrajectories now evaluates how explicitly assumed measurement errors
can alter 2D/3D fish paths, swimming metrics and event-aligned outcomes.

- aqt_tracking_position_errors(), aqt_tracking_position_error_summary():
  inspect 2D coordinate residuals on independently annotated video frames.
- aqt_trajectory_ensemble(), aqt_ensemble_tracks(): draw reproducible
  paths with axis-specific noise, adjacent-sample correlation and
  systematic per-fish offsets.
- aqt_ensemble_path_summary(), aqt_ensemble_event_summary():
  recompute fish speeds, path lengths and event epochs in each scenario.
- aqt_ensemble_summarize(): empirical between-scenario sensitivity SD
  and interval, NOT a calibrated biological or experimental CI.
- aqt_plot_ensemble2d(), aqt_plot_ensemble3d(): visualize how
  hypothetical errors affect fish trajectories, with optional rgl.

This is a conditional, fixed-identity model. It excludes camera
calibration/refraction, timing errors, identity switches, unequal
reference coverage and independent-tank sampling uncertainty.
See docs/TRAJECTORY_UNCERTAINTY.md for examples and caveats.


## Installation and API documentation

The R package source now includes its generated \`NAMESPACE\` and \`man/\`
reference pages. Package documentation is regenerated from R source
roxygen comments during CI, and updated documentation is committed on
in-repository pull requests before the package check. Scientific validation
of the mathematical and biological contracts remains a separate requirement.


## Wave 5A: native fish trajectory comparison and functional-shape analysis

- aqt_trajectory_dtw(): Euclidean dynamic time warping for observed
  2D/3D fish positions, with a declared warping window.
- aqt_trajectory_dtw_matrix(): pairwise scoped fish trajectory distances.
- aqt_trajectory_recurrence(), aqt_plot_recurrence(): observed-position
  recurrence rate, diagonal-line determinism and laminarity with
  specified radius and Theiler exclusion.
- aqt_trajectory_grid_pca(), aqt_plot_grid_pca(): explicitly finite-grid
  multivariate XY/XYZ principal components registered to relative time,
  with mode curves and variance explained.

These methods reject missing/unobserved positions rather than inventing
data. Dense-grid PCA is not sparse/continuous FPCA and does not use an
unqualified EyeTrajectories backend. See docs/FUNCTIONAL_TRAJECTORY_METHODS.md.


## Wave 5B: school spatial geometry and interactive 3D

Fish-school spatial functions are now included in native R:
aqt_group_pairwise_distances(), aqt_group_spatial_summary(),
aqt_group_spatial_edges(), and aqt_voxel_entropy() quantify
simultaneous 2D/3D fish separation, school radius and spatial extent,
thresholded proximity edges, and conditional 3D occupancy entropy.

aqt_plot_school3d() visualizes an exact synchronized, calibrated 3D
school snapshot; aqt_plot_voxel3d() displays observed 3D voxel
occupancy; aqt_plot_school_dynamics() plots school geometry over time.
The 3D graphics use optional rgl; the core metrics need no Python.

Association edges do NOT prove leadership or animal preference.
Tracking dropouts, camera calibration and independent-tank replication
must still be handled independently. Details:
docs/SCHOOL_SPATIAL_METHODS.md.


## Wave 6A: explicitly parameterized refractive geometry

Native functions aqt_refractive_camera(), aqt_refractive_rays(),
aqt_refractive_triangulate() and aqt_refractive_landmark_qc()
implement and test Snell ray bending through ONE IDEAL planar interface,
plus independently measured 3D landmark residual checks.

**Not a complete flat-glass aquarium camera model.** Typical
air-glass-water optics involve TWO refractive surfaces; dome ports
and lens distortion are also not represented. User-supplied camera
parameters do not by themselves certify calibration. See
docs/REFRACTIVE_GEOMETRY.md.


## Wave 6B: discrete identity-switch scenarios through statistical conclusions

Five new functions model full-suffix ID exchanges within a camera/session
and propagate candidate identity assignments through speed, path length
and event-window summaries. For independently treated aquaculture tanks,
aqt_identity_tank_sensitivity() reports the distribution of separate
tank-level contrasts under each identity scenario and keeps
within-scenario tank bootstrap intervals separate.

**Caution:** externally specified identity-switch probabilities
are sensitivity assumptions, not automatically calibrated probabilities.
This module does not combine measurement and experimental sampling into
a validated joint confidence interval. Full assumptions are in
docs/IDENTITY_SCENARIOS.md.


## Wave 6C: sparse functional trajectories and hierarchical tanks

A new sparse-FDA preparation layer preserves only actual observed 2D/3D
coordinate values and timestamps. aqt_sparse_fpca_input() and
aqt_sparse_fpca_design_audit() report temporal support and missingness;
aqt_sparse_fpca_fit() optionally delegates strictly sparse estimation to
the established fdapace backend.

aqt_hierarchical_event_prepare() validates fish-within-tank repeated
measurements, while aqt_hierarchical_event_fit() uses optional nlme to
fit a simple tank/fish nested random-intercept treatment-by-epoch model.

No unqualified EyeTrajectories algorithm is called. A nested mixed model
does not automatically establish causal treatment effects. Detailed
contracts and examples: docs/SPARSE_HIERARCHICAL_METHODS.md.


## Wave 6D: two-interface air-glass-water optics

aqt_flatport_camera() and aqt_flatport_rays() model a physically
explicit flat, parallel glass slab between the source camera and
aquatic environment, tracing light through TWO optical interfaces
using Snell's law. Existing refractive triangulation and independent
3D landmark QC operate on these rays without automatically
identifying fish across views.

**Externally measured parameters are required**: lens intrinsics,
extrinsics, glass position and normal, thickness, refractive indices,
and physical tank coordinate units. This is not automatic calibration
nor a guarantee of metrological XYZ accuracy.
Details: docs/FLATPORT_CAMERA_GEOMETRY.md.


## Wave 7A: full fish trajectory reconstruction with flat-port optics

aqt_refractive_reconstruct_tracks() accepts explicitly reviewed,
camera-synchronized pixel-track correspondences and returns standard
3D fish trajectories under the supported one-interface or parallel
glass-slab refractive model. Source IDs, timestamps, clock skew,
physical ray residuals and observed/invalid flags remain available.

aqt_refractive_track_quality() summarizes session-level reconstruction
coverage, clock skew and ray-separation diagnostics. These outputs
feed the same 3D swimming, spatial, visual and event-statistical
functions as other properly calibrated XYZ tracks.

**No automatic fish re-identification or camera calibration is implied.**
See docs/REFRACTIVE_TRACK_RECONSTRUCTION.md for the contract.


## Wave 7B: conditional joint optics and fish identity uncertainty

Three new native R functions combine recording-level coherent perturbations
of refractive camera-centre and flat-glass parameters, pixel localization
noise, and explicit whole-segment fish-ID alternatives. They reconstruct
three-dimensional paths from reviewed camera observations and repeat
event-level outcomes and independently tank-replicated treatment contrasts
for every measurement scenario.

The outputs **do not constitute a statistically calibrated joint confidence
interval**. The separately resampled tanks represent a different
uncertainty source. See `docs/JOINT_REFRACTIVE_SENSITIVITY.md`.

## Wave 7C: independently measured 3D calibration landmarks

Physical 3D landmark comparison now has dedicated methods:
`aqt_stereo_landmark_benchmark()` reports absolute XYZ RMSE, bias and
failed reconstruction rates; `aqt_stereo_depth_audit()` examines
accuracy across true physical depth ranges; and
`aqt_flatport_refine_center()` offers strictly bounded
camera-centre-only optimization, with separately held-out known
landmarks and explicit before/after residuals.

These are external metrology tools, not automatic full-camera calibration.
The physical reference positions must actually be surveyed independently
in the tank. Full contracts: `docs/PHYSICAL_LANDMARK_BENCHMARKS.md`.

## Wave 8A: descriptive behavioural change points

`aqt_state_changepoint()` detects optimal piecewise-mean transitions in
one fully observed fish behaviour time series, with an explicit
complexity penalty and strict timestamp/missingness guards.
`aqt_changepoint_event_delay()` compares changes with logged event
onsets, while `aqt_plot_changepoints()` provides a basic diagnostic.

These are descriptive change points, **not** automatically classified
animal stress, welfare, HMM states or causal intervention responses.
See `docs/FISH_BEHAVIOURAL_CHANGEPOINTS.md`.


## Wave 8B: tank-replicated event-relative functional curves

`aqt_functional_event_grid()` aligns observed fish speed/XYZ outcomes
to actual event-relative recording seconds with strict missing-frame,
large-gap, and intervention-boundary interpolation guards.
`aqt_functional_coverage()` audits visible fish support over time.
`aqt_functional_tank_contrast()` estimates descriptive between-treatment
curves from independently replicated tank averages, with separate
pointwise and empirical simultaneous tank-resampling bands.

The resampling bands are NOT empirically coverage-certified confidence
intervals and DO NOT propagate glass-camera and fish identity errors.
See `docs/FUNCTIONAL_EVENT_TANK_CURVES.md`.

## Wave 9A: measured 3D tank storyboard and event overlays

`aqt_tank_scene_snapshot()` selects truly observed fish positions at
a specific recording time, retaining original IDs and never reusing
stale positions after an occlusion. Historical fish tails break at
missing frames and long gaps. `aqt_tank_scene_storyboard()` prepares
bounded sets of time-ordered verified scenes, while
`aqt_plot_tank_projection()` and optional
`aqt_plot_tank_scene3d()` visualize physical XY/XZ/YZ and XYZ.

This is not automatic 3D calibration, video playback or an inferred
welfare state. See `docs/THREED_TANK_STORYBOARD.md`.


## Wave 10A: animal–computer closed-loop telemetry and choice opportunities

`aqt_aci_trials()`, `aqt_aci_loop_metrics()` and
`aqt_aci_latency_summary()` audit externally recorded fish action,
detection, command, physical actuator and response times, separating
true and false triggers and incomplete loops. `aqt_aci_choice_log()`,
`aqt_aci_choice_summary()` and `aqt_aci_access_inequality()` separately
audit the actual options available to fish, the exercised selections,
and unequal access normalized by genuine multi-option opportunities.

These are descriptive fish–device measures, **not** validated agency,
preference, dominance or welfare scores; timing and biological
annotations require independent evidence. See
`docs/ACI_CLOSED_LOOP_TELEMETRY.md` and
`docs/ACI_CHOICE_AND_ACCESS.md`.


## Wave 8C: correlated longitudinal fish behaviour from independent tanks

`aqt_functional_longitudinal_prepare()` validates equally spaced,
fully observed fish event curves with between-tank treatments and
independent tanks; `aqt_functional_longitudinal_fit()` uses an
optional `nlme` Gaussian treatment-by-natural-spline model with
nested tank/fish random intercepts and optional within-fish AR(1)
residual structure. It is a bounded model, not a missing-data
solution, fish welfare classifier, causal estimator or qualified
EyeTrajectories native R port. Details:
`docs/FUNCTIONAL_LONGITUDINAL_NLME.md`.

## Wave 9B: multimodal 3D fish position uncertainty clouds

`aqt_joint_scene_cloud()` extracts all observed physical XYZ positions
from coherent joint optical/identity scenarios at a declared recording
frame and reports how many scenarios show each fish label.
`aqt_plot_joint_scene_cloud()` and optional
`aqt_plot_joint_scene_cloud3d()` display the full label-specific cloud
in physical XY/XZ/YZ and XYZ without imposing a Gaussian ellipsoid.

These are descriptive conditional sensitivity visualizations,
**not** scientifically calibrated 3D confidence regions or proof
of biological fish identity. Details:
`docs/JOINT_UNCERTAINTY_SCENE_CLOUD.md`.

## Wave 7D: independent camera clock synchronization holdouts

`aqt_sync_holdout_fit()` estimates camera-to-reference time offset and
drift separately for each recording session from externally matched
synchronization pulses. It requires >=4 training markers and >=2
disjoint physical heldout pulse IDs, reporting holdout RMSE and maximal
clock skew against a predeclared tolerance.
`aqt_sync_holdout_apply()` preserves original camera timestamps,
rejects failed heldout mappings by default, and refuses unapproved
time extrapolation. This adds physical timing diagnostics to underwater
reconstruction, **not** automatic hardware or biological synchronization
certification. See `docs/CAMERA_CLOCK_HOLDOUT.md`.

## Wave 7E: perspective-lens correction before underwater 3D fish tracking

`aqt_brown_camera()` declares an externally measured Brown–Conrady
perspective lens with radial and tangential distortion; the related
`aqt_brown_distort_pixels()` and `aqt_brown_undistort_pixels()`
perform forward and inversion maps with explicit convergence and
roundtrip pixel-error diagnostics. `aqt_brown_undistort_tracks()`
retains original detector pixels and missing fish observations, ready
for existing reviewed 2D-to-3D refractive reconstruction.
`aqt_flatport_rays_distorted()` composes this correction with
parallel two-interface air–glass–water rays.

**Not a universal GoPro fisheye lens model or automatic camera calibration.**
Perspective lens suitability and parameters must be independently
verified. See `docs/BROWN_LENS_FLATPORT.md`.

## Wave 8D: gap-safe conditional Gaussian fish-state decoding

`aqt_hmm_decode()` performs stable forward-backward posterior inference and
Viterbi decoding for 2..5 externally specified one-dimensional Gaussian
behavioural states (for example, speed). It requires explicitly supplied
state means, SDs and transition probabilities. `aqt_hmm_state_summary()`
reports fish-scoped sample fractions and state switches.

Tracking gaps, invalid observations, short unsupported segments and fish,
tank, camera or session boundaries are never bridged. No state parameters
are fitted from these observations; transitions describe consecutive
recorded samples, NOT continuous-time rates when sampling is irregular.
Frame-wise state frequencies are NOT independent tank replication,
physiological stress evidence, calibrated uncertainty or a causal effect.
Details: `docs/GAUSSIAN_HMM_BEHAVIOURAL_STATES.md`.

## Wave 8E: learned transition probabilities and independent-tank holdouts

`aqt_hmm_transition_fit()` fits Gaussian HMM initial and transition
probabilities using Baum-Welch expected state/transition counts over
gap-separated fish recordings. Means and SDs of each state remain
externally specified; the method does **not** estimate the full HMM
emission model. `aqt_hmm_holdout_score()` evaluates predictive log
likelihood on disjoint fish, requiring previously unseen experimental
tanks by default.

Training-frame scores, apparent convergence and even an independently
held-out likelihood are **not** validated welfare labels or
measurement-uncertainty-aware treatment estimates. Transitions represent
recorded observation steps, not continuous-time hazards.
See `docs/HMM_TRANSITION_HOLDOUT.md`.

## Wave 8F: independent-tank Gaussian HMM known-truth recovery

`aqt_hmm_simulate_truth()` produces explicitly synthetic multi-tank fish
recordings with seeded latent states, known Gaussian emissions, known
sample-step transitions and optional missing fish observations. It
preserves the caller's global RNG state. `aqt_hmm_recovery_audit()`
fits fixed-emission HMM transitions on selected synthetic tanks and
scores state/parameter recovery on entirely different tanks, reporting
transition errors, heldout Viterbi accuracy, confusion and predictive
log likelihood. The true latent state is revealed only for synthetic
benchmark evaluation, not automatically supplied to fitting.

**Known-truth software benchmarking is not real fish validation**:
no inference about fish stress, species, positive welfare, underwater
camera accuracy or measurement uncertainty is warranted.
See `docs/HMM_KNOWN_TRUTH_RECOVERY.md`.

## Wave 8G: intervention-aligned HMM behavioural states at tank level

`aqt_hmm_event_tank_epochs()` requires independently logged events,
decoded Gaussian HMM state probabilities, two study arms and at least two
independent tanks per arm. Every scoped fish must contribute supported
baseline **and** response observations. Posterior state probabilities
are sample-averaged for each fish first, then complete fish are
equal-weighted inside each tank. Incomplete fish epochs fail closed.
`aqt_hmm_tank_event_contrast()` reuses the existing within-treatment
tank-bootstrap contrast of between-epoch change.

The event-aligned contrast is descriptive; it is not a frame-level
test, dwell-time weighting, calibrated posterior uncertainty,
species-specific stress detection or causal identification without
suitable experimental randomization.
See `docs/HMM_EVENT_TANK_INFERENCE.md`.

## Wave 11A: timestamp-faithful video-tracker export ingestion

`aqt_frame_manifest()` validates externally measured, camera-local
per-frame presentation timestamps (PTS), dimensions and actual frame
indices, including missing frame numbers and unequal intervals.
`aqt_import_mot()` converts *already generated*
MOTChallenge-format / ByteTrack-format 1-based frame/ID/XYWH/confidence
outputs to native `aqt_tracks` with original detector boxes,
confidence, class and video PTS retained; it refuses absent frame
metadata, invalid boxes, unassigned IDs and unreviewed species
switching within tracks. `aqt_mot_support_audit()` separates
acquired-but-undetected frames between tracker observations from
video frame numbers genuinely absent from the acquisition.

This is **not** a YOLO, ByteTrack or idtracker.ai execution engine,
not a variable-FPS estimator, and not hardware exposure-sync
certification. It accepts externally verified inputs only.
See `docs/MOT_FRAME_PTS_INGESTION.md`.

## Wave 11B: optional actual video-to-fish-tracking execution

The Python runner `inst/python/aqt_track_video.py` accepts local video
and **user-supplied fish-trained YOLO weights**. It decodes each image
ONCE through PyAV, obtains that same frame's PTS, and runs Ultralytics
YOLO+ByteTrack with persistent tracker state. Outputs include a frame
manifest (even empty frames), MOTChallenge boxes, species-class sidecar,
and video/model SHA-256 provenance. Use `aqt_frame_manifest()` and
`aqt_import_mot()` to ingest these in R.

Python CI tests do not install video/ML dependencies or evaluate real
fish. Detection accuracy, identity, hardware exposure timing and
underwater XYZ remain unverified. See `docs/PYAV_YOLO_BYTETRACK_RUNNER.md`.

## Wave 11C: independent physical underwater stereo targets

`aqt_target_trial_table()` checks real-world surveyed XYZ, reviewed
paired undistorted pixel positions, camera IDs, and physically separate
training versus holdout target assemblies. It requires >=6 fit and >=3
heldout 3D targets with depth variation per trial.
`aqt_target_holdout_benchmark()` then scores only heldout targets
against externally supplied refractive camera models. It reports
per-target 3D residuals, per-trial XYZ RMSE, failed triangulation
fractions and descriptive multi-tank summaries, without using frames or
individual targets as independent treatment-level replicates.

This implements the **validation protocol and analysis code**, not the
physical GoPro calibration measurements themselves. Real independently
surveyed targets, actual GoPro intrinsics and port geometry, frame
synchronization and independent trial replication are still required.
See `docs/UNDERWATER_REFERENCE_TARGET_PROTOCOL.md`.

## Wave 11D — verified video bundles and independent annotation benchmark

The Python runner now generates SHA-256 digests for its frame, MOT and
class outputs, rejects reused output prefixes and rejects species-class
changes within a camera-local track. R's `aqt_video_bundle_import()`
loads and validates all four files together, checking digests, exact
frame PTS, sidecar row keys and metadata counts. It also accepts a
legitimate zero-detection fish video (empty MOT file without inventing
fish observations). This is **file consistency, not cryptographically
signed chain of custody or independent model validation**.

`aqt_video_bundle_benchmark()` accepts an explicit list of independently
*fully annotated* frames, including frames with no fish, and separately
annotated boxes and fish IDs. It reports native class-aware detection
precision/recall/F1 and within-video point-track IDF1 plus frame-coverage
denominators. Benchmarking **does not** create reference truth by copying
predictions; unannotated frames never count as false positives.

A new Python-to-R integration CI generates mock-decoder output through
the actual Python runner and then installs and exercises the R package
on the exact resulting files. It verifies the serialization bridge,
not real GoPro/Ultralytics runtime or biological tracking accuracy.
See `docs/INDEPENDENT_VIDEO_BENCHMARK.md`.

## Wave 11E — prespecified independent video-frame annotation design

`aqt_annotation_frame_plan()` prespecifies equal-duration temporal
strata for each video camera/session using **only externally acquired
frame PTS**, then samples available frames without replacement under
a reproducible seed. The sample is blind to detector confidence,
predicted fish presence and algorithmic success. Required strata
without enough acquired frames fail closed rather than being silently
reallocated. Every sampled row includes its inclusion probability,
inverse weight and **planned_not_annotated** state.

`aqt_annotation_plan_audit()` checks selected frame PTS, per-video
coverage, temporal strata and selection weights against the original
manifest. The independent benchmark refuses those planned frames until
they are actually marked `fully_annotated` following manual review.
Annotation independence, species labels and reviewer reliability
still require external verification. See
`docs/PREDECLARED_VIDEO_ANNOTATION_SAMPLING.md`.

## Wave 11F: real dataset and GoPro structure reconnaissance

Two read-only Python tools inspect real external data structures: inst/python/aqt_probe_recording.py uses FFprobe MP4 streams and actual GPMF KLV header inspection, while inst/python/aqt_ros_stereo_audit.py validates FishSizing stereo ROS K/D/R/P YAML and decimal-comma manual fish length CSV. Tiny unmodified published left/right stereo calibration YAML fixtures are attributed and tested with optional PyYAML.

The source-separated dataset audit, download links, eligibility, known limits and proposed real validation pipelines are in docs/REAL_DATASET_STRUCTURE_AUDIT.md. Original GoPro HERO5 raw GPMF and published FishSizing YAML/CSV/JSON data structures were directly examined. No actual GoPro fish-video performance or underwater XYZ accuracy is certified.


</details>
