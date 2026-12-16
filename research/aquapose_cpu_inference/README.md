# Actual CPU detector execution

This is a fixed 12-frame standalone inference experiment (three cameras,
four frame indices each) using the published AquaPose OBB detector and original
video pixels. It is not the full AquaPose processing pipeline or an estimate
of accuracy. Record decoded pixel hashes, detection counts, confidence and
execution time. The 640-pixel model input is an explicit standalone inference
setting; there is no pre-downscaling of the original decoded video arrays.
Do not infer physical positions or compare raw counts to 3D fish counts.

Source: Lancaster (2026), AquaPose YH Tutorial Dataset,
https://doi.org/10.5281/zenodo.22264079. The videos/calibration and AGPL-derived
weights have different licensing terms. The external model is executed in a
disposable runner with no private data and read-only repository permission.
No model weights, raw videos, or rendered frames are distributed. Dependencies
and archive/member hashes are recorded. No production package changes.
