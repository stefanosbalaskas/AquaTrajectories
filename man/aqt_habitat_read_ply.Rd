\name{aqt_habitat_read_ply}
\alias{aqt_habitat_read_ply}
\title{Import PLY vertex centres}
\usage{
aqt_habitat_read_ply(path, frame_id, units = "arbitrary",
  representation = "unclassified", max_vertices = 2000000L,
  max_bytes = 512 * 1024^2)
}
\arguments{
\item{path}{Local ASCII, little-endian or big-endian scalar-vertex PLY file.}
\item{frame_id}{Identifier of the reconstruction coordinate frame.}
\item{units}{arbitrary, m or cm.}
\item{representation}{Caller-declared point representation; standard Gaussian schemas are recognized.}
\item{max_vertices}{Maximum vertex count.}
\item{max_bytes}{Maximum source-file bytes.}
}
\value{
An aqt_habitat_scene with finite XYZ centres and file SHA-256, vertex count and property names.
}
\description{
Reads the first vertex element in bounded chunks. Non-XYZ attributes and any mesh faces are not used; Gaussian parameters are not rendered or transformed. Rejects Gaussian centres declared as sampled surfaces.
}
