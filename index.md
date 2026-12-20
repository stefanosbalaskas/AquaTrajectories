# Explore aquatic movement with AquaTrajectories 0.3.0

AQUATRAJECTORIES / SCIENTIFIC RESEARCH SOFTWARE

From tracked observations to reproducible aquatic movement science.
Analyze 2D and 3D trajectories, reconstruct calibrated scenes, review
anatomical landmarks, quantify uncertainty and generate
publication-ready results.

[Explore v0.3.0
qualification](https://stefanosbalaskas.github.io/AquaTrajectories/articles/v030-qualification.md)[Browse
all 205
functions](https://stefanosbalaskas.github.io/AquaTrajectories/articles/function-atlas.md)[Start
a five-minute
analysis](https://stefanosbalaskas.github.io/AquaTrajectories/articles/quickstart-five-minutes.md)

**205**documented R functions

**100%**measured R expression coverage

**3**operating systems passed

**19/19**active qualification checks passed

**Latest published and engineering-qualified release:**
[v0.3.0](https://github.com/stefanosbalaskas/AquaTrajectories/releases/tag/v0.3.0)
· 19 December 2026. Independent physical accuracy and CUDA validation
are not established.

**Use the qualified release**

Install immutable tag v0.3.0, which points to the exact qualified source
commit.

[Version-specific
installation](https://stefanosbalaskas.github.io/AquaTrajectories/articles/v030-qualification.html#install)

**Use published release**

v0.3.0 · 205 documented R exports · 16 reference categories.

[Download official
v0.3.0](https://github.com/stefanosbalaskas/AquaTrajectories/releases/tag/v0.3.0)

**Interpret evidence correctly**

Software tests are not physical fish-length validation. Historical
Zenodo DOI: 10.5281/zenodo.24262905 (v0.1.1).

[Read evidence
boundaries](https://stefanosbalaskas.github.io/AquaTrajectories/articles/research-evidence-dashboard.md)

## What’s new in 0.3.0

[](https://stefanosbalaskas.github.io/AquaTrajectories/reference/aqt_habitat_scene.md)

17 new R functions · habitat

### Underwater habitat and spatial geometry

Import point scenes, register coordinate frames using holdouts,
calculate proximity, and inspect external-render overlays and Gaussian
previews.

[](https://stefanosbalaskas.github.io/AquaTrajectories/reference/aqt_habitat_body_reconstruct.md)

Anatomical geometry

### Reconstruct reviewed body landmarks

Use calibrated multiview observations, temporal and geometric rejection
gates, explicit missingness and conditional body measurements.

[](https://stefanosbalaskas.github.io/AquaTrajectories/articles/v030-qualification.html#annotation)

Optional Python interoperability

### Keypoint Draft review interchange

Five-landmark fish template, original pixel coordinates, review
provenance and paired-camera fork-chord audit. Tested with four upstream
synthetic projects.

[](https://stefanosbalaskas.github.io/AquaTrajectories/articles/cloud-validation.md)

Evidence · real and synthetic

### Research validation and negative results

48 actual CPU inferences, 6,000 numerical comparisons, 600 synthetic
contamination clouds and explicit acquisition limits.

[](https://stefanosbalaskas.github.io/AquaTrajectories/articles/function-atlas.md)

Complete API

### 205 documented functions

Browse 16 scientific reference categories from data import through
statistical analysis, visualization and habitat research.

[](https://stefanosbalaskas.github.io/AquaTrajectories/articles/research-laboratory.md)

Interactive browser laboratory

### Explore methods before collecting data

Inspect refracted rays, synchronized local video and trajectory CSVs, or
execute bounded R examples via webR.

## Evidence at a glance

**Software qualification**100% measured R expression coverage; 8,768
instrumented records; zero uncovered expressions. [Exact source and
CI](https://stefanosbalaskas.github.io/AquaTrajectories/articles/v030-qualification.md).

**Numerical oracle**6,000 CPU coordinate comparisons; maximum
discrepancy 2.18e-14 m in a synthetic rectified DLT fixture.

**Physical validation**0/6 accepted stereo frames in one specimen. No
length estimate; CUDA not executed.

![Bilateral segmentation eligibility in six stereo pairs increased from
2/6 in baseline to 5/6 in configuration D; final physical acceptance was
0/6.](cloud-validation-eligibility.svg)

Actual same-specimen segmentation eligibility; not labelled detection
precision or physical measurement accuracy.

**Historical real-data analytical replay (M10):** v0.2.1 reproduced
65/65 R–Python comparisons on frozen BrackishMOT analytical inputs,
without rerunning detector/tracker inference. [Read the evidence
dashboard](https://stefanosbalaskas.github.io/AquaTrajectories/articles/research-evidence-dashboard.md)
· [Reproduce
v0.2.1](https://stefanosbalaskas.github.io/AquaTrajectories/articles/reproducible-research-release.md).

## Evidence safeguards — know what your trajectory data can support

The new evidence layer is designed to expose specification sensitivity,
unverified units, pseudoreplication and weak spatial comparisons before
they become publication claims. It builds on existing QC 2.0, source-row
provenance and publication graphics, and **does not require automatic
fish detection or video input**.

[](https://stefanosbalaskas.github.io/AquaTrajectories/reference/aqt_compare_specifications.md)

01 · Robustness

### Compare defensible estimators

Contrast pooled, time-window, fragment and track-weighted descriptions;
report denominators and flag sign reversals rather than hiding them.

[](https://stefanosbalaskas.github.io/AquaTrajectories/reference/aqt_measurement_contract.md)

02 · Measurement

### Respect measurement units

Separate pixel coordinates, source-reported depth and independently
calibrated physical XYZ. Mixed-axis previews are display-only.

[](https://stefanosbalaskas.github.io/AquaTrajectories/reference/aqt_inference_readiness.md)

03 · Inference

### Audit independent units

Identify the defensible unit of analysis; tracking fragments or camera
IDs do not automatically constitute animals or replicated tanks.

[](https://stefanosbalaskas.github.io/AquaTrajectories/reference/aqt_spatial_support.md)

04 · Diagnostics

### Inspect spatial and temporal support

Check equal-window occupancy, image-geometry associations and
within-recording placebo cuts before interpreting phase contrasts.

[](https://stefanosbalaskas.github.io/AquaTrajectories/reference/aqt_evidence_report.md)

05 · Reproduce

### Export evidence-aware reports

Produce cautious interpretation statements, graphics and SHA-256
manifests from a source-linked synthetic research example.

[Read the evidence-safeguards
guide](https://github.com/stefanosbalaskas/AquaTrajectories/blob/main/docs/EVIDENCE_SAFEGUARDS_V1.md)[Browse
the v0.3.0 reference (205
functions)](https://stefanosbalaskas.github.io/AquaTrajectories/reference/index.md)[View
verified
implementation](https://github.com/stefanosbalaskas/AquaTrajectories/pull/109)

**Availability:** Install the immutable v0.3.0 release
(`remotes::install_github("stefanosbalaskas/AquaTrajectories", ref = "v0.3.0")`).
Historical releases remain unchanged. The safeguards are scientific
diagnostics—not certification of biological identity, causal feeding
effects or physically validated underwater 3D kinematics.

## Choose your path

[](https://stefanosbalaskas.github.io/AquaTrajectories/reference/aqt_compare_specifications.md)

In v0.2.1 · Evidence quality

### Evaluate whether results are robust

Audit estimator choices, units, pseudoreplication, spatial support,
placebo periods and research conclusions.

[](https://stefanosbalaskas.github.io/AquaTrajectories/articles/reproducible-research-release.md)

Already have trajectories

### Scientific Core 2.0: tracks to report

Use 2D/3D CSVs without video or a tracker; review QC2 source rows,
reproduce the independent numerical example, and export journal figures.

[](https://stefanosbalaskas.github.io/AquaTrajectories/articles/quickstart-five-minutes.md)

New to R

### Try a complete analysis

Five minutes: synthetic tracks → movement → event alignment → CSV
exports. Confirm expected row counts.

[](https://stefanosbalaskas.github.io/AquaTrajectories/articles/video-to-results.md)

Working with footage

### Plan video → results

Original PTS, externally trained detector, reviewable IDs, camera
geometry, explicit scientific gates.

[](https://stefanosbalaskas.github.io/AquaTrajectories/articles/plan-your-experiment.md)

Planning an experiment

### Choose your recording setup

One camera, two cameras, or existing footage: match the workflow to the
evidence your study can support.

[](https://stefanosbalaskas.github.io/AquaTrajectories/synthetic-explorer.md)

Interactive laboratory

### Explore fish tracking visually

Five invented tracks, two camera projections, occlusions, identity
switches, event markers and exportable teaching outputs.

**Released**[v0.3.0](https://github.com/stefanosbalaskas/AquaTrajectories/releases/tag/v0.3.0)
· 205 exported R functions

**Release evidence**100% executed R coverage · [M10: 65/65 R–Python
checks](https://stefanosbalaskas.github.io/AquaTrajectories/articles/research-evidence-dashboard.md)

**Scientific validity**Software contracts tested; [independent
biological validation
pending](https://stefanosbalaskas.github.io/AquaTrajectories/articles/capabilities-and-validation.md)

## Scientific Core 2.0 — independently reproducible research software

The Scientific Core 2.0 milestones introduced in historical v0.1.2 are
retained in the published v0.2.1 GitHub release: stable 2D/3D scientific
architecture; source-preserving QC2; numerical/metamorphic validation;
QC-aware publication figures; and cross-platform reproducible research.

**Historical v0.2.1 release evidence:** 188 exported R functions;
**100.0000% measured instrumented R code coverage** with zero uncovered
expressions; strict source-archive checks on Linux, Windows and macOS;
24 measured 2D/3D workloads per operating system; and a 17-row synthetic
trajectory example (10 eligible movements, 10 cm). M10 adds a bounded
exact-v0.2.1 Windows replay of historical real analytical inputs (65/65
R–Python comparisons). These are distinct software and
numerical-evidence claims, not biological accuracy percentages or
measured peak resident memory.

**[Historical v0.2.1 reproducibility
guide](https://stefanosbalaskas.github.io/AquaTrajectories/articles/reproducible-research-release.md)**
· **[v0.2.1 source and qualification
evidence](https://github.com/stefanosbalaskas/AquaTrajectories/releases/tag/v0.2.1)**
· **[Current scientific evidence
dashboard](https://stefanosbalaskas.github.io/AquaTrajectories/articles/research-evidence-dashboard.md)**

## Discover the research workflows

![Conceptual workflow: videos and metadata move through detection,
tracking, synchronized multiview geometry, uncertainty, behavioural
analysis and scientific review.](workflow.svg)

Conceptual software workflow, not an empirical performance result.

[](https://stefanosbalaskas.github.io/AquaTrajectories/articles/video-tracking.md)

01 · Acquire

### Video tracking and identities

GoPro inputs, video PTS, YOLO/ByteTrack integration, tracker exports and
manual annotation.

[](https://stefanosbalaskas.github.io/AquaTrajectories/articles/multiview-3d.md)

02 · Reconstruct

### Multiview 3D and refraction

Stereo rigs, clock diagnostics, Brown correction, air–glass–water optics
and geometric correspondence.

[](https://stefanosbalaskas.github.io/AquaTrajectories/articles/validation-and-benchmarks.md)

03 · Validate

### Scientific benchmarks

Detection F1, IDF1, holdout targets, physical XYZ error and source-truth
provenance.

[](https://stefanosbalaskas.github.io/AquaTrajectories/articles/movement-and-schooling.md)

04 · Characterize

### Movement and schooling

Speed, paths, spatial occupancy, school geometry, 3D scenes and
trajectory recurrence.

[](https://stefanosbalaskas.github.io/AquaTrajectories/articles/behavioural-models.md)

05 · Model

### Behaviour and longitudinal models

Changepoints, Gaussian HMMs, FPCA, functional curves and nested
tank/fish models.

[](https://stefanosbalaskas.github.io/AquaTrajectories/articles/uncertainty.md)

06 · Question

### Uncertainty-aware inference

Pixel, optical, identity and trajectory perturbations, with explicit
model assumptions.

[](https://stefanosbalaskas.github.io/AquaTrajectories/articles/experimental-design.md)

07 · Experiment

### Events and independent tanks

Event alignment, tank-replicated summaries and defensible inferential
units.

[](https://stefanosbalaskas.github.io/AquaTrajectories/articles/aci-workflows.md)

08 · Interact

### Animal–Computer Interaction

Telemetry, choices, access inequality and bounded device-control
research protocols.

[](https://stefanosbalaskas.github.io/AquaTrajectories/articles/all-plot-functions.md)

09 · Communicate

### All 22 plotting functions

Demonstration figures, publication storyboards, 3D projections and
reproducible graphics.

## Choose your camera configuration

The [experiment planning
guide](https://stefanosbalaskas.github.io/AquaTrajectories/articles/plan-your-experiment.md)
provides separate paths for [one-camera 2D
tracking](https://stefanosbalaskas.github.io/AquaTrajectories/articles/plan-your-experiment.html#one-camera),
[two-camera 3D
research](https://stefanosbalaskas.github.io/AquaTrajectories/articles/plan-your-experiment.html#two-cameras),
and [existing
recordings](https://stefanosbalaskas.github.io/AquaTrajectories/articles/plan-your-experiment.html#existing-recordings).
Camera count alone does not establish physically calibrated XYZ or
biological identity.

## Original video reproducibility

The [licensed DIGI4ECO video
walkthrough](https://stefanosbalaskas.github.io/AquaTrajectories/articles/real-fish-data-walkthrough.md)
converts original underwater MP4 and source CVAT tracking annotations
using actual PTS and SHA-256 provenance. These are **source-author
labels, not AquaTrajectories model predictions**; the website does not
redistribute original footage or claim unverified accuracy.

## Phase 3 — Research laboratory

The four new [research-laboratory
tools](https://stefanosbalaskas.github.io/AquaTrajectories/articles/research-laboratory.md)
move beyond static teaching figures. They include an interactive
physical **single-interface 3D reconstruction example**, an opt-in
**webR/WebAssembly runtime for executing real base R** code, a **locally
synchronized multiview evidence viewer**, and a **privacy-preserving
trajectory CSV inspector**. No original research files are uploaded.

[](https://stefanosbalaskas.github.io/AquaTrajectories/research-geometry.md)

3D Geometry

### Refracted-ray laboratory

Adjust camera baseline, water index, fish depth and localization error.
Rotate the scene and inspect geometric abstentions and synthetic XYZ
error.

[](https://stefanosbalaskas.github.io/AquaTrajectories/research-webr.md)

Executable R

### Run R through webR

On explicit request, initialize a pinned WebAssembly R runtime and
execute four bounded base-R statistical demonstrations.

[](https://stefanosbalaskas.github.io/AquaTrajectories/research-multiview.md)

Multiview review

### Inspect synchronized sources

Use local camera videos, timing manifests, 2D points, source XYZ and
event markers without manufacturing measurements.

[](https://stefanosbalaskas.github.io/AquaTrajectories/research-data-inspector.md)

Local QC

### Inspect trajectory CSVs

Check scoped identity/time duplicates, observed gaps, coordinate
integrity and download a local quality report.

These modules are research aids and synthetic teaching tools, **not**
empirical fish-detection benchmarks, verified shutter synchronization,
or underwater physical metrology. The webR page fetches its pinned
interpreter from a public CDN only after you choose to initialize it.

## Scientific teaching: four interactive laboratories

Explore deterministic examples that separate **what software computes**
from **what real biological observations establish**. Each exercise runs
locally in the browser, uses invented inputs, and links to
version-scoped R examples. Browser simulations remain separate from the
installed package.

[](https://stefanosbalaskas.github.io/AquaTrajectories/scientific-tracking-lab.md)

01 · Evaluate

### Detector and tracker lab

Move detection noise, missingness, false positives and ID switches;
inspect computed synthetic precision, recall, F1 and identity changes.

[](https://stefanosbalaskas.github.io/AquaTrajectories/math-workbench.md)

02 · Explain

### Mathematical movement workbench

Inspect velocity vectors, group polarization and camera-clock offsets
with live mathematical readouts.

[](https://stefanosbalaskas.github.io/AquaTrajectories/plot-playground.md)

03 · Explore

### Adjust scientific plots

Manipulate browser previews for three analytical plot families and
export runnable version-pinned R examples.

[](https://stefanosbalaskas.github.io/AquaTrajectories/experiment-protocol-builder.md)

04 · Plan

### Download synthetic protocols

Generate a camera/tank/session planning checklist and a blank-valued CSV
intake manifest.

These are **synthetic teaching labs**, not real-video benchmark results
or a fully executable R environment. See the [teaching
guide](https://stefanosbalaskas.github.io/AquaTrajectories/articles/scientific-teaching.md)
for interpretation and related code.

## A visual laboratory

![Stylized underwater environment showing fish silhouettes,
trajectories, camera lines and scientific observation
points.](hero-science.svg)

Original scientific illustration. The geometry is schematic, not a
measurement from a real tank.

**Start**[Five-minute reproducible
analysis](https://stefanosbalaskas.github.io/AquaTrajectories/articles/quickstart-five-minutes.md)

**Explore**[Complete workflow
atlas](https://stefanosbalaskas.github.io/AquaTrajectories/articles/workflows-atlas.md)

**Reference**[205-function guided
index](https://stefanosbalaskas.github.io/AquaTrajectories/articles/function-atlas.md)

**Research**[Evidence and validation
status](https://stefanosbalaskas.github.io/AquaTrajectories/articles/research-evidence-dashboard.md)

## Reproducible first steps

``` r

# Install the official versioned GitHub release (not yet on CRAN)
install.packages("remotes")
remotes::install_github("stefanosbalaskas/AquaTrajectories", ref = "v0.3.0")

library(aquaTrajectories)
x <- aqt_simulate_tracks(n_fish = 5, n_frames = 200)
aqt_plot_paths(x)
kin <- aqt_kinematics(x, max_gap_s = 0.1)
```

This simulator produces **synthetic random walks**, not biologically
calibrated fish movement.

## Interactive synthetic trajectory explorer

Explore five invented trajectories in 3D, top, side and front
projections. New learning controls demonstrate camera-local occlusion
and ID switching: the synthetic positions remain the same while the
apparent labels can change. This is a **browser-only teaching
illustration**, not a real synchronized multiview recording or a
validated tracking benchmark.

[Open interactive synthetic
explorer](https://stefanosbalaskas.github.io/AquaTrajectories/synthetic-explorer.md)[Understand
occlusions and track
IDs](https://stefanosbalaskas.github.io/AquaTrajectories/articles/identity-occlusion-tutorial.md)

## Transparent evidence and reproducible figures

Before interpreting biological results, consult the [capability and
validation
matrix](https://stefanosbalaskas.github.io/AquaTrajectories/articles/capabilities-and-validation.md),
the [research evidence
dashboard](https://stefanosbalaskas.github.io/AquaTrajectories/articles/research-evidence-dashboard.md),
and the [experiment design starter
kit](https://stefanosbalaskas.github.io/AquaTrajectories/articles/experiment-starter-kit.md).
The dashboard links to reproducible tests and original source-evidence
contracts; it does not invent benchmark accuracies.

## Explore all 22 plotting functions

The new [complete plotting-function visual
atlas](https://stefanosbalaskas.github.io/AquaTrajectories/articles/all-plot-functions.md)
documents **all 22 `aqt_plot_*` exports**: 16 actual base-R plotting
outputs reproduced from openly labeled synthetic inputs, and six
separately labeled projected input previews for optional interactive
`rgl` plots. Search by function name or scientific category, inspect
scientific limitations, and copy the runnable calls. No projected
preview is presented as a captured native `rgl` scene.

## Five complete, runnable publication figures

The [five-figure reproducible
workbook](https://stefanosbalaskas.github.io/AquaTrajectories/articles/five-figure-workbook.md)
exercises actual native plotting functions with openly labeled
**synthetic** data for feeding phases, physical XYZ error illustrations,
replicated-tank occupancy, event-aligned speed, and heading roses. All
five plots include source code and retain their scientific
interpretation limits.

## Project and release information

- [Qualified v0.3.0 source and
  evidence](https://stefanosbalaskas.github.io/AquaTrajectories/articles/v030-qualification.md)

- [GitHub source](https://github.com/stefanosbalaskas/AquaTrajectories)

- [Official v0.3.0 GitHub
  release](https://github.com/stefanosbalaskas/AquaTrajectories/releases/tag/v0.3.0)

- [Historical v0.2.1 GitHub
  release](https://github.com/stefanosbalaskas/AquaTrajectories/releases/tag/v0.2.1)

- [Historical v0.1.1 Zenodo DOI:
  10.5281/zenodo.24262905](https://doi.org/10.5281/zenodo.24262905) ·
  [Download
  BibTeX](https://stefanosbalaskas.github.io/AquaTrajectories/AquaTrajectories-v0.1.1.bib)

- [Current scientific methods and validation
  protocols](https://github.com/stefanosbalaskas/AquaTrajectories/tree/v0.3.0/docs)

- [Function
  documentation](https://stefanosbalaskas.github.io/AquaTrajectories/reference/index.md)
  · [Publication
  figures](https://stefanosbalaskas.github.io/AquaTrajectories/articles/publication-figures.md)
