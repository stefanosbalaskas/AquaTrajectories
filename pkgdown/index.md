<section class="aqt-hero aqt-v030-hero" aria-label="Qualified AquaTrajectories version 0.3.0">
<p class="aqt-eyebrow">AQUATRAJECTORIES / SCIENTIFIC RESEARCH SOFTWARE</p>
<h1>Explore aquatic movement with AquaTrajectories 0.3.0</h1>
<p>From tracked observations to reproducible aquatic movement science. Analyze 2D and 3D trajectories, reconstruct calibrated scenes, review anatomical landmarks, quantify uncertainty and generate publication-ready results.</p>
<div class="aqt-cta"><a href="articles/v030-qualification.html">Explore v0.3.0 qualification</a><a href="articles/function-atlas.html">Browse all 205 functions</a><a href="articles/quickstart-five-minutes.html">Start a five-minute analysis</a></div>
<div class="aqt-v030-metrics" aria-label="Exact-source engineering qualification"><div><strong>205</strong><span>documented R functions</span></div><div><strong>100%</strong><span>measured R expression coverage</span></div><div><strong>3</strong><span>operating systems passed</span></div><div><strong>19/19</strong><span>active qualification checks passed</span></div></div>
<p class="aqt-v030-boundary"><strong>Latest published and engineering-qualified release:</strong> <a href="https://github.com/stefanosbalaskas/AquaTrajectories/releases/tag/v0.3.0" style="color:#a6f1ee">v0.3.0</a> · 19 December 2026. Independent physical accuracy and CUDA validation are not established.</p>
</section>

<div class="aqt-version-strip" aria-label="Version and evidence boundaries"><div><strong>Use the qualified release</strong><p>Install immutable tag v0.3.0, which points to the exact qualified source commit.</p><a href="articles/v030-qualification.html#install">Version-specific installation</a></div><div><strong>Use published release</strong><p>v0.3.0 · 205 documented R exports · 16 reference categories.</p><a href="https://github.com/stefanosbalaskas/AquaTrajectories/releases/tag/v0.3.0">Download official v0.3.0</a></div><div><strong>Interpret evidence correctly</strong><p>Software tests are not physical fish-length validation. Cite the published v0.3.0 archive: <a href="https://doi.org/10.5281/zenodo.25429639">10.5281/zenodo.25429639</a>.</p><a href="articles/research-evidence-dashboard.html">Read evidence boundaries</a></div></div>

## What's new in 0.3.0

<div class="aqt-cardgrid aqt-v030-featuregrid">
<a class="aqt-card" href="reference/aqt_habitat_scene.html"><div class="aqt-kicker">17 new R functions · habitat</div><h3>Underwater habitat and spatial geometry</h3><p>Import point scenes, register coordinate frames using holdouts, calculate proximity, and inspect external-render overlays and Gaussian previews.</p></a>
<a class="aqt-card" href="reference/aqt_habitat_body_reconstruct.html"><div class="aqt-kicker">Anatomical geometry</div><h3>Reconstruct reviewed body landmarks</h3><p>Use calibrated multiview observations, temporal and geometric rejection gates, explicit missingness and conditional body measurements.</p></a>
<a class="aqt-card" href="articles/v030-qualification.html#annotation"><div class="aqt-kicker">Optional Python interoperability</div><h3>Keypoint Draft review interchange</h3><p>Five-landmark fish template, original pixel coordinates, review provenance and paired-camera fork-chord audit. Tested with four upstream synthetic projects.</p></a>
<a class="aqt-card" href="articles/cloud-validation.html"><div class="aqt-kicker">Evidence · real and synthetic</div><h3>Research validation and negative results</h3><p>48 actual CPU inferences, 6,000 numerical comparisons, 600 synthetic contamination clouds and explicit acquisition limits.</p></a>
<a class="aqt-card" href="articles/function-atlas.html"><div class="aqt-kicker">Complete API</div><h3>205 documented functions</h3><p>Browse 16 scientific reference categories from data import through statistical analysis, visualization and habitat research.</p></a>
<a class="aqt-card" href="articles/research-laboratory.html"><div class="aqt-kicker">Interactive browser laboratory</div><h3>Explore methods before collecting data</h3><p>Inspect refracted rays, synchronized local video and trajectory CSVs, or execute bounded R examples via webR.</p></a>
</div>

## Evidence at a glance

