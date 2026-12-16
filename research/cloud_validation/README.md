# Cloud-only biological reference phase

Frozen parent: c3834b67849f35f341498739bc1116e3db292bce.
The CRAN candidate and qualified habitat branch remain unchanged.

## Stage 1: real AquaPose output interoperability

Version DOI: 10.5281/zenodo.22264079.
Tutorial: https://aquapose.readthedocs.io/en/latest/getting-started/tutorial.html
This dataset contains a real 30-second 12-camera sequence and published
reference midlines. The workflow downloads the approximately 206 MB archive
into ephemeral GitHub Actions storage, validates every manifest file and
extracts only the published reference_outputs/outputs.h5 (spline-derived midlines) into a temporary directory. It reports
identity/frame support, missing geometry, reprojection residuals and
source-derived polyline length in native units; no raw footage or weights
are uploaded to artifacts. The published output is algorithm-derived, not
independent biological truth. No new GPU inference is performed.

## Stage 2: external measurements

FishSizing core and metadata, DOI 10.5281/zenodo.19408363, includes manual
pre-immersion total lengths, identity metadata and stereo calibration.
First inspect the public file inventory and sizes, then acquire only the
small metadata and one eligible synchronized recording on a runner.
Prespecify identity matching, length endpoint and calibration conditions
before scoring. A midline polyline is not automatically equivalent to
manual total length. Treat source-provided model results as comparator
outputs, not true measured lengths.

## Stage 3: GPU

Use a free or explicitly authorized GPU runtime, not the user's drive.
Keep the source URLs and version identifiers in a run manifest, use
temporary scratch and only retain compact numerical evidence. Respect
upstream model/code licenses; do not redistribute model weights or videos.
GPU training, new inference and physical validation remain pending until
actual execution and independent reference evidence. No paid resources,
CRAN changes or release publication are authorized by this phase.
