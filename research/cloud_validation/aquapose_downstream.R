# Real upstream reconstruction -> canonical native R movement analysis.
# Coordinates follow AquaPose's documented world metres, nominal 30 fps.
# Arithmetic mean of the six sampled midline points is a positional proxy,
# not a measured centre of mass. No independent clock or identity is inferred.
suppressPackageStartupMessages(library(aquaTrajectories))
a<-commandArgs(trailingOnly=TRUE);stopifnot(length(a)==2L)
d<-utils::read.csv(file.path(a[1L],"tracks.csv"),stringsAsFactors=FALSE,
  colClasses=c(track_id="character",session_id="character",camera_id="character"))
stopifnot(nrow(d)>0,all(!duplicated(d[,c("session_id","camera_id","track_id","frame_index")])),
  all(d$quality_observed<=d$observed))
for(mode in c("all","quality")) {
  x<-d
  if(mode=="quality") x$observed<-x$quality_observed
  tr<-aqt_tracks(x,units="m",coordinate_system="tank")
  gap<-1.01/30
  k<-aqt_kinematics(tr,gap);p<-aqt_path_summary(tr,gap);g<-aqt_group_metrics(tr,gap)
  # Row-level data are temporary, never part of the CI artifact.
  utils::write.csv(k[,c("track_id","frame_index","step_distance","speed")],
    file.path(a[1L],paste0(mode,"-steps.csv")),row.names=FALSE,na="")
  utils::write.csv(p,file.path(a[2L],paste0(mode,"-paths.csv")),row.names=FALSE,na="")
  utils::write.csv(g[,c("time_s","n_visible","mean_nearest_neighbor","polarization")],
    file.path(a[1L],paste0(mode,"-groups.csv")),row.names=FALSE,na="")
  report<-list(source_units="m (upstream calibration convention; not independently surveyed)",
    time_basis="nominal 30 fps; not independently verified timestamps",
    position_proxy="mean of six reconstructed midline samples",
    mode=mode,quality_filter="at least 3 contributing cameras, mean residual <= 5 px, not low-confidence",
    source_observed_rows=sum(tr$observed),valid_steps=sum(p$valid_steps),
    total_supported_path_m=sum(p$path_length),total_supported_duration_s=sum(p$valid_duration_s),
    median_visible=stats::median(g$n_visible),median_group_nearest_neighbor_m=stats::median(g$mean_nearest_neighbor,na.rm=TRUE),
    median_polarization=stats::median(g$polarization,na.rm=TRUE),
    physical_accuracy_verified=FALSE,identity_verified=FALSE,clock_verified=FALSE)
  jsonlite::write_json(report,file.path(a[2L],paste0(mode,"-summary.json")),auto_unbox=TRUE,pretty=TRUE)
}
cat("AQT_AQUAPOSE_NATIVE_R_DOWNSTREAM_PASS\n")
