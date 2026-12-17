# Import PLY vertex centres

Reads the first vertex element in bounded chunks. Non-XYZ attributes and
any mesh faces are not used; Gaussian parameters are not rendered or
transformed. Rejects Gaussian centres declared as sampled surfaces.

## Usage

``` r
aqt_habitat_read_ply(path, frame_id, units = "arbitrary",
  representation = "unclassified", max_vertices = 2000000L,
  max_bytes = 512 * 1024^2)
```

## Arguments

- path:

  Local ASCII, little-endian or big-endian scalar-vertex PLY file.

- frame_id:

  Identifier of the reconstruction coordinate frame.

- units:

  arbitrary, m or cm.

- representation:

  Caller-declared point representation; standard Gaussian schemas are
  recognized.

- max_vertices:

  Maximum vertex count.

- max_bytes:

  Maximum source-file bytes.

## Value

An aqt_habitat_scene with finite XYZ centres and file SHA-256, vertex
count and property names.
