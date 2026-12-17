# Evaluate prespecified physical target holdout limits

Fails if any trial violates support or accuracy thresholds. Failed
reconstructions remain in denominator. External survey independence,
calibration, hardware timing and physical accuracy are not certified by
software.

## Usage

``` r
aqt_habitat_physical_gate(benchmark, max_trial_rmse,
  max_target_error, min_valid_fraction, min_tanks, min_trials,
  min_targets_per_trial = 3L)
```

## Arguments

- benchmark:

  An aqt_target_holdout_audit from aqt_target_holdout_benchmark.

- max_trial_rmse,max_target_error:

  Positive prespecified physical error tolerances.

- min_valid_fraction:

  Required valid fraction per trial, above zero and at most one.

- min_tanks,min_trials:

  Required counts of distinct supplied tanks and trials.

- min_targets_per_trial:

  At least three held-out targets per trial.

## Value

An aqt_habitat_physical_gate list with individual trial criteria,
support, thresholds, pass flag and explicit unverified external-survey
status.
