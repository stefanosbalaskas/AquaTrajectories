\name{aqt_habitat_register}
\alias{aqt_habitat_register}
\title{Fit and hold out a proper 3D similarity transform}
\usage{
aqt_habitat_register(source, target, training, holdout,
  source_frame, target_frame, target_units,
  max_holdout_rmse, max_holdout_error)
}
\arguments{
\item{source,target}{Corresponding finite n-by-3 landmark matrices.}
\item{training}{At least four distinct noncoplanar training indices.}
\item{holdout}{At least three disjoint holdout indices.}
\item{source_frame,target_frame}{Distinct reconstruction and metric frame identifiers.}
\item{target_units}{m or cm.}
\item{max_holdout_rmse,max_holdout_error}{Positive prespecified holdout thresholds in target units.}
}
\value{
An aqt_habitat_registration list with positive scale, proper rotation, translation, per-landmark residuals, thresholds and pass flag.
}
\description{
Fits a least-squares similarity with a proper rotation on training rows only. Holdout errors assess agreement with supplied references, not verified independent physical truth.
}
