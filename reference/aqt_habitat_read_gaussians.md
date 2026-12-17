# Import conventional Gaussian parameters from PLY

Reads standard log scales and opacity logits, normalizes w,x,y,z
quaternions and uses spherical-harmonic DC colour. Optional
channel-major higher-order harmonics and DoG fields can be read
explicitly. Other properties are ignored. No physical scale or OceanXL
renderer parity is established.

## Usage

``` r
aqt_habitat_read_gaussians(path, frame_id, max_vertices = 100000L,
  max_bytes = 512 * 1024^2, sh_degree = 0L, dog = FALSE)
```

## Arguments

- path:

  ASCII or scalar-vertex binary PLY containing conventional 3DGS fields.

- frame_id:

  Reconstruction frame identifier.

- max_vertices:

  Maximum vertex count.

- max_bytes:

  Maximum file bytes.

- sh_degree:

  Requested real spherical harmonic degree zero through three.

- dog:

  Read conventional OceanXL-style DoG log-scale and opacity-logit fields
  if TRUE.

## Value

An aqt_habitat_gaussians list with centres, activated scales, normalized
rotations, opacities, DC colours, source hash and ignored properties.
