# Construct a framed habitat point representation

A collection of points is not a continuous surface. Caller declarations
do not establish physical calibration.

## Usage

``` r
aqt_habitat_scene(points, frame_id, units = "arbitrary",
  representation = "unclassified")
```

## Arguments

- points:

  Finite numeric n-by-3 XYZ matrix or data frame with x, y and z.

- frame_id:

  Explicit nonempty coordinate frame identifier.

- units:

  arbitrary, m or cm; physical units are caller-declared.

- representation:

  unclassified, surface_sample, sparse_landmark or gaussian_center.

## Value

An aqt_habitat_scene list with XYZ points, frame, units, representation
and provenance.
