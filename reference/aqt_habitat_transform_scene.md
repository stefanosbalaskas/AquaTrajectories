# Register a habitat scene

Only coordinates are transformed, not full Gaussian splats. The original
source is not modified.

## Usage

``` r
aqt_habitat_transform_scene(scene, registration)
```

## Arguments

- scene:

  An aqt_habitat_scene in the registration source frame.

- registration:

  Passing aqt_habitat_registration.

## Value

An aqt_habitat_scene of transformed XYZ points with metric frame, units
and registration provenance.
