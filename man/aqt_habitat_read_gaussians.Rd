\name{aqt_habitat_read_gaussians}
\alias{aqt_habitat_read_gaussians}
\title{Import conventional Gaussian parameters from PLY}
\usage{
aqt_habitat_read_gaussians(path, frame_id, max_vertices = 100000L,
  max_bytes = 512 * 1024^2)
}
\arguments{
\item{path}{ASCII or scalar-vertex binary PLY containing conventional 3DGS fields.}
\item{frame_id}{Reconstruction frame identifier.}
\item{max_vertices}{Maximum vertex count.}
\item{max_bytes}{Maximum file bytes.}
}
\value{
An aqt_habitat_gaussians list with centres, activated scales, normalized rotations, opacities, DC colours, source hash and ignored properties.
}
\description{
Reads standard log scales and opacity logits, normalizes w,x,y,z quaternions and uses spherical-harmonic DC colour. Higher-order harmonics and any OceanXL-specific properties are ignored. No physical scale or OceanXL renderer parity is established.
}