<div class="aqt-statusbar" role="group" aria-label="Bounded v0.3.0 evidence"><div><strong>Software qualification</strong><span>100% measured R expression coverage; 8,768 instrumented records; zero uncovered expressions. <a href="articles/v030-qualification.html">Exact source and CI</a>.</span></div><div><strong>Numerical oracle</strong><span>6,000 CPU coordinate comparisons; maximum discrepancy 2.18e-14 m in a synthetic rectified DLT fixture.</span></div><div><strong>Physical validation</strong><span>0/6 accepted stereo frames in one specimen. No length estimate; CUDA not executed.</span></div></div>

<div class="aqt-figure"><img src="cloud-validation-eligibility.svg" alt="Bilateral segmentation eligibility in six stereo pairs increased from 2/6 in baseline to 5/6 in configuration D; final physical acceptance was 0/6." loading="lazy"></div>
<p class="aqt-figure-caption">Actual same-specimen segmentation eligibility; not labelled detection precision or physical measurement accuracy.</p>

<div class="aqt-note"><strong>Historical real-data analytical replay (M10):</strong> v0.2.1 reproduced 65/65 R–Python comparisons on frozen BrackishMOT analytical inputs, without rerunning detector/tracker inference. <a href="articles/research-evidence-dashboard.html">Read the evidence dashboard</a> · <a href="articles/reproducible-research-release.html">Reproduce v0.2.1</a>.</div>

## Evidence safeguards — know what your trajectory data can support

The new evidence layer is designed to expose specification sensitivity, unverified units, pseudoreplication and weak spatial comparisons before they become publication claims. It builds on existing QC 2.0, source-row provenance and publication graphics, and **does not require automatic fish detection or video input**.

<div class="aqt-cardgrid">
<a class="aqt-card" href="reference/aqt_compare_specifications.html"><div class="aqt-kicker">01 · Robustness</div><h3>Compare defensible estimators</h3><p>Contrast pooled, time-window, fragment and track-weighted descriptions; report denominators and flag sign reversals rather than hiding them.</p></a>
<a class="aqt-card" href="reference/aqt_measurement_contract.html"><div class="aqt-kicker">02 · Measurement</div><h3>Respect measurement units</h3><p>Separate pixel coordinates, source-reported depth and independently calibrated physical XYZ. Mixed-axis previews are display-only.</p></a>
<a class="aqt-card" href="reference/aqt_inference_readiness.html"><div class="aqt-kicker">03 · Inference</div><h3>Audit independent units</h3><p>Identify the defensible unit of analysis; tracking fragments or camera IDs do not automatically constitute animals or replicated tanks.</p></a>
<a class="aqt-card" href="reference/aqt_spatial_support.html"><div class="aqt-kicker">04 · Diagnostics</div><h3>Inspect spatial and temporal support</h3><p>Check equal-window occupancy, image-geometry associations and within-recording placebo cuts before interpreting phase contrasts.</p></a>
<a class="aqt-card" href="reference/aqt_evidence_report.html"><div class="aqt-kicker">05 · Reproduce</div><h3>Export evidence-aware reports</h3><p>Produce cautious interpretation statements, graphics and SHA-256 manifests from a source-linked synthetic research example.</p></a>
</div>

<div class="aqt-cta"><a href="https://github.com/stefanosbalaskas/AquaTrajectories/blob/main/docs/EVIDENCE_SAFEGUARDS_V1.md">Read the evidence-safeguards guide</a><a href="reference/index.html">Browse the v0.3.0 reference (205 functions)</a><a href="https://github.com/stefanosbalaskas/AquaTrajectories/pull/109">View verified implementation</a></div>

**Availability:** Install the immutable v0.3.0 release (`remotes::install_github("stefanosbalaskas/AquaTrajectories", ref = "v0.3.0")`). Historical releases remain unchanged. The safeguards are scientific diagnostics—not certification of biological identity, causal feeding effects or physically validated underwater 3D kinematics.

## Choose your path

