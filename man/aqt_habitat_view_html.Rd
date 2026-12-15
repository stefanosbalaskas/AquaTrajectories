\name{aqt_habitat_view_html}
\alias{aqt_habitat_view_html}
\title{Offline interactive habitat point preview}
\usage{
aqt_habitat_view_html(scene, tracks, track_frame, output_path,
  max_gap_s, max_scene_points = 20000L, max_track_points = 50000L)
}
\arguments{
\item{scene}{Metric habitat point representation.}
\item{tracks}{Validated metric XYZ trajectories.}
\item{track_frame}{Explicit common frame.}
\item{output_path}{New HTML file path.}
\item{max_gap_s}{Positive maximum time gap between connected observations.}
\item{max_scene_points}{Maximum displayed scene points, deterministically thinned.}
\item{max_track_points}{Maximum input trajectory rows.}
}
\value{
Invisibly a list with path, SHA-256, point counts and path-run count.
}
\description{
Exports self-contained browser canvas with drag rotation and zoom, without network dependencies. Missing observations and gaps split paths. Not a photorealistic Gaussian renderer.
}
