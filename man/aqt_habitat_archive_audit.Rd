\name{aqt_habitat_archive_audit}
\alias{aqt_habitat_archive_audit}
\title{Audit a locally downloaded OceanXL archive}
\usage{
aqt_habitat_archive_audit(path, dataset)
}
\arguments{
\item{path}{Path to the complete local ZIP archive.}
\item{dataset}{Abyssal or OceanXplore.}
}
\value{
A list of dataset, MD5, SHA-256, ZIP member inventory, extraction status and physical-validation flag.
}
\description{
Checks the published archive MD5 and lists members without extracting them. Does not verify per-scene content or biological accuracy.
}
