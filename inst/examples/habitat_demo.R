# Reproducible known-truth interoperability demonstration; not field evidence.
suppressPackageStartupMessages(library(aquaTrajectories))
args<-commandArgs(trailingOnly=TRUE)
out<-if(length(args)) args[1L] else tempfile("aqt-habitat-")
dir.create(out,recursive=TRUE,showWarnings=FALSE)
fixture<-file.path(out,"fixture")
if(!dir.exists(fixture)) {
  dir.create(fixture)
  writeLines("1 PINHOLE 100 80 40 40 50 40",file.path(fixture,"cameras.txt"))
  writeLines(c("1 1 0 0 0 0 0 0 1 synthetic.png","50 40 1"),file.path(fixture,"images.txt"))
  writeLines(c("1 0 0 2 10 20 30 0.1 1 0","2 1 0 2 255 0 0 0.2","3 0 1 2 0 255 0 0"),
    file.path(fixture,"points3D.txt"))
  writeLines(c("ply","format ascii 1.0","element vertex 3","property float x",
    "property float y","property float z","end_header","0 0 2","1 0 2","0 1 2"),
    file.path(fixture,"scene.ply"))
}
source<-rbind(c(0,0,0),c(1,0,0),c(0,1,0),c(0,0,1),
  c(1,2,3),c(-2,1,4),c(2,-1,2))
to_metric<-function(x)cbind(10-2*x[,2L],-5+2*x[,1L],3+2*x[,3L])
reg<-aqt_habitat_register(source,to_metric(source),1:4,5:7,"sfm","metric","m",1e-8,1e-8)
stopifnot(reg$passed)
model<-aqt_habitat_read_colmap(fixture,"sfm")
scene<-aqt_habitat_read_ply(file.path(fixture,"scene.ply"),"sfm",representation="surface_sample")
metric_scene<-aqt_habitat_transform_scene(scene,reg)
p<-to_metric(rbind(c(0,0,2),c(.5,0,2),c(4,0,2),c(.5,0,2),c(0,0,2),c(0,0,-1)))
tracks<-aqt_tracks(data.frame(session_id="s",camera_id="c",track_id="001",
  time_s=c(0,1,2,3,7,8),x=p[,1L],y=p[,2L],z=p[,3L],
  observed=c(TRUE,TRUE,TRUE,FALSE,TRUE,TRUE)),units="m",coordinate_system="tank")
v<-aqt_habitat_proximity(tracks,metric_scene,"metric",1.01,1.1)
projected<-aqt_habitat_project_tracks(tracks,model,"1",reg,"metric")
utils::write.csv(reg$residuals,file.path(out,"registration.csv"),row.names=FALSE)
utils::write.csv(metric_scene$points,file.path(out,"scene_points.csv"),row.names=FALSE)
utils::write.csv(as.data.frame(tracks),file.path(out,"tracks.csv"),row.names=FALSE)
utils::write.csv(v$positions,file.path(out,"proximity.csv"),row.names=FALSE,na="")
utils::write.csv(v$summary,file.path(out,"summary.csv"),row.names=FALSE)
utils::write.csv(projected$positions,file.path(out,"projection.csv"),row.names=FALSE,na="")
aqt_habitat_view_html(metric_scene,tracks,"metric",file.path(out,"view.html"),1.1)
if(requireNamespace("png",quietly=TRUE)) {
  # Deliberately synthetic flat image. No OceanXL render is represented.
  png::writePNG(matrix(.35,80,100),file.path(out,"synthetic.png"))
  aqt_habitat_overlay_svg(file.path(out,"synthetic.png"),projected,
    file.path(out,"overlay.svg"),1)
}
for (name in c("scene_le.ply","scene_be.ply")) {
  path<-file.path(fixture,name)
  if(file.exists(path)) {
    x<-aqt_habitat_read_ply(path,"sfm")
    utils::write.csv(x$points,file.path(out,paste0(name,".csv")),row.names=FALSE)
  }
}
converted<-file.path(out,"converted")
if(dir.exists(converted)) {
  binary_model<-aqt_habitat_read_colmap(converted,"sfm")
  utils::write.csv(binary_model$points,file.path(out,"binary_model_points.csv"),row.names=FALSE)
}
if(requireNamespace("RANN",quietly=TRUE)) {
  indexed<-aqt_habitat_proximity(tracks,metric_scene,"metric",1.01,1.1,engine="kd_tree")
  stopifnot(isTRUE(all.equal(indexed$positions$distance_to_sampled_point,
    v$positions$distance_to_sampled_point,tolerance=1e-10)))
}
files<-list.files(out,recursive=TRUE,full.names=TRUE)
files<-files[basename(files)!="SHA256.csv"]
utils::write.csv(data.frame(file=substring(files,nchar(out)+2L),
  sha256=vapply(files,function(x)digest::digest(file=x,algo="sha256"),"")),
  file.path(out,"SHA256.csv"),row.names=FALSE)
cat("AQT_HABITAT_SYNTHETIC_DEMO_PASS\n")
