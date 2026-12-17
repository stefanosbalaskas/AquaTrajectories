# Bounded remote ZIP inventory

Use HTTP byte ranges and the ZIP/ZIP64 central directory to identify recordings
without downloading whole public volumes. Each archive is capped at 32 MiB of
range transfer and 4096 requests. Require 206, exact Content-Range, constant
length and stable ETag/Last-Modified. Record file sizes and member CRCs without
claiming a verified archive checksum or read member contents. A server that
does not support reliable range requests fails closed; no full-download
fallback exists. The five initially identified version records are not a claim
of a complete dataset inventory. Select future recording members using the
independently verified FishSizing metadata and calibration, and verify extracted
member CRC and SHA-256 before any analysis. The initial workflow only lists
members and never extracts video bytes. Test fixtures use a genuine ZIP served
by a local HTTP server, including rejected range, version change and budget.

Zenodo versioned files may omit HTTP validators. For inventory only, the
reader can perform two independent directory reads under a combined 32 MiB
cap, require identical directory fingerprints and unchanged published file
metadata before/after, and mark the HTTP validator absent. This is weaker
than authenticated complete-file verification; it authorizes no extraction
or empirical result. The strict remote reader default still rejects missing
validators.
