\name{aqt_habitat_project_tracks}
\alias{aqt_habitat_project_tracks}
\title{Project registered observations into a COLMAP image}
\usage{
aqt_habitat_project_tracks(tracks, model, image_id,
  registration, track_frame)
}
\arguments{
\item{tracks}{Metric 3D aqt_tracks.}
\item{model}{An aqt_habitat_colmap model.}
\item{image_id}{Character image identifier.}
\item{registration}{Passing reconstruction-to-metric registration.}
\item{track_frame}{Declared metric coordinate frame.}
}
\value{
An aqt_habitat_projection list with source-row u, v, camera depth and in-frame flags, and image dimensions.
}
\description{
Uses inverse registration and undistorted PINHOLE or SIMPLE_PINHOLE intrinsics. No occlusion, refraction or image-time synchronization is inferred.
}
