# Overlay projected observations on an external render

Embeds a supplied rendered PNG and projects in-frame observed points.
The caller must establish that render and camera match; image timing and
occlusion are not verified.

## Usage

``` r
aqt_habitat_overlay_svg(image_path, projection, output_path,
  time_s, tolerance_s = 0, session_id = NULL)
```

## Arguments

- image_path:

  Local rendered PNG matching the selected camera dimensions and view.

- projection:

  An aqt_habitat_projection.

- output_path:

  New SVG file path.

- time_s:

  Selected trajectory time in seconds.

- tolerance_s:

  Nonnegative time tolerance.

- session_id:

  Explicit session when multiple sessions occur.

## Value

Invisibly a list with SVG path, projected point count and input/output
SHA-256 values.
