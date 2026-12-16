# Reproducible bounded timings, not cross-machine performance guarantees.
suppressPackageStartupMessages(library(aquaTrajectories))
stopifnot(requireNamespace("RANN",quietly=TRUE))
a<-commandArgs(trailingOnly=TRUE);stopifnot(length(a)==1L)
set.seed(1409)
rows<-list()
for(n in c(1000L,10000L,100000L)) {
  p<-matrix(runif(n*3),n,3L)
  scene<-aqt_habitat_scene(p,"metric","m","surface_sample")
  q<-matrix(runif(300L),100L,3L)
  tracks<-aqt_tracks(data.frame(session_id="s",camera_id="c",track_id="001",
    time_s=seq_len(nrow(q)),x=q[,1L],y=q[,2L],z=q[,3L],observed=TRUE),
    units="m",coordinate_system="tank")
  run<-function(engine)aqt_habitat_proximity(tracks,scene,"metric",.05,1.1,engine=engine)
  t1<-system.time(b<-run("brute"))[["elapsed"]]
  t2<-system.time(k<-run("kd_tree"))[["elapsed"]]
  err<-max(abs(b$positions$distance_to_sampled_point-k$positions$distance_to_sampled_point))
  stopifnot(err<1e-10,identical(b$positions$within_threshold,k$positions$within_threshold))
  rows[[length(rows)+1L]]<-data.frame(scene_points=n,queries=nrow(q),brute_pairs=n*nrow(q),
    brute_seconds=t1,kd_tree_seconds=t2,max_abs_distance_error=err)
}
utils::write.csv(do.call(rbind,rows),a[1L],row.names=FALSE)
cat("AQT_PROXIMITY_SCALABILITY_PARITY_PASS\n")
