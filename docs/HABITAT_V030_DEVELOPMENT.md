# Habitat-aware aquatic movement: isolated development, v0.3.0.9000

This branch is separate from the qualified CRAN 0.2.2 source. It adds
17 documented native R exports (205 total). It does not publish a release,
change a historic tag, submit to CRAN or deploy the development site.

## Upstream and interoperability

- Wang et al. (2026), OceanXL, DOI 10.1145/3829340.3842316.
  Project: https://wanghaoran16.github.io/OceanXL-Large-scale-Underwater-3D-Gaussian-Splatting/
- Upstream pipeline: https://github.com/WangHaoran16/OceanXL-Large-scale-Underwater-3D-Gaussian-Splatting-via-Block-Partitioning-and-Adaptive-Pruning
  Its documentation specifies CUDA training, COLMAP input and a merged PLY output.
  No upstream implementation is copied or bundled.
- Abyssal (ISRO/KWAJ), https://doi.org/10.5281/zenodo.21824088 (3.0 GB ZIP).
- OceanXplore (Komodo/Amirantes1/Amirantes2),
  https://doi.org/10.5281/zenodo.22960167 (2.3 GB ZIP).
  The public records specify CC BY 4.0. Images, videos and calibration models
  are not distributed or downloaded by package tests.
- COLMAP format: https://colmap.github.io/format.html

## End-to-end workflow

1. Download the datasets yourself under their terms, or use your own
   reconstructed scene. Use aqt_habitat_dataset_catalog() and
   aqt_habitat_archive_audit() to verify the published archive MD5 and
   record local SHA-256 and member inventory. No automatic extraction.
2. Run OceanXL externally in a suitable CUDA environment if desired.
   Alternatively supply a local ASCII or binary scalar-vertex PLY.
   For legacy binary COLMAP inputs, use the included bounded stdlib converter:
   python inst/python/habitat_colmap_binary.py /path/to/sparse/0 /path/to/txt
   For newer unsupported camera models, use COLMAP's model_converter to export TXT:
   colmap model_converter --input_path /path/to/sparse/0 --output_path /path/to/txt --output_type TXT
3. Use aqt_habitat_read_colmap() and aqt_habitat_read_ply() with the same
   frame identifier only when they genuinely share the reconstruction frame.
   The source scale is arbitrary by default. PLY loads XYZ centres only.
4. Survey at least seven distinct corresponding landmarks; use at least
   four noncoplanar fit landmarks and three disjoint holdouts. Prespecify
   tolerances in the physical target units, then fit aqt_habitat_register().
   Retain original data and check holdout residuals, not just fit error.
5. Apply aqt_habitat_transform_scene() after passing the holdout thresholds.
   Use actual 3D metric tracks in the same frame and units. Do not equate
   scene point distance to distance from a mesh surface.
6. Use aqt_habitat_proximity() with explicit threshold and maximum gap.
   The result contains one row per supplied track observation plus per-scope
   sample fractions and time support. Gaussian or sparse point proxies
   require explicit allow_proxy=TRUE. No continuous dwell is inferred.
   For large scenes, engine="kd_tree" uses optional RANN exact search (eps=0);
   the default bounded brute search remains the numerical reference.
7. Export an offline point preview with aqt_habitat_view_html().
   For a real externally rendered PNG corresponding to an undistorted
   PINHOLE/SIMPLE_PINHOLE image, use aqt_habitat_project_tracks() and
   aqt_habitat_overlay_svg(). Image-time and occlusion are not established.

## Reproducible known-truth demonstration

After installing this development branch:

    python scripts/habitat_oracle.py prepare habitat-evidence
    python inst/python/habitat_colmap_binary.py habitat-evidence/binary_fixture habitat-evidence/converted
    Rscript inst/examples/habitat_demo.R habitat-evidence
    python scripts/habitat_oracle.py verify habitat-evidence

The independent Python oracle creates ASCII and mixed-type little-/big-endian
PLY inputs, checks a known proper similarity, nearest-point distances,
missingness and time support, perspective projection, HTML path segmentation,
SVG point location and SHA-256 provenance. The PNG is a synthetic flat image.
No real reconstruction or animal data are represented by these fixtures.

