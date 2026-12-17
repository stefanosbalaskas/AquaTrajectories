# Fit and hold out a proper 3D similarity transform

Fits a least-squares similarity with a proper rotation on training rows
only. Holdout errors assess agreement with supplied references, not
verified independent physical truth.

## Usage

``` r
aqt_habitat_register(source, target, training, holdout,
  source_frame, target_frame, target_units,
  max_holdout_rmse, max_holdout_error)
```

## Arguments

- source,target:

  Corresponding finite n-by-3 landmark matrices.

- training:

  At least four distinct noncoplanar training indices.

- holdout:

  At least three disjoint holdout indices.

- source_frame,target_frame:

  Distinct reconstruction and metric frame identifiers.

- target_units:

  m or cm.

- max_holdout_rmse,max_holdout_error:

  Positive prespecified holdout thresholds in target units.

## Value

An aqt_habitat_registration list with positive scale, proper rotation,
translation, per-landmark residuals, thresholds and pass flag.
