\name{aqt_habitat_render_gaussians}
\alias{aqt_habitat_render_gaussians}
\title{Render a bounded CPU conventional Gaussian preview}
\usage{
aqt_habitat_render_gaussians(gaussians, model, image_id,
  output_path, background = c(0, 0, 0), max_pixels = 1000000L,
  max_work = 50000000, sigma_cutoff = 3, near = 1e-6)
}
\arguments{
\item{gaussians}{Conventional Gaussian parameter object.}
\item{model}{COLMAP model in the same declared frame.}
\item{image_id}{Selected undistorted pinhole image ID.}
\item{output_path}{New PNG path.}
\item{background}{RGB values in zero to one.}
\item{max_pixels}{Maximum image pixels.}
\item{max_work}{Maximum cumulative bounding-box pixel evaluations.}
\item{sigma_cutoff}{Positive Gaussian cutoff in standard deviations, at most eight.}
\item{near}{Positive camera-depth cutoff in scene units.}
}
\value{
Invisibly a list with PNG path and hash, dimensions, rendered and rejected counts, workload and approximation metadata.
}
\description{
Projects anisotropic covariance with the pinhole Jacobian, adds a 0.3 pixel squared covariance floor, uses DC or optional degree-one to degree-three view-dependent colour and front-to-back centre-depth compositing. Optional signed DoG subtracts two independently truncated projected kernels; final RGB is clipped for PNG. This is a bounded CPU reference preview, not full OceanXL training, rasterizer parity, underwater appearance or occlusion truth.
}
