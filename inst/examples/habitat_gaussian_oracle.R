# Execute native R rendering for an independently generated known-answer fixture.
suppressPackageStartupMessages(library(aquaTrajectories))
args<-commandArgs(trailingOnly=TRUE);stopifnot(length(args)==1L)
root<-args[1L]
model<-aqt_habitat_read_colmap(root,"scene")
elapsed<-numeric()
for(case in list(c(0,0),c(1,0),c(3,0),c(3,1))) {
  degree<-case[1L];dog<-as.logical(case[2L])
  label<-paste0("sh",degree,"_dog",case[2L])
  g<-aqt_habitat_read_gaussians(file.path(root,"scene.ply"),"scene",
    sh_degree=degree,dog=dog)
  path<-file.path(root,paste0(label,".png"))
  elapsed[label]<-system.time(aqt_habitat_render_gaussians(g,model,"1",path,
    background=c(.08,.12,.17)))[["elapsed"]]
  im<-png::readPNG(path)
  grid<-expand.grid(v=0:(dim(im)[1L]-1L),u=0:(dim(im)[2L]-1L))
  grid$red<-as.vector(im[,,1]);grid$green<-as.vector(im[,,2]);grid$blue<-as.vector(im[,,3])
  utils::write.csv(grid,file.path(root,paste0(label,".csv")),row.names=FALSE)
}
jsonlite::write_json(as.list(elapsed),file.path(root,"r_render_seconds.json"),auto_unbox=TRUE)
