# Independent empirical validation protocol (prospective, not executed)

## Separate claims and evidence

1. **File interoperability:** use the published OceanXL archive MD5 and
   source hashes; report model counts, parse failures, and source reprojection
   residuals. These residuals are not independent physical truth.
2. **Rendering:** compare a pinned upstream CUDA build and the native bounded
   reference renderer on identical camera matrices, Gaussian fields and image
   sizes. Report pixel RMSE, PSNR, SSIM, wall time and peak memory, separately
   for DC-only, higher-order SH and DoG. The bounded R renderer supports
   these as reference modes, but independent CPU numerical agreement is
   not CUDA renderer parity or a reproduction of OceanXL training.
3. **Dynamic anatomy:** externally reviewed simultaneous keypoint annotations
   in at least two calibrated cameras, explicit identity and missingness,
   and independently measured anatomical distances where available.
4. **Physical metrology:** surveyed noncoplanar targets not used in fitting,
   repeat captures under representative tank optics, independent time markers,
   and prespecified numeric error tolerances in physical units.

## Physical experiment design

Use distinct calibration and validation targets, sessions and, where feasible,
independent tanks. Sample depths, lateral positions, viewing angles and
turbidity strata relevant to the intended deployment. Record target-survey
method, its uncertainty and traceability; camera housing geometry and
refractive indices; clock markers and calibration/software versions.
Predeclare error tolerances from the intended biological endpoint rather
than choosing them after viewing results. Retain all failed observations.

For each independent trial, run aqt_target_trial_table() followed by
aqt_target_holdout_benchmark(). Pass that result to
aqt_habitat_physical_gate() with prespecified trial RMSE, target error,
valid fraction and support thresholds. Require every trial to pass; a
pooled average must not hide a poorly performing tank or depth.
Report per-trial and per-stratum XYZ RMSE, absolute errors, signed bias,
failure counts and uncertainty. If a confidence interval is needed,
resample independent experimental units, not correlated frame-level rows.
Independent truth and external calibration are not certified by these APIs.

## Dynamic fish-body measurements

The current API accepts paired anatomical keypoints, not detector predictions
without correspondence review. Validate keypoint detection, identity and clock
alignment separately. Test held-out fish and capture sessions; compare
reconstructed landmark distances against independent physical reference
measurements, including measurement uncertainty. Report missingness and
geometric rejection by body region, depth and occlusion. Skeleton edge sums
are not body surface area, volume or automatically certified total length.
Full dynamic mesh recovery needs synchronized silhouettes or multiple
views and independent surface/shape reference evidence.

## Release evidence ledger

- Exact source commit, dependency versions, platform check logs and source hash.
- Numerical and malformed-input tests, actual measured coverage.
- Real archive identifiers, checksums and per-scene import results.
- Pinned external rendering comparison, if actually executed.
- Empirical target/animal datasets and prespecified analysis plan, if obtained.
- Unmet criteria remain labelled pending; no invented field measurements.

This protocol is an executable-analysis design around existing APIs, not a
claim that external measurement collection has occurred.
