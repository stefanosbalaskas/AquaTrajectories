# Metric frame registration and conservative sampled-point movement metrics.
.aqt_hb_idx <- function(x,n,label,min_n) {
  if(!is.numeric(x) || length(x)<min_n || any(!is.finite(x)) ||
      any(x<1 | x>n | x!=floor(x)) || anyDuplicated(x))
    .aqt_hb_stop("Invalid ",label," landmark indices")
  as.integer(x)
}
.aqt_hb_rank <- function(x) {
  d <- svd(sweep(x,2L,colMeans(x),"-"),nu=0,nv=0)$d
  length(d)==3L && d[1L]>0 && d[3L]/d[1L]>1e-8
}
#' Fit a proper 3D similarity transform and evaluate held-out landmarks
#' @export
aqt_habitat_register <- function(source,target,training,holdout,
    source_frame,target_frame,target_units,max_holdout_rmse,max_holdout_error) {
  a <- .aqt_hb_xyz(source,"source landmarks")
  b <- .aqt_hb_xyz(target,"target landmarks")
  if(nrow(a)!=nrow(b)) .aqt_hb_stop("Landmark rows must correspond")
  n<-nrow(a)
  tr <- .aqt_hb_idx(training,n,"training",4L)
  ho <- .aqt_hb_idx(holdout,n,"holdout",3L)
  if(any(tr %in% ho)) .aqt_hb_stop("Training and holdout must be disjoint")
  if(anyDuplicated(as.data.frame(a[c(tr,ho),,drop=FALSE])) ||
     anyDuplicated(as.data.frame(b[c(tr,ho),,drop=FALSE])))
    .aqt_hb_stop("Repeated landmark coordinates")
  if(!.aqt_hb_rank(a[tr,,drop=FALSE]) || !.aqt_hb_rank(b[tr,,drop=FALSE]))
    .aqt_hb_stop("Training landmarks must span three dimensions")
  source_frame <- .aqt_hb_string(source_frame,"source_frame")
  target_frame <- .aqt_hb_string(target_frame,"target_frame")
  if(identical(source_frame,target_frame)) .aqt_hb_stop("Source and target frames must differ")
  target_units <- match.arg(target_units,c("m","cm"))
  max_holdout_rmse <- .aqt_hb_number(max_holdout_rmse,"max_holdout_rmse",0,strict=TRUE)
  max_holdout_error <- .aqt_hb_number(max_holdout_error,"max_holdout_error",0,strict=TRUE)
  ca <- colMeans(a[tr,,drop=FALSE]);cb <- colMeans(b[tr,,drop=FALSE])
  X <- sweep(a[tr,,drop=FALSE],2L,ca,"-")
  Y <- sweep(b[tr,,drop=FALSE],2L,cb,"-")
  s <- svd(crossprod(X,Y))
  D <- diag(c(1,1,if(det(s$u%*%t(s$v))<0) -1 else 1))
  R <- s$u%*%D%*%t(s$v)
  scale <- sum(s$d*diag(D))/sum(X*X)
  if(!is.finite(scale) || scale<=0) .aqt_hb_stop("Nonpositive similarity scale")
  translation <- as.vector(cb-scale*ca%*%R)
  pred <- sweep(scale*a%*%R,2L,translation,"+")
  dist <- sqrt(rowSums((pred-b)^2))
  if(any(!is.finite(dist))) .aqt_hb_stop("Nonfinite registration residual")
  rmse <- sqrt(mean(dist[ho]^2));maxerr<-max(dist[ho])
  role <- rep("unused",n);role[tr]<-"training";role[ho]<-"holdout"
  structure(list(scale=scale,rotation=R,translation=translation,
    source_frame=source_frame,target_frame=target_frame,target_units=target_units,
    residuals=data.frame(landmark_row=seq_len(n),role=role,
      dx=pred[,1L]-b[,1L],dy=pred[,2L]-b[,2L],dz=pred[,3L]-b[,3L],error=dist),
    training_rmse=sqrt(mean(dist[tr]^2)),holdout_rmse=rmse,
    holdout_max_error=maxerr,holdout_n=length(ho),
    thresholds=c(rmse=max_holdout_rmse,max_error=max_holdout_error),
    passed=rmse<=max_holdout_rmse && maxerr<=max_holdout_error,
    independent_truth_verified=FALSE,physical_validation=FALSE),
    class="aqt_habitat_registration")
}
.aqt_hb_registration <- function(reg) {
  if(!inherits(reg,"aqt_habitat_registration") || !isTRUE(reg$passed) ||
     !is.finite(reg$holdout_rmse) || !is.finite(reg$holdout_max_error) ||
     reg$holdout_rmse>reg$thresholds[["rmse"]] ||
     reg$holdout_max_error>reg$thresholds[["max_error"]])
    .aqt_hb_stop("Registration must pass declared holdout thresholds")
  .aqt_hb_number(reg$scale,"registration scale",0,strict=TRUE)
  R <- .aqt_hb_xyz(reg$rotation,"rotation")
  if(nrow(R)!=3L || max(abs(crossprod(R)-diag(3)))>1e-8 || abs(det(R)-1)>1e-8 ||
     length(reg$translation)!=3L || any(!is.finite(reg$translation)))
    .aqt_hb_stop("Invalid proper similarity transform")
  invisible(TRUE)
}
#' Transform XYZ points between declared reconstruction and metric frames
#' @export
aqt_habitat_transform_points <- function(points,registration,frame_id,inverse=FALSE) {
  .aqt_hb_registration(registration)
  p <- .aqt_hb_xyz(points,allow_empty=TRUE)
  if(!is.logical(inverse) || length(inverse)!=1L || is.na(inverse))
    .aqt_hb_stop("inverse must be TRUE or FALSE")
  expected <- if(inverse) registration$target_frame else registration$source_frame
  if(!identical(frame_id,expected)) .aqt_hb_stop("Coordinate frame mismatch")
  out <- if(inverse)
    sweep(p,2L,registration$translation,"-")%*%t(registration$rotation)/registration$scale
  else sweep(registration$scale*p%*%registration$rotation,
             2L,registration$translation,"+")
  .aqt_hb_xyz(out,allow_empty=TRUE)
}
#' Register a habitat point scene into an explicit metric coordinate frame
#' @export
aqt_habitat_transform_scene <- function(scene,registration) {
  .aqt_hb_validate_scene(scene)
  p <- aqt_habitat_transform_points(scene$points,registration,scene$frame_id)
  out <- aqt_habitat_scene(p,registration$target_frame,registration$target_units,
                          scene$representation)
  out$metric_basis <- "declared_landmark_holdout_pass"
  out$provenance <- list(source=scene$provenance,source_frame=scene$frame_id,
    registration=registration)
  out
}
.aqt_hb_track_check <- function(tracks,scene,track_frame) {
  aqt_tracks_validate(tracks);.aqt_hb_validate_scene(scene)
  if(!identical(attr(tracks,"aqt_dimension"),3L) ||
     !identical(attr(tracks,"aqt_coordinate_system"),"tank") ||
     !scene$units %in% c("m","cm") ||
     !identical(attr(tracks,"aqt_units"),scene$units) ||
     !identical(track_frame,scene$frame_id))
    .aqt_hb_stop("Require true XYZ tracks in matching declared metric frame and units")
  if(!nrow(tracks)) .aqt_hb_stop("Empty trajectory table")
  invisible(TRUE)
}
.aqt_hb_groups <- function(d) {
  # Length-prefix labels avoid collisions when identifiers contain delimiters.
  enc <- function(x) paste0(nchar(x,type="bytes"),":",x)
  key <- paste0(enc(d$session_id),enc(d$camera_id),enc(d$track_id))
  unname(split(seq_len(nrow(d)),key))
}
#' Measure distance to sampled habitat points without inferring surfaces
#' @export
aqt_habitat_proximity <- function(tracks,scene,track_frame,threshold,
    max_gap_s,allow_proxy=FALSE,max_pairs=50000000,engine="brute") {
  .aqt_hb_track_check(tracks,scene,track_frame)
  threshold <- .aqt_hb_number(threshold,"threshold",0)
  max_gap_s <- .aqt_hb_number(max_gap_s,"max_gap_s",0,strict=TRUE)
  max_pairs <- .aqt_hb_number(max_pairs,"max_pairs",1,integer=TRUE)
  if(!is.logical(allow_proxy) || length(allow_proxy)!=1L || is.na(allow_proxy))
    .aqt_hb_stop("allow_proxy must be TRUE or FALSE")
  if(scene$representation!="surface_sample" && !allow_proxy)
    .aqt_hb_stop("Non-surface point proxy requires explicit allow_proxy=TRUE")
  d<-as.data.frame(tracks)
  p<-as.matrix(d[,c("x","y","z")])
  valid<-d$observed & apply(p,1L,function(x)all(is.finite(x)))
  engine<-match.arg(engine,c("brute","kd_tree"))
  if(engine=="brute" && as.double(sum(valid))*nrow(scene$points)>max_pairs)
    .aqt_hb_stop("Exact distance computation exceeds pair budget")
  distance<-rep(NA_real_,nrow(d));nearest<-rep(NA_integer_,nrow(d))
  if(engine=="kd_tree" && !requireNamespace("RANN",quietly=TRUE))
    .aqt_hb_stop("Optional RANN package required for kd_tree")
  if(engine=="kd_tree" && any(valid)) {
    nn<-RANN::nn2(scene$points,p[valid,,drop=FALSE],k=1L,
      treetype="kd",searchtype="standard",eps=0)
    if(any(!is.finite(nn$nn.dists)) || any(nn$nn.idx<1L | nn$nn.idx>nrow(scene$points)))
      .aqt_hb_stop("Invalid indexed nearest-neighbour result")
    nearest[valid]<-as.integer(nn$nn.idx[,1L]);distance[valid]<-nn$nn.dists[,1L]
  }
  if(engine=="brute") for(i in which(valid)) {
    sq <- rowSums(sweep(scene$points,2L,p[i,],"-")^2)
    if(any(!is.finite(sq))) .aqt_hb_stop("Nonfinite squared distance")
    j<-which.min(sq);nearest[i]<-j;distance[i]<-sqrt(sq[j])
  }
  near<-distance<=threshold
  detail<-data.frame(source_row=seq_len(nrow(d)),session_id=d$session_id,
    camera_id=d$camera_id,track_id=d$track_id,time_s=d$time_s,
    observed_xyz=valid,nearest_point_row=nearest,
    distance_to_sampled_point=distance,within_threshold=near)
  summary <- do.call(rbind,lapply(.aqt_hb_groups(d),function(ix) {
    ix<-ix[order(d$time_s[ix])]
    v<-valid[ix];nn<-near[ix];dt<-diff(d$time_s[ix])
    n<-length(ix);ok<-if(n>1L) v[-n]&v[-1L]&dt>0&dt<=max_gap_s else logical()
    both<-if(n>1L) ok & !is.na(nn[-n]) & !is.na(nn[-1L]) & nn[-n] & nn[-1L] else logical()
    data.frame(session_id=d$session_id[ix[1L]],camera_id=d$camera_id[ix[1L]],
      track_id=d$track_id[ix[1L]],n_total=n,n_observed_xyz=sum(v),
      n_near=sum(nn,na.rm=TRUE),sample_fraction_near=if(any(v))
        mean(nn[v]) else NA_real_,
      n_supported_intervals=sum(ok),supported_interval_s=sum(dt[ok]),
      both_endpoints_near_s=sum(dt[both]),
      fraction_supported_interval_both_endpoints_near=if(sum(dt[ok])>0)
        sum(dt[both])/sum(dt[ok]) else NA_real_)
  }))
  rownames(summary)<-NULL
  structure(list(positions=detail,summary=summary,frame_id=scene$frame_id,
    units=scene$units,representation=scene$representation,
    metric_basis=scene$metric_basis,threshold=threshold,max_gap_s=max_gap_s,
    engine=engine,approximation_epsilon=0,
    metric="Euclidean distance to nearest supplied point; not surface distance",
    time_interpretation="Observed adjacent interval endpoints; not continuous dwell time",
    physical_validation=FALSE),class="aqt_habitat_proximity")
}
