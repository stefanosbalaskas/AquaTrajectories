\name{aqt_habitat_body_reconstruct}
\alias{aqt_habitat_body_reconstruct}
\title{Reconstruct paired anatomical keypoints}
\usage{
aqt_habitat_body_reconstruct(pairs, camera_a, camera_b, frame_id,
  max_skew_s, max_ray_separation, min_ray_angle_deg)
}
\arguments{
\item{pairs}{Nonempty reviewed table with session_id, fish_id, frame_id, keypoint_id, source_id_a, source_id_b, time_a_s, time_b_s, a_u_px, a_v_px, b_u_px, b_v_px, observed_a, observed_b. Source IDs identify individual anatomical observations.}
\item{camera_a,camera_b}{Distinct explicitly parameterized refractive cameras in common physical units.}
\item{frame_id}{Declared world coordinate frame, distinct from the temporal frame_id column.}
\item{max_skew_s}{Maximum aligned source-clock discrepancy in seconds.}
\item{max_ray_separation}{Maximum closest-ray distance in physical units.}
\item{min_ray_angle_deg}{Minimum acute inter-ray angle in degrees, above zero and at most 90.}
}
\value{
An aqt_habitat_body object with one row per supplied anatomical observation, XYZ, validity, rejection reason, source provenance, thresholds and units.
}
\description{
Triangulates already matched undistorted keypoints. Missing, asynchronous, geometrically weak or rejected observations remain explicit. Does not detect fish, associate identities, recover a body surface or verify clocks.
}
