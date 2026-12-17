# Reconstruct paired anatomical keypoints

Triangulates already matched undistorted keypoints. Missing,
asynchronous, geometrically weak or rejected observations remain
explicit. Does not detect fish, associate identities, recover a body
surface or verify clocks.

## Usage

``` r
aqt_habitat_body_reconstruct(pairs, camera_a, camera_b, frame_id,
  max_skew_s, max_ray_separation, min_ray_angle_deg)
```

## Arguments

- pairs:

  Nonempty reviewed table with session_id, fish_id, frame_id,
  keypoint_id, source_id_a, source_id_b, time_a_s, time_b_s, a_u_px,
  a_v_px, b_u_px, b_v_px, observed_a, observed_b. Source IDs identify
  individual anatomical observations.

- camera_a,camera_b:

  Distinct explicitly parameterized refractive cameras in common
  physical units.

- frame_id:

  Declared world coordinate frame, distinct from the temporal frame_id
  column.

- max_skew_s:

  Maximum aligned source-clock discrepancy in seconds.

- max_ray_separation:

  Maximum closest-ray distance in physical units.

- min_ray_angle_deg:

  Minimum acute inter-ray angle in degrees, above zero and at most 90.

## Value

An aqt_habitat_body object with one row per supplied anatomical
observation, XYZ, validity, rejection reason, source provenance,
thresholds and units.
