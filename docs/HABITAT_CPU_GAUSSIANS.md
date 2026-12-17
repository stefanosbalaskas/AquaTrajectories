# CPU Gaussian reference appearance

The existing aqt_habitat_read_gaussians() API now accepts sh_degree=0..3
and dog=TRUE. Defaults retain the conventional DC-only renderer.
Higher harmonics use conventional real orthonormal 3DGS ordering and
channel-major f_rest fields. DoG opacity is the base opacity multiplied
by the sigmoid of dog_opacity; scales are base scales multiplied by
exp(dog_scale). The renderer projects both covariances, truncates each
kernel at the declared cutoff, subtracts signed opacity, composites by
centre depth and clips final RGB to PNG range.

This reference follows the mathematical parameterization, not the CUDA
rasterization implementation. Tile selection, cutoffs, early termination,
float precision, frustum conventions and learned underwater appearance
can differ. Do not claim upstream numerical parity or a trained OceanXL
render. The signed difference may yield negative contributions and
transmittance above one; it is not a physical light-transport model.

Analytical tests cover degree-one through degree-three zonal terms and
the centre-pixel difference of activated opacities. GPU comparison remains
an independent requirement.
