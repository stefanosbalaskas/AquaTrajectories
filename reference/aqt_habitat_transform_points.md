# Transform framed XYZ points

Checks declared input frame and applies the forward or inverse
similarity.

## Usage

``` r
aqt_habitat_transform_points(points, registration, frame_id,
  inverse = FALSE)
```

## Arguments

- points:

  Finite n-by-3 XYZ coordinates.

- registration:

  Passing aqt_habitat_registration.

- frame_id:

  Input coordinate frame identifier.

- inverse:

  Use the inverse transform if TRUE.

## Value

A numeric n-by-3 matrix in the destination frame.
