# Import long-form idtracker.ai tracks after explicit reshaping

Import long-form idtracker.ai tracks after explicit reshaping

## Usage

``` r
aqt_import_idtracker(path, session_id, camera_id)
```

## Arguments

- path:

  CSV path containing track_id, time_s, x, y.

- session_id:

  Session identifier.

- camera_id:

  Camera identifier.

## Value

An object of class aqt_tracks, a data frame of image-plane positions in
pixels sorted by session, camera, track and time, with character
identifiers and observation and coordinate metadata. It represents the
supplied long-format tracker output; it does not independently verify
the biological identities of the animals.
