# Actual COLMAP source-model audit, not an accuracy or movement benchmark.
suppressPackageStartupMessages(library(aquaTrajectories))
args<-commandArgs(trailingOnly=TRUE)
stopifnot(length(args)==3L)
model<-aqt_habitat_read_colmap(args[1L],args[2L],max_points=5000000L)
p<-model$points
manifest_file<-file.path(args[1L],"conversion_manifest.json")
conversion<-if(file.exists(manifest_file))jsonlite::read_json(manifest_file,simplifyVector=TRUE) else NULL
if(!is.null(conversion))stopifnot(conversion$counts$points==nrow(p),
  conversion$counts$images==length(model$images),conversion$counts$cameras==length(model$cameras))
centers<-do.call(rbind,lapply(model$images,function(im)im$center))
rot_error<-vapply(model$images,function(im)
  max(abs(crossprod(im$R_w2c)-diag(3))),0.0)
out<-list(scene=args[2L],conversion=conversion,cameras=length(model$cameras),
  images=length(model$images),points=nrow(p),
  camera_models=as.list(table(vapply(model$cameras,function(x)x$model,""))),
  point_coordinate_range=apply(model$scene$points,2,range),
  camera_center_range=apply(centers,2,range),
  source_reprojection_error_px=as.list(stats::quantile(p$reprojection_error_px,
    c(0,.25,.5,.75,.95,1))),
  rotation_orthogonality_max=max(rot_error),source_sha256=as.list(model$scene$provenance$sha256),
  units="arbitrary",physical_validation=FALSE,independent_reprojection_recomputed=FALSE,
  interpretation="Original reconstruction metadata, not metric accuracy or fish tracking evidence.")
jsonlite::write_json(out,args[3L],auto_unbox=TRUE,pretty=TRUE,digits=NA)
cat("AQT_REAL_COLMAP_IMPORT_PASS",args[2L],nrow(p),"points\n")
