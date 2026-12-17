# Physical validation v0.3.0 — staged development protocol

Baseline: main cc4dc78275ae2ef880636a02b12a3a14975f92ef. Keep released v0.2.1 and cran/resubmission-0.2.2 unchanged. No scientific release authorization is implied.

## A. Axis failure analysis
Historical frozen D pilot: 0/6 accepted; 5 rejected by optical-axis tilt gate, 1 by bilateral segmentation. The historical quantity asin(abs(v_z)) is angle from rectified image plane (camera z is depth), not world-horizontal elevation without extrinsic gravity evidence. Do not retroactively relabel acceptance. Reuse identical hashed prefix and frozen model, matcher, rectification and acceptance code; verify old counts and rejections. Report PCA axis fractions, camera XYZ SD, depth/disparity quantiles, image-plane orientation and four fixed sensitivity variants: historical sample, all supported points, central 90% depth, local mean 16-neighbor distance median + 3 scaled MAD. These are exploratory, not the upstream SOR/HDBSCAN/plane-clipping pipeline and not length estimates. No raw image or point-cloud redistribution; one 32 MiB prefix, 64 MiB attempted range cap.

## B. Prospective holdout intake
From FishSizing source commit 69a365f4513c4e3fd3d634bd98c73b933ddd94c1, metadata blob 20eaf790c768c6b6475b1092b1c2ee104ff224f0, select smallest declared single-fish recording per previously unused identity with >=30 images each view, then lexicographic bag name for ties. Fish 0 excluded. Selection does not depend on manual length, measured accuracy, or future model predictions.

| Specimen | Declared recording | Left/right count | Declared GB |
|---|---|---:|---:|
| Fish 1 | stereo_camera_images_2024-11-28-13-08-34_0_compressed.bag | 133/133 | 0.48 |
| Fish 3 | stereo_camera_images_2025-05-08-11-20-39_3_compressed.bag | 31/31 | 0.13 |

Metadata only, not verified archive members, unobserved by the new AquaTrajectories pipeline; overlap with upstream model training is unknown. Freeze geometry and review protocol before intake. Separate A post-mortem and B free-swimming cohorts; never count repeated frames as independent fish. Use source-linked paired snout/caudal endpoint review, explicit total/fork/standard length, two blinded reviewers where feasible, adjudication, raw calibration conventions, independent physical reference provenance and declared abstentions. Report per-fish bias, MAE, RMSE, coverage and uncertainty at specimen level; no population inference from two holdouts. If paired calibration or reviewed endpoints unavailable, record no-estimate. No length-based tuning.

## C. External data
FishSizing: Muntaner-Gonzalez et al. (2026), DOI 10.3389/fmars.2026.1850912; data DOI 10.5281/zenodo.19408363, CC BY 4.0 per repository description. Physical manual total lengths and calibrated stereo metadata. Published method uses SOR, HDBSCAN and anatomical clipping before PCA; our diagnostic variants are not a reproduction of those operations.

OzFish: AIMS/UWA/Curtin (2019), DOI 10.25845/5e28f062c5097, https://github.com/open-AIMS/ozfish. Expert EventMeasure nose/tail coordinates and measurement in mm, not independent caliper truth. Marrable et al. (2023), DOI 10.3389/fmars.2023.1171625, report calibration availability for A/E prefixes. Obtain bounded metadata and confirm endpoint semantics, calibration and source licence before arithmetic replay. Publisher README links to Pawsey measurement files but direct browser retrieval unavailable. No raw data acquisition claim. Distinguish expert photogrammetric agreement from independent physical accuracy.

## D. CPU/GPU
Same-algorithm float64 rectified DLT batched SVD (PyTorch CPU and CUDA where available) against analytic disparity reconstruction, 1,000 exact and 1,000 noisy pairs plus four invalid cases, 1e-8 m absolute tolerance, three repeats. Report actual device, precision, version, validity agreement and timings including transfer. CUDA unavailable = not executed; --require-cuda fails closed. Distinct from CPU SGBM versus GPU SGM, which are different matching implementations and need separate empirical quality evaluation (https://docs.opencv.org/4.13.0/d1/ddc/classcv_1_1cuda_1_1StereoSGM.html). No paid or self-hosted GPU provisioned.

## E. Release gates
1. Exact development source package and cross-platform R check; full API docs, measured expression coverage and regression tests.
2. Independent numeric and CPU/GPU comparison evidence, with unexecuted GPU explicitly disclosed.
3. Prospective independent anatomical/physical endpoints, report failures and holdout support; no scientific claims until gates met.
4. Version-specific website, release metadata and reproducibility manifest with checksums.
5. Formal engineering release only after exact-source qualification, explicit scientific limitations and review; no automatic tag or CRAN upload. Biological/physical certification remains a distinct gate, not inferred from code coverage.
