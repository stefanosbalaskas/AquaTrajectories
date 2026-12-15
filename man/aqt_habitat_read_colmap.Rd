\name{aqt_habitat_read_colmap}
\alias{aqt_habitat_read_colmap}
\title{Import a COLMAP text reconstruction}
\usage{
aqt_habitat_read_colmap(directory, frame_id,
  max_points = 2000000L, max_bytes = 512 * 1024^2)
}
\arguments{
\item{directory}{Directory with cameras.txt, images.txt and points3D.txt; convert binary models using COLMAP first.}
\item{frame_id}{Identifier of the reconstruction coordinate frame.}
\item{max_points}{Maximum number of sparse XYZ points.}
\item{max_bytes}{Maximum size in bytes per input text file.}
}
\value{
An aqt_habitat_colmap list of cameras, image poses, sparse point data, a scene and source SHA-256 values.
}
\description{
Reads world-to-camera Hamilton quaternions and translations; camera centre is minus the transpose of the rotation multiplied by translation. The reconstruction has arbitrary scale. No lens or refractive correction is inferred.
}
