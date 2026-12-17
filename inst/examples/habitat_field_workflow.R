# Local, source-preserving habitat workflow using explicit references.
# Usage: Rscript habitat_field_workflow.R config.json NEW_OUTPUT_DIRECTORY
# No network, external executable, reconstruction training or calibration claim.
main <- function(args=commandArgs(trailingOnly=TRUE)) {
  if(length(args)!=2L) stop("Usage: Rscript habitat_field_workflow.R config.json NEW_OUTPUT_DIRECTORY",call.=FALSE)
  suppressPackageStartupMessages(library(aquaTrajectories))
  cfg_path<-normalizePath(args[1L],mustWork=TRUE)
  cfg<-jsonlite::read_json(cfg_path,simplifyVector=TRUE)
  fail<-function(...)stop(...,call.=FALSE)
  text<-function(x,label) {
    if(!is.character(x)||length(x)!=1L||is.na(x)||!nzchar(trimws(x)))
      fail("Missing or invalid ",label)
    x
  }
  path<-function(x,label,directory=FALSE) {
    x<-text(x,label)
    # Relative paths are resolved relative to the configuration file.
    if(!grepl("^([/\\\\]|[A-Za-z]:)",x)) x<-file.path(dirname(cfg_path),x)
    p<-normalizePath(x,mustWork=TRUE)
    if(!identical(dir.exists(p),directory)) fail("Unexpected input type: ",label)
    p
  }
  number<-function(x,label,allow_zero=FALSE) {
    if(!is.numeric(x)||length(x)!=1L||!is.finite(x)||
       (if(allow_zero) x<0 else x<=0)) fail("Invalid ",label)
    x
  }
  flag<-function(x,label) {
    if(!is.logical(x)||length(x)!=1L||is.na(x)) fail("Invalid ",label)
    x
  }
  choice<-function(x,allowed,label) {
    x<-text(x,label)
    if(!x %in% allowed) fail("Unsupported ",label)
    x
  }
  if(!is.list(cfg) || is.null(names(cfg))) fail("Expected configuration JSON object")
  allowed<-c("scene_ply","landmarks_csv","tracks_csv","source_frame","metric_frame",
    "metric_units","representation","reference_basis","max_holdout_rmse",
    "max_holdout_error","proximity_threshold","max_gap_s","allow_proxy",
    "engine","max_vertices","max_scene_bytes","max_pairs","max_view_scene_points",
    "max_view_track_points","colmap_directory","image_id","render_png",
    "render_time_s","render_tolerance_s","render_session_id")
  if(length(setdiff(names(cfg),allowed))) fail("Unknown configuration keys")
  sf<-text(cfg$source_frame,"source_frame")
  mf<-text(cfg$metric_frame,"metric_frame")
  units<-choice(cfg$metric_units,c("m","cm"),"metric_units")
  representation<-choice(cfg$representation,c("unclassified","surface_sample",
    "sparse_landmark","gaussian_center"),"representation")
  basis<-text(cfg$reference_basis,"reference_basis")
  rmse<-number(cfg$max_holdout_rmse,"max_holdout_rmse")
  maximum<-number(cfg$max_holdout_error,"max_holdout_error")
  threshold<-number(cfg$proximity_threshold,"proximity_threshold",TRUE)
  gap<-number(cfg$max_gap_s,"max_gap_s")
  proxy<-flag(cfg$allow_proxy,"allow_proxy")
  engine<-choice(cfg$engine,c("brute","kd_tree"),"engine")
  default<-function(x,value)if(is.null(x))value else x
  scene_file<-path(cfg$scene_ply,"scene_ply")
  landmark_file<-path(cfg$landmarks_csv,"landmarks_csv")
  track_file<-path(cfg$tracks_csv,"tracks_csv")
  source_files<-c(configuration=cfg_path,scene_ply=scene_file,
    landmarks_csv=landmark_file,tracks_csv=track_file)
  colmap<-NULL;render<-NULL
  if(!is.null(cfg$colmap_directory)) {
    colmap<-path(cfg$colmap_directory,"colmap_directory",TRUE)
    image_id<-text(cfg$image_id,"image_id")
    source_files<-c(source_files,stats::setNames(file.path(colmap,
      c("cameras.txt","images.txt","points3D.txt")),
      c("colmap_cameras","colmap_images","colmap_points")))
  } else if(!is.null(cfg$image_id)) fail("image_id requires colmap_directory")
  if(!is.null(cfg$render_png)) {
    if(is.null(colmap)) fail("render_png requires colmap_directory")
    render<-path(cfg$render_png,"render_png")
    source_files<-c(source_files,render_png=render)
    time<-cfg$render_time_s
    if(!is.numeric(time)||length(time)!=1L||!is.finite(time))fail("Invalid render_time_s")
    tolerance<-number(default(cfg$render_tolerance_s,0),"render_tolerance_s",TRUE)
    session<-cfg$render_session_id
    if(!is.null(session))text(session,"render_session_id")
  } else if(any(c("render_time_s","render_tolerance_s","render_session_id") %in% names(cfg))) {
    fail("Render selection requires render_png")
  }
  if(any(!file.exists(source_files)))fail("Missing input file")
  sha<-function(x)digest::digest(file=x,algo="sha256")
  source_sha<-vapply(source_files,sha,"")
  out<-args[2L]
  if(file.exists(out)||dir.exists(out))fail("Output directory must not already exist")
  parent<-dirname(out)
  if(!dir.exists(parent))fail("Output parent directory must exist")
  out<-file.path(normalizePath(parent,mustWork=TRUE),basename(out))
  stage<-tempfile(".aqt-field-",tmpdir=dirname(out))
  if(!dir.create(stage))fail("Could not create staging directory")
  on.exit(if(dir.exists(stage))unlink(stage,recursive=TRUE),add=TRUE)
  tab<-utils::read.csv(landmark_file,stringsAsFactors=FALSE,
    colClasses=c(landmark_id="character",role="character"),check.names=FALSE)
  req<-c("landmark_id","role","source_x","source_y","source_z",
    "target_x","target_y","target_z")
  if(anyDuplicated(names(tab)) || !all(req %in% names(tab)) ||
     anyNA(tab$landmark_id)||any(!nzchar(tab$landmark_id))||
     anyDuplicated(tab$landmark_id)||anyNA(tab$role)||
     any(!tab$role %in% c("training","holdout")))fail("Invalid landmark table")
  reg<-aqt_habitat_register(as.matrix(tab[,req[3:5]]),
    as.matrix(tab[,req[6:8]]),which(tab$role=="training"),
    which(tab$role=="holdout"),sf,mf,units,rmse,maximum)
  if(!reg$passed) {
    fail("Holdout gate failed: RMSE=",format(reg$holdout_rmse,digits=12),
      ", maximum=",format(reg$holdout_max_error,digits=12),
      " ",units,". No analytical outputs published.")
  }
  scene<-aqt_habitat_read_ply(scene_file,sf,representation=representation,
    max_vertices=default(cfg$max_vertices,2000000L),
    max_bytes=default(cfg$max_scene_bytes,512*1024^2))
  metric_scene<-aqt_habitat_transform_scene(scene,reg)
  tracks<-aqt_import_csv(track_file,units=units,coordinate_system="tank")
  proximity<-aqt_habitat_proximity(tracks,metric_scene,mf,threshold,gap,
    allow_proxy=proxy,max_pairs=default(cfg$max_pairs,50000000),engine=engine)
  write_csv<-function(x,name)utils::write.csv(x,file.path(stage,name),row.names=FALSE,na="")
  write_csv(cbind(landmark_id=tab$landmark_id,reg$residuals),"registration.csv")
  write_csv(proximity$positions,"proximity.csv")
  write_csv(proximity$summary,"summary.csv")
  viewer<-aqt_habitat_view_html(metric_scene,tracks,mf,
    file.path(stage,"view.html"),gap,
    max_scene_points=default(cfg$max_view_scene_points,20000L),
    max_track_points=default(cfg$max_view_track_points,50000L))
  overlay<-NULL
  if(!is.null(colmap)) {
    model<-aqt_habitat_read_colmap(colmap,sf)
    projection<-aqt_habitat_project_tracks(tracks,model,image_id,reg,mf)
    write_csv(projection$positions,"projection.csv")
    if(!is.null(render)) {
      overlay<-aqt_habitat_overlay_svg(render,projection,
        file.path(stage,"overlay.svg"),time,tolerance,session)
    }
  }
  # Check the immutable input contract after analysis, before publication.
  if(!identical(source_sha,vapply(source_files,sha,"")))fail("Input changed during execution")
  output_files<-list.files(stage,full.names=TRUE)
  output_sha<-stats::setNames(vapply(output_files,sha,""),basename(output_files))
  manifest<-list(package_version=as.character(utils::packageVersion("aquaTrajectories")),
    source_sha256=as.list(source_sha),output_sha256=as.list(output_sha),
    declared_reference_basis=basis,source_frame=sf,metric_frame=mf,metric_units=units,
    representation=metric_scene$representation,reference_truth_verified=FALSE,
    physical_validation=FALSE,registration=list(scale=reg$scale,
      rotation=reg$rotation,translation=reg$translation,training_rmse=reg$training_rmse,
      holdout_rmse=reg$holdout_rmse,holdout_max_error=reg$holdout_max_error,
      holdout_n=reg$holdout_n,thresholds=as.list(reg$thresholds),passed=reg$passed),
    proximity=list(engine=engine,threshold=threshold,max_gap_s=gap,
      interpretation=proximity$metric,time_interpretation=proximity$time_interpretation),
    viewer=list(scene_total=viewer$scene_total,scene_displayed=viewer$scene_displayed,
      path_runs=viewer$path_runs),
    overlay=if(is.null(overlay))NULL else list(n_projected=overlay$n_projected,
      occlusion_assessed=FALSE),
    limitations=c("Reference truth and coordinate-frame declarations are caller supplied.",
      "Distance is to sampled points, not a continuous surface.",
      "Time support is adjacent observed endpoints, not continuous dwell.",
      "No biological identities, refraction correction or render timing verified."))
  jsonlite::write_json(manifest,file.path(stage,"manifest.json"),auto_unbox=TRUE,
    digits=NA,pretty=TRUE)
  if(file.exists(out)||dir.exists(out)||!file.rename(stage,out))
    fail("Could not publish output directory without overwriting")
  cat("AQT_HABITAT_FIELD_WORKFLOW_PASS\n")
  invisible(out)
}
main()