<div class="aqt-cardgrid aqt-entrygrid">
<a class="aqt-card" href="reference/aqt_compare_specifications.html"><div class="aqt-kicker">In v0.2.1 · Evidence quality</div><h3>Evaluate whether results are robust</h3><p>Audit estimator choices, units, pseudoreplication, spatial support, placebo periods and research conclusions.</p></a>
<a class="aqt-card" href="articles/reproducible-research-release.html"><div class="aqt-kicker">Already have trajectories</div><h3>Scientific Core 2.0: tracks to report</h3><p>Use 2D/3D CSVs without video or a tracker; review QC2 source rows, reproduce the independent numerical example, and export journal figures.</p></a>
<a class="aqt-card" href="articles/quickstart-five-minutes.html"><div class="aqt-kicker">New to R</div><h3>Try a complete analysis</h3><p>Five minutes: synthetic tracks → movement → event alignment → CSV exports. Confirm expected row counts.</p></a>
<a class="aqt-card" href="articles/video-to-results.html"><div class="aqt-kicker">Working with footage</div><h3>Plan video → results</h3><p>Original PTS, externally trained detector, reviewable IDs, camera geometry, explicit scientific gates.</p></a>
<a class="aqt-card" href="articles/plan-your-experiment.html"><div class="aqt-kicker">Planning an experiment</div><h3>Choose your recording setup</h3><p>One camera, two cameras, or existing footage: match the workflow to the evidence your study can support.</p></a>
<a class="aqt-card" href="synthetic-explorer.html"><div class="aqt-kicker">Interactive laboratory</div><h3>Explore fish tracking visually</h3><p>Five invented tracks, two camera projections, occlusions, identity switches, event markers and exportable teaching outputs.</p></a>
</div>

<div class="aqt-statusbar" role="group" aria-label="Current release and scientific evidence">
  <div><strong>Released</strong><span><a href="https://github.com/stefanosbalaskas/AquaTrajectories/releases/tag/v0.3.0">v0.3.0</a> · 205 exported R functions</span></div>
  <div><strong>Release evidence</strong><span>100% executed R coverage · <a href="articles/research-evidence-dashboard.html">M10: 65/65 R–Python checks</a></span></div>
  <div><strong>Scientific validity</strong><span>Software contracts tested; <a href="articles/capabilities-and-validation.html">independent biological validation pending</a></span></div>
</div>

## Scientific Core 2.0 — independently reproducible research software

The Scientific Core 2.0 milestones introduced in historical v0.1.2 are retained in the published v0.2.1 GitHub release: stable 2D/3D scientific architecture; source-preserving QC2; numerical/metamorphic validation; QC-aware publication figures; and cross-platform reproducible research.

**Historical v0.2.1 release evidence:** 188 exported R functions; **100.0000% measured instrumented R code coverage** with zero uncovered expressions; strict source-archive checks on Linux, Windows and macOS; 24 measured 2D/3D workloads per operating system; and a 17-row synthetic trajectory example (10 eligible movements, 10 cm). M10 adds a bounded exact-v0.2.1 Windows replay of historical real analytical inputs (65/65 R–Python comparisons). These are distinct software and numerical-evidence claims, not biological accuracy percentages or measured peak resident memory.

