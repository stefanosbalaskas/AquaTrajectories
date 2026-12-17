\name{aqt_habitat_proximity}
\alias{aqt_habitat_proximity}
\title{Sampled habitat-point proximity}
\usage{
aqt_habitat_proximity(tracks, scene, track_frame, threshold,
  max_gap_s, allow_proxy = FALSE, max_pairs = 50000000,
  engine = "brute")
}
\arguments{
\item{tracks}{Validated observed 3D tank trajectories in m or cm.}
\item{scene}{Metric point representation in the same frame and units.}
\item{track_frame}{Explicit track frame identifier.}
\item{threshold}{Nonnegative proximity threshold in scene units.}
\item{max_gap_s}{Positive maximum supported adjacent time interval.}
\item{allow_proxy}{Explicitly allow non-surface point representations.}
\item{max_pairs}{Maximum exact pair comparisons for the brute backend.}
\item{engine}{brute for bounded direct search or kd_tree for exact RANN search (eps = 0). Tied nearest-point row indices may differ across engines.}
}
\value{
An aqt_habitat_proximity list with source-row distances, nearest point indices, per-track sample and supported-interval summaries, metadata and limits.
}
\description{
Distances are to discrete supplied points, not reconstructed surfaces. Missing observations remain in the denominator audit. Endpoint agreement is not continuous dwell time.
}
