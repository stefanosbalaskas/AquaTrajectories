# Audit a locally downloaded OceanXL archive

Checks the published archive MD5 and lists members without extracting
them. Does not verify per-scene content or biological accuracy.

## Usage

``` r
aqt_habitat_archive_audit(path, dataset)
```

## Arguments

- path:

  Path to the complete local ZIP archive.

- dataset:

  Abyssal or OceanXplore.

## Value

A list of dataset, MD5, SHA-256, ZIP member inventory, extraction status
and physical-validation flag.
