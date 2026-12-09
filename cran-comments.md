## Resubmission of aquaTrajectories

The original first submission was version 0.1.2 on 16 November 2026.
The present candidate is version 0.2.2, based on the later GitHub
development version 0.2.1. The earlier submission predates the nine
additional evidence-safeguard exports and engineering improvements
documented in NEWS.md.

In response to CRAN feedback received on 9 December 2026:

* Removed the redundant "functions to" wording in DESCRIPTION.
* Added method references in CRAN's DOI/ISBN format.
* Added return-value documentation (class, structure and meaning) to
  aqt_import_csv, aqt_import_idtracker and aqt_import_yolo in both
  roxygen source and generated Rd files.

The initial candidate checks identified an undeclared PNG test dependency,
a non-standard top-level research directory, an overlong Rd usage line,
and missing Pandoc on the runners. The dependency is now declared in
Suggests, research files remain in Git but are excluded from the CRAN
archive, the usage line is wrapped, and CI installs Pandoc.

The correction itself makes no changes to analytical implementations.
No independent biological identity, underwater measurement accuracy,
causal feeding response or welfare validation is claimed.

## Candidate checks

Record actual exact-source R CMD check outcomes and any incoming NOTE
here before submission; do not infer them from earlier releases.
