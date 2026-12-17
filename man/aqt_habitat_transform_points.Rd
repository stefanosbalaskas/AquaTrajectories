\name{aqt_habitat_transform_points}
\alias{aqt_habitat_transform_points}
\title{Transform framed XYZ points}
\usage{
aqt_habitat_transform_points(points, registration, frame_id,
  inverse = FALSE)
}
\arguments{
\item{points}{Finite n-by-3 XYZ coordinates.}
\item{registration}{Passing aqt_habitat_registration.}
\item{frame_id}{Input coordinate frame identifier.}
\item{inverse}{Use the inverse transform if TRUE.}
}
\value{
A numeric n-by-3 matrix in the destination frame.
}
\description{
Checks declared input frame and applies the forward or inverse similarity.
}
