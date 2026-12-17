\name{aqt_habitat_scene}
\alias{aqt_habitat_scene}
\title{Construct a framed habitat point representation}
\usage{
aqt_habitat_scene(points, frame_id, units = "arbitrary",
  representation = "unclassified")
}
\arguments{
\item{points}{Finite numeric n-by-3 XYZ matrix or data frame with x, y and z.}
\item{frame_id}{Explicit nonempty coordinate frame identifier.}
\item{units}{arbitrary, m or cm; physical units are caller-declared.}
\item{representation}{unclassified, surface_sample, sparse_landmark or gaussian_center.}
}
\value{
An aqt_habitat_scene list with XYZ points, frame, units, representation and provenance.
}
\description{
A collection of points is not a continuous surface. Caller declarations do not establish physical calibration.
}
