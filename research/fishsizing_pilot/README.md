# Prospective bounded length pilot

This protocol is fixed before observing the output lengths. Execute the manual
workflow only after the previous bounded source intake succeeds. Reacquire one
recording, Fish 0, under the same byte and scratch limits. Use source-pinned
FishSizing YOLO segmentation weights and underwater stereo YAMLs, without
claiming an independent calibration or full upstream pipeline replication.
Select left image ordinals 0, 5, 10, 15, 20, 25 of the first 30 messages.
Pair unique header times within 20 ms. Directly rectify to half resolution;
require one non-border mask per view, at least 30% mask support, 500 valid
stereo matches, left/right disparity consistency, 0.1–3.2 m depth, a leading
axis variance ratio at least 3 and elevation at most 30 degrees. Retain every
rejection. Bound geometry to 4000 deterministically selected points per frame.

Primary endpoint: robust longitudinal extent (1st–99th percentiles of leading
PCA axis), not an anatomically reviewed total length. Compare descriptively to
the manual 31.5 cm reference; do not infer accuracy, confidence intervals or
population performance from one fish. Native aquaTrajectories DLT and
independent rectified disparity coordinates must agree on accepted matches.
No tuning to the reference, no model/video/point data artifacts. If no frames
pass, report no estimate; this is a valid negative result.

Execution gate: prior selective intake run 49883889946 or 49885267342 must
have succeeded. The pilot can be launched manually, or through an intentional
single commit touching this README with exact message `Execute qualified
FishSizing pilot once` (one line). Regular pushes run geometry tests only.
Large-data intake is now manual-only to avoid duplicate acquisition on edits.

Biological scope: Fish 0 belongs to Dataset A, recorded post-mortem to
simulate swimming (source Dataset_description.md, pinned upstream commit).
Do not treat this pilot as live-fish behavioral validation. The separate
model/calibration preflight must pass before starting the expensive real pilot.
The preflight loads the pinned segmentation checkpoint, runs one synthetic
raster and checks actual source-calibration maps and stereo matcher APIs.
It does not measure fish or establish segmentation quality.