## Scope and next empirical gates

M11 metadata/archive interoperability, M12 COLMAP text adapter, M13 PLY XYZ
adapter, M14 similarity registration, M15 sampled-point metrics and M16
geometric preview/external-render overlay are implemented. They are bounded
engineering modules; full native Gaussian rasterization, out-of-core large
scene nearest-neighbour indexing, automatic dynamic fish mesh tracking (M17),
multi-scene GPU training, depth-based occlusion and independent underwater
physical metrology (M18) are not established. The registration holdout
gate is implemented, but caller-supplied reference truth is not independently
verified by software. Full empirical M18 requires independently surveyed
physical targets and repeat captures in the deployment optical medium.

Do not infer biological identity, continuous habitat contact, causal effects
or welfare from point-cloud proximity, image overlays or synthetic tests.


## Local field-data entry point

A noninteractive runner is installed with the package under
examples/habitat_field_workflow.R. It accepts a JSON configuration and a
new output directory. It does not execute external code or modify input files.

    Rscript inst/examples/habitat_field_workflow.R config.json NEW_OUTPUT_DIRECTORY

The configuration requires scene_ply, landmarks_csv, tracks_csv,
source_frame, metric_frame, metric_units (m or cm), representation,
reference_basis (explicit description of the source of the reference),
max_holdout_rmse, max_holdout_error, proximity_threshold, max_gap_s,
allow_proxy, and engine (brute or kd_tree). Relative input paths resolve
against the configuration directory. The CSV landmark schema is:

    landmark_id,role,source_x,source_y,source_z,target_x,target_y,target_z

Use distinct training and holdout landmarks. The tracks CSV follows the
canonical aqt_tracks schema and must already contain metric XYZ positions.
Optional colmap_directory and image_id enable camera projection; optional
render_png, render_time_s, render_tolerance_s and render_session_id enable
a PNG overlay. Caller declarations must be true; the runner cannot verify
that two independent reconstructions share a physical coordinate frame.

Outputs are registration residuals, row-level proximity, scoped summaries,
an offline point viewer, optional projection/overlay, and a JSON manifest
with source/output SHA-256, registration thresholds, reference basis and
explicit unverified physical/biological claims. Failed holdout gates
publish no result directory. Existing output directories are never
overwritten. The cross-platform synthetic integration exercise is
scripts/habitat_field_oracle.py; it verifies known-answer output and rejects
a deliberately corrupted holdout. It does not substitute for field evidence.


## Extended development: Gaussian previews, body keypoints and physical gate

The native CPU reference renderer reads conventional Gaussian PLY parameters
and renders anisotropic projected ellipses with DC colour or optional real
spherical harmonics through degree three and signed DoG. The independent
full-image Python oracle uses Legendre recursion and projected principal axes.
The reference renderer is bounded and not full OceanXL CUDA parity.

The dynamic anatomical-keypoint module reconstructs externally reviewed paired
fish landmarks across declared frames, retains failures due to missingness,
time skew or weak geometry, and computes only explicitly defined skeleton
edge lengths. No segmentation, automatic landmark detection or biological
identity is inferred. A separate NumPy pinhole visual hull accepts reviewed
synchronized silhouette masks and exports a bounded voxel mesh per frame.

Use the existing target-trial benchmark and new aqt_habitat_physical_gate()
to prespecify per-trial RMSE, maximum target error, validity fraction, tank
and trial support. An externally verified survey and held-out physical
captures are mandatory for empirical validation. A synthetic pass does not
satisfy this condition.

The real OceanXL archive CI audit is a distinct workflow that downloads the
two public archives, checks their published MD5 values, hashes actual
source models and tests native import of one COLMAP model per scene. It
uploads aggregate evidence only; it does not redistribute images or models.
It does not train OceanXL or independently validate physical geometry.

See HABITAT_CPU_GAUSSIANS.md and HABITAT_CPU_VISUAL_HULL.md. The optional
geometry-only COLMAP conversion retains original hashes and counts while
omitting bulky correspondence arrays from derivative text files. Independent
CPU scaling experiments report exact proximity parity, timings, voxel hull
runtime and synthetic sphere overlap, not physical fish accuracy.
