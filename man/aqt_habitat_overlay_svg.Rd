\name{aqt_habitat_overlay_svg}
\alias{aqt_habitat_overlay_svg}
\title{Overlay projected observations on an external render}
\usage{
aqt_habitat_overlay_svg(image_path, projection, output_path,
  time_s, tolerance_s = 0, session_id = NULL)
}
\arguments{
\item{image_path}{Local rendered PNG matching the selected camera dimensions and view.}
\item{projection}{An aqt_habitat_projection.}
\item{output_path}{New SVG file path.}
\item{time_s}{Selected trajectory time in seconds.}
\item{tolerance_s}{Nonnegative time tolerance.}
\item{session_id}{Explicit session when multiple sessions occur.}
}
\value{
Invisibly a list with SVG path, projected point count and input/output SHA-256 values.
}
\description{
Embeds a supplied rendered PNG and projects in-frame observed points. The caller must establish that render and camera match; image timing and occlusion are not verified.
}
