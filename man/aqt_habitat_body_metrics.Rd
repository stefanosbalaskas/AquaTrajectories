\name{aqt_habitat_body_metrics}
\alias{aqt_habitat_body_metrics}
\title{Measure declared anatomical skeleton edges}
\usage{
aqt_habitat_body_metrics(body, edges, max_frame_span_s)
}
\arguments{
\item{body}{An aqt_habitat_body object.}
\item{edges}{Data frame with unique edge_id and from/to keypoint identifiers.}
\item{max_frame_span_s}{Maximum span of all source times in each declared fish frame.}
}
\value{
An aqt_habitat_body_metrics list with per-frame edge lengths, validity and complete-edge sums in physical units.
}
\description{
Lengths are Euclidean distances between reconstructed landmarks. Whole-skeleton edge sums require every edge and acceptable time support; they are not curved fish length, mesh area or body volume.
}