**[Historical v0.2.1 reproducibility guide](articles/reproducible-research-release.html)** · **[v0.2.1 source and qualification evidence](https://github.com/stefanosbalaskas/AquaTrajectories/releases/tag/v0.2.1)** · **[Current scientific evidence dashboard](articles/research-evidence-dashboard.html)**

## Discover the research workflows

<div class="aqt-figure"><img src="workflow.svg" alt="Conceptual workflow: videos and metadata move through detection, tracking, synchronized multiview geometry, uncertainty, behavioural analysis and scientific review." loading="lazy"></div>
<p class="aqt-figure-caption">Conceptual software workflow, not an empirical performance result.</p>

<div class="aqt-cardgrid">
<a class="aqt-card" href="articles/video-tracking.html"><div class="aqt-kicker">01 · Acquire</div><h3>Video tracking and identities</h3><p>GoPro inputs, video PTS, YOLO/ByteTrack integration, tracker exports and manual annotation.</p></a>
<a class="aqt-card" href="articles/multiview-3d.html"><div class="aqt-kicker">02 · Reconstruct</div><h3>Multiview 3D and refraction</h3><p>Stereo rigs, clock diagnostics, Brown correction, air–glass–water optics and geometric correspondence.</p></a>
<a class="aqt-card" href="articles/validation-and-benchmarks.html"><div class="aqt-kicker">03 · Validate</div><h3>Scientific benchmarks</h3><p>Detection F1, IDF1, holdout targets, physical XYZ error and source-truth provenance.</p></a>
<a class="aqt-card" href="articles/movement-and-schooling.html"><div class="aqt-kicker">04 · Characterize</div><h3>Movement and schooling</h3><p>Speed, paths, spatial occupancy, school geometry, 3D scenes and trajectory recurrence.</p></a>
<a class="aqt-card" href="articles/behavioural-models.html"><div class="aqt-kicker">05 · Model</div><h3>Behaviour and longitudinal models</h3><p>Changepoints, Gaussian HMMs, FPCA, functional curves and nested tank/fish models.</p></a>
<a class="aqt-card" href="articles/uncertainty.html"><div class="aqt-kicker">06 · Question</div><h3>Uncertainty-aware inference</h3><p>Pixel, optical, identity and trajectory perturbations, with explicit model assumptions.</p></a>
<a class="aqt-card" href="articles/experimental-design.html"><div class="aqt-kicker">07 · Experiment</div><h3>Events and independent tanks</h3><p>Event alignment, tank-replicated summaries and defensible inferential units.</p></a>
<a class="aqt-card" href="articles/aci-workflows.html"><div class="aqt-kicker">08 · Interact</div><h3>Animal–Computer Interaction</h3><p>Telemetry, choices, access inequality and bounded device-control research protocols.</p></a>
<a class="aqt-card" href="articles/all-plot-functions.html"><div class="aqt-kicker">09 · Communicate</div><h3>All 22 plotting functions</h3><p>Demonstration figures, publication storyboards, 3D projections and reproducible graphics.</p></a>
</div>

## Choose your camera configuration

The [experiment planning guide](articles/plan-your-experiment.html) provides separate paths for [one-camera 2D tracking](articles/plan-your-experiment.html#one-camera), [two-camera 3D research](articles/plan-your-experiment.html#two-cameras), and [existing recordings](articles/plan-your-experiment.html#existing-recordings). Camera count alone does not establish physically calibrated XYZ or biological identity.

## Original video reproducibility

The [licensed DIGI4ECO video walkthrough](articles/real-fish-data-walkthrough.html) converts original underwater MP4 and source CVAT tracking annotations using actual PTS and SHA-256 provenance. These are **source-author labels, not AquaTrajectories model predictions**; the website does not redistribute original footage or claim unverified accuracy.

## Phase 3 — Research laboratory

The four new <a href="articles/research-laboratory.html">research-laboratory tools</a> move beyond static teaching figures. They include an interactive physical **single-interface 3D reconstruction example**, an opt-in **webR/WebAssembly runtime for executing real base R** code, a **locally synchronized multiview evidence viewer**, and a **privacy-preserving trajectory CSV inspector**. No original research files are uploaded.

<div class="aqt-cardgrid aqt-research-grid">
<a class="aqt-card" href="research-geometry.html"><div class="aqt-kicker">3D Geometry</div><h3>Refracted-ray laboratory</h3><p>Adjust camera baseline, water index, fish depth and localization error. Rotate the scene and inspect geometric abstentions and synthetic XYZ error.</p></a>
<a class="aqt-card" href="research-webr.html"><div class="aqt-kicker">Executable R</div><h3>Run R through webR</h3><p>On explicit request, initialize a pinned WebAssembly R runtime and execute four bounded base-R statistical demonstrations.</p></a>
<a class="aqt-card" href="research-multiview.html"><div class="aqt-kicker">Multiview review</div><h3>Inspect synchronized sources</h3><p>Use local camera videos, timing manifests, 2D points, source XYZ and event markers without manufacturing measurements.</p></a>
<a class="aqt-card" href="research-data-inspector.html"><div class="aqt-kicker">Local QC</div><h3>Inspect trajectory CSVs</h3><p>Check scoped identity/time duplicates, observed gaps, coordinate integrity and download a local quality report.</p></a>
</div>

These modules are research aids and synthetic teaching tools, **not** empirical fish-detection benchmarks, verified shutter synchronization, or underwater physical metrology. The webR page fetches its pinned interpreter from a public CDN only after you choose to initialize it.

## Scientific teaching: four interactive laboratories

Explore deterministic examples that separate **what software computes** from **what real biological observations establish**. Each exercise runs locally in the browser, uses invented inputs, and links to version-scoped R examples. Browser simulations remain separate from the installed package.

<div class="aqt-cardgrid aqt-teaching-grid">
<a class="aqt-card" href="scientific-tracking-lab.html"><div class="aqt-kicker">01 · Evaluate</div><h3>Detector and tracker lab</h3><p>Move detection noise, missingness, false positives and ID switches; inspect computed synthetic precision, recall, F1 and identity changes.</p></a>
<a class="aqt-card" href="math-workbench.html"><div class="aqt-kicker">02 · Explain</div><h3>Mathematical movement workbench</h3><p>Inspect velocity vectors, group polarization and camera-clock offsets with live mathematical readouts.</p></a>
<a class="aqt-card" href="plot-playground.html"><div class="aqt-kicker">03 · Explore</div><h3>Adjust scientific plots</h3><p>Manipulate browser previews for three analytical plot families and export runnable version-pinned R examples.</p></a>
<a class="aqt-card" href="experiment-protocol-builder.html"><div class="aqt-kicker">04 · Plan</div><h3>Download synthetic protocols</h3><p>Generate a camera/tank/session planning checklist and a blank-valued CSV intake manifest.</p></a>
</div>

These are **synthetic teaching labs**, not real-video benchmark results or a fully executable R environment. See the [teaching guide](articles/scientific-teaching.html) for interpretation and related code.

## A visual laboratory

<div class="aqt-figure"><img src="hero-science.svg" alt="Stylized underwater environment showing fish silhouettes, trajectories, camera lines and scientific observation points." loading="lazy"></div>
<p class="aqt-figure-caption">Original scientific illustration. The geometry is schematic, not a measurement from a real tank.</p>

<div class="aqt-steps">
<div class="aqt-step"><strong>Start</strong><a href="articles/quickstart-five-minutes.html">Five-minute reproducible analysis</a></div>
<div class="aqt-step"><strong>Explore</strong><a href="articles/workflows-atlas.html">Complete workflow atlas</a></div>
<div class="aqt-step"><strong>Reference</strong><a href="articles/function-atlas.html">205-function guided index</a></div>
<div class="aqt-step"><strong>Research</strong><a href="articles/research-evidence-dashboard.html">Evidence and validation status</a></div>
</div>

## Reproducible first steps

```r
# Install the official versioned GitHub release (not yet on CRAN)
install.packages("remotes")
remotes::install_github("stefanosbalaskas/AquaTrajectories", ref = "v0.3.0")

library(aquaTrajectories)
x <- aqt_simulate_tracks(n_fish = 5, n_frames = 200)
aqt_plot_paths(x)
kin <- aqt_kinematics(x, max_gap_s = 0.1)
```

This simulator produces **synthetic random walks**, not biologically calibrated fish movement.

## Interactive synthetic trajectory explorer

Explore five invented trajectories in 3D, top, side and front projections. New learning controls demonstrate camera-local occlusion and ID switching: the synthetic positions remain the same while the apparent labels can change. This is a **browser-only teaching illustration**, not a real synchronized multiview recording or a validated tracking benchmark.

<div class="aqt-cta"><a href="synthetic-explorer.html">Open interactive synthetic explorer</a><a href="articles/identity-occlusion-tutorial.html">Understand occlusions and track IDs</a></div>

## Transparent evidence and reproducible figures

Before interpreting biological results, consult the [capability and validation matrix](articles/capabilities-and-validation.html), the [research evidence dashboard](articles/research-evidence-dashboard.html), and the [experiment design starter kit](articles/experiment-starter-kit.html). The dashboard links to reproducible tests and original source-evidence contracts; it does not invent benchmark accuracies.

## Explore all 22 plotting functions

The new [complete plotting-function visual atlas](articles/all-plot-functions.html) documents **all 22 `aqt_plot_*` exports**: 16 actual base-R plotting outputs reproduced from openly labeled synthetic inputs, and six separately labeled projected input previews for optional interactive `rgl` plots. Search by function name or scientific category, inspect scientific limitations, and copy the runnable calls. No projected preview is presented as a captured native `rgl` scene.

## Five complete, runnable publication figures

The [five-figure reproducible workbook](articles/five-figure-workbook.html) exercises actual native plotting functions with openly labeled **synthetic** data for feeding phases, physical XYZ error illustrations, replicated-tank occupancy, event-aligned speed, and heading roses. All five plots include source code and retain their scientific interpretation limits.

## Project and release information

- [Qualified v0.3.0 source and evidence](articles/v030-qualification.html)

- [GitHub source](https://github.com/stefanosbalaskas/AquaTrajectories)
- [Official v0.3.0 GitHub release](https://github.com/stefanosbalaskas/AquaTrajectories/releases/tag/v0.3.0)
- [Historical v0.2.1 GitHub release](https://github.com/stefanosbalaskas/AquaTrajectories/releases/tag/v0.2.1)
- [Current v0.3.0 Zenodo DOI: 10.5281/zenodo.25429639](https://doi.org/10.5281/zenodo.25429639) · [Download BibTeX](AquaTrajectories-v0.3.0.bib)
- [Historical v0.1.1 Zenodo DOI: 10.5281/zenodo.24262905](https://doi.org/10.5281/zenodo.24262905) · [Download BibTeX](AquaTrajectories-v0.1.1.bib)
- [Current scientific methods and validation protocols](https://github.com/stefanosbalaskas/AquaTrajectories/tree/v0.3.0/docs)
- [Function documentation](reference/index.html) · [Publication figures](articles/publication-figures.html)
