# Project registered observations into a COLMAP image

Uses inverse registration and undistorted PINHOLE or SIMPLE_PINHOLE
intrinsics. No occlusion, refraction or image-time synchronization is
inferred.

## Usage

``` r
aqt_habitat_project_tracks(tracks, model, image_id,
  registration, track_frame)
```

## Arguments

- tracks:

  Metric 3D aqt_tracks.

- model:

  An aqt_habitat_colmap model.

- image_id:

  Character image identifier.

- registration:

  Passing reconstruction-to-metric registration.

- track_frame:

  Declared metric coordinate frame.

## Value

An aqt_habitat_projection list with source-row u, v, camera depth and
in-frame flags, and image dimensions.
