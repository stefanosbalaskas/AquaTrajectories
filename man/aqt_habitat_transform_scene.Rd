\name{aqt_habitat_transform_scene}
\alias{aqt_habitat_transform_scene}
\title{Register a habitat scene}
\usage{
aqt_habitat_transform_scene(scene, registration)
}
\arguments{
\item{scene}{An aqt_habitat_scene in the registration source frame.}
\item{registration}{Passing aqt_habitat_registration.}
}
\value{
An aqt_habitat_scene of transformed XYZ points with metric frame, units and registration provenance.
}
\description{
Only coordinates are transformed, not full Gaussian splats. The original source is not modified.
}
