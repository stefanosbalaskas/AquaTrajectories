# Bounded silhouette-based fish visual hull

The optional NumPy CPU runner under inst/python/habitat_visual_hull.py
intersects reviewed silhouettes in a common declared metric coordinate
frame, samples a bounded voxel grid and exports an outward-oriented
triangulated voxel boundary as OBJ plus occupancy.npy and a source-hashed
manifest. It processes one declared fish/frame per invocation.

The config requires units (m/cm), coordinate_frame, fish_id, frame_id,
projection_model="undistorted_pinhole", max_skew_s, lower and upper XYZ
bounds, voxel side length, and at least two views. Each view specifies
camera_id, K, R_w2c, t_w2c, mask_npy (2D NumPy boolean mask) and
aligned_time_s. Relative mask paths resolve from config.json.

    python inst/python/habitat_visual_hull.py config.json new_output

All views must support a voxel centre. Behind-camera and out-of-frame
voxels are rejected. Domain-boundary contact is reported. Volume is a
voxel approximation and may overestimate a concave body or underestimate
a body with inaccurate masks. The mesh contains no inferred anatomical
details or texture. It is not a full dynamic mesh tracker, automatic
segmentation or a refractive-camera visual hull. Real underwater views
must have a verified applicable projection model; an undistorted pinhole
model alone does not establish that refraction has been corrected.

Run scripts/test_habitat_visual_hull.py for independent scalar projection,
chunking parity, exact voxel mesh area/volume/winding, invalid input and
source/output hash tests. No real fish surface accuracy is claimed.
