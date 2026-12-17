\name{aqt_habitat_physical_gate}
\alias{aqt_habitat_physical_gate}
\title{Evaluate prespecified physical target holdout limits}
\usage{
aqt_habitat_physical_gate(benchmark, max_trial_rmse,
  max_target_error, min_valid_fraction, min_tanks, min_trials,
  min_targets_per_trial = 3L)
}
\arguments{
\item{benchmark}{An aqt_target_holdout_audit from aqt_target_holdout_benchmark.}
\item{max_trial_rmse,max_target_error}{Positive prespecified physical error tolerances.}
\item{min_valid_fraction}{Required valid fraction per trial, above zero and at most one.}
\item{min_tanks,min_trials}{Required counts of distinct supplied tanks and trials.}
\item{min_targets_per_trial}{At least three held-out targets per trial.}
}
\value{
An aqt_habitat_physical_gate list with individual trial criteria, support, thresholds, pass flag and explicit unverified external-survey status.
}
\description{
Fails if any trial violates support or accuracy thresholds. Failed reconstructions remain in denominator. External survey independence, calibration, hardware timing and physical accuracy are not certified by software.
}
