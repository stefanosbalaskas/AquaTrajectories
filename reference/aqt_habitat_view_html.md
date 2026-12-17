# Offline interactive habitat point preview

Exports self-contained browser canvas with drag rotation and zoom,
without network dependencies. Missing observations and gaps split paths.
Not a photorealistic Gaussian renderer.

## Usage

``` r
aqt_habitat_view_html(scene, tracks, track_frame, output_path,
  max_gap_s, max_scene_points = 20000L, max_track_points = 50000L)
```

## Arguments

- scene:

  Metric habitat point representation.

- tracks:

  Validated metric XYZ trajectories.

- track_frame:

  Explicit common frame.

- output_path:

  New HTML file path.

- max_gap_s:

  Positive maximum time gap between connected observations.

- max_scene_points:

  Maximum displayed scene points, deterministically thinned.

- max_track_points:

  Maximum input trajectory rows.

## Value

Invisibly a list with path, SHA-256, point counts and path-run count.
