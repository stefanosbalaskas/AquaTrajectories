# Sampled habitat-point proximity

Distances are to discrete supplied points, not reconstructed surfaces.
Missing observations remain in the denominator audit. Endpoint agreement
is not continuous dwell time.

## Usage

``` r
aqt_habitat_proximity(tracks, scene, track_frame, threshold,
  max_gap_s, allow_proxy = FALSE, max_pairs = 50000000,
  engine = "brute")
```

## Arguments

- tracks:

  Validated observed 3D tank trajectories in m or cm.

- scene:

  Metric point representation in the same frame and units.

- track_frame:

  Explicit track frame identifier.

- threshold:

  Nonnegative proximity threshold in scene units.

- max_gap_s:

  Positive maximum supported adjacent time interval.

- allow_proxy:

  Explicitly allow non-surface point representations.

- max_pairs:

  Maximum exact pair comparisons for the brute backend.

- engine:

  brute for bounded direct search or kd_tree for exact RANN search (eps
  = 0). Tied nearest-point row indices may differ across engines.

## Value

An aqt_habitat_proximity list with source-row distances, nearest point
indices, per-track sample and supported-interval summaries, metadata and
limits.
