# Import a canonical long-format CSV

Import a canonical long-format CSV

## Usage

``` r
aqt_import_csv(path, units = "px", coordinate_system = "image")
```

## Arguments

- path:

  CSV file path.

- units:

  Coordinate units.

- coordinate_system:

  image or tank.

## Value

An object of class aqt_tracks, a data frame of time-stamped positions
sorted by session, camera, track and time. It contains character
identifiers, numeric time_s, x, y and z columns, an observed flag, and
attributes recording coordinate units, coordinate system and
dimensionality. Track identifiers are local to each session and camera.
