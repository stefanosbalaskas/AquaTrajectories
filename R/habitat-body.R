# Reviewed anatomical-keypoint reconstruction. Not automatic fish mesh recovery.
#' Reconstruct time-dependent fish anatomical landmarks from paired views
#' @export
aqt_habitat_body_reconstruct <- function(pairs,camera_a,camera_b,frame_id,
    max_skew_s,max_ray_separation,min_ray_angle_deg) {
  req<-c("session_id","fish_id","frame_id","keypoint_id","source_id_a",
    "source_id_b","time_a_s","time_b_s","a_u_px","a_v_px","b_u_px","b_v_px",
    "observed_a","observed_b")
  if(!is.data.frame(pairs)||!nrow(pairs)||anyDuplicated(names(pairs))||
     !all(req %in% names(pairs))) .aqt_hb_stop("Require complete paired anatomical landmark table")
  frame_id<-.aqt_hb_string(frame_id,"coordinate frame")
  if(!inherits(camera_a,"aqt_refraction_camera")||
     !inherits(camera_b,"aqt_refraction_camera")||
     !identical(camera_a$units,camera_b$units)||
     !camera_a$units %in% c("m","cm")||
     sqrt(sum((camera_a$center-camera_b$center)^2))<=1e-10)
    .aqt_hb_stop("Two physically distinct compatible refractive cameras required")
  max_skew_s<-.aqt_hb_number(max_skew_s,"max_skew_s",0)
  max_ray_separation<-.aqt_hb_number(max_ray_separation,"max_ray_separation",0)
  min_ray_angle_deg<-.aqt_hb_number(min_ray_angle_deg,"min_ray_angle_deg",0,strict=TRUE)
  if(min_ray_angle_deg>90) .aqt_hb_stop("Ray angle threshold must not exceed 90 degrees")
  d<-pairs[,req,drop=FALSE]
  for(nm in req[1:6]) {
    if(anyNA(d[[nm]])||any(!nzchar(as.character(d[[nm]]))))
      .aqt_hb_stop("Missing scoped anatomical or source ID")
    d[[nm]]<-as.character(d[[nm]])
  }
  if(anyDuplicated(d[,req[1:4]])||
     anyDuplicated(d[,c("session_id","source_id_a","time_a_s")])||
     anyDuplicated(d[,c("session_id","source_id_b","time_b_s")]))
    .aqt_hb_stop("Duplicate landmark or reused source observation")
  for(nm in req[7:12]) {
    if(!is.numeric(d[[nm]])||any(is.infinite(d[[nm]])))
      .aqt_hb_stop("Invalid numeric observation")
  }
  if(any(!is.finite(d$time_a_s)|!is.finite(d$time_b_s)))
    .aqt_hb_stop("Aligned times must be finite")
  if(!is.logical(d$observed_a)||!is.logical(d$observed_b)||
     anyNA(d$observed_a)||anyNA(d$observed_b))
    .aqt_hb_stop("Explicit logical observation flags required")
  d$source_row<-seq_len(nrow(d))
  d$time_s<-d$time_a_s/2+d$time_b_s/2
  d$time_skew_s<-abs(d$time_a_s-d$time_b_s)
  observed<-d$observed_a&d$observed_b&
    stats::complete.cases(d[,req[9:12]])
  valid_input<-observed & d$time_skew_s<=max_skew_s
  d$reason<-ifelse(!observed,"missing_source",
    ifelse(d$time_skew_s>max_skew_s,"time_skew","invalid_rays"))
  d$x<-d$y<-d$z<-d$ray_angle_deg<-d$ray_separation<-rep(NA_real_,nrow(d))
  d$valid<-FALSE
  if(any(valid_input)) {
    idx<-which(valid_input)
    a<-as.matrix(d[idx,c("a_u_px","a_v_px")])
    b<-as.matrix(d[idx,c("b_u_px","b_v_px")])
    ra<-aqt_refractive_rays(camera_a,a);rb<-aqt_refractive_rays(camera_b,b)
    ok<-ra$valid&rb$valid
    if(any(ok)) {
      j<-idx[ok]
      cosine<-abs(rowSums(as.matrix(ra[ok,4:6])*as.matrix(rb[ok,4:6])))
      angle<-acos(pmax(0,pmin(1,cosine)))*180/pi
      d$ray_angle_deg[j]<-angle
      d$reason[j]<-"weak_geometry"
      strong<-angle>=min_ray_angle_deg
      if(any(strong)) {
        k<-j[strong];local<-which(ok)[strong]
        tri<-aqt_refractive_triangulate(camera_a,camera_b,
          a[local,,drop=FALSE],b[local,,drop=FALSE],
          max_separation=max_ray_separation)
        d[k,c("x","y","z")]<-tri[,c("x","y","z")]
        d$ray_separation[k]<-tri$separation
        d$valid[k]<-tri$valid
        d$reason[k]<-ifelse(tri$valid,"accepted","triangulation_rejected")
      }
    }
  }
  structure(list(landmarks=d,coordinate_frame=frame_id,units=camera_a$units,
    thresholds=c(max_skew_s=max_skew_s,max_ray_separation=max_ray_separation,
      min_ray_angle_deg=min_ray_angle_deg),n_total=nrow(d),n_valid=sum(d$valid),
    identity_verified=FALSE,clock_verified=FALSE,physical_validation=FALSE,
    interpretation="Triangulated reviewed anatomical keypoints; no surface mesh or automatic identity"),
    class="aqt_habitat_body")
}

#' Measure reconstructed anatomical edges and whole skeleton path length
#' @export
aqt_habitat_body_metrics <- function(body,edges,max_frame_span_s) {
  if(!inherits(body,"aqt_habitat_body")) .aqt_hb_stop("Expected reconstructed body landmarks")
  if(!is.data.frame(edges)||!nrow(edges)||
     !all(c("edge_id","from","to") %in% names(edges)))
    .aqt_hb_stop("Require edge_id, from and to columns")
  e<-as.data.frame(edges[,c("edge_id","from","to")])
  for(nm in names(e)) {
    e[[nm]]<-as.character(e[[nm]])
    if(anyNA(e[[nm]])||any(!nzchar(e[[nm]]))) .aqt_hb_stop("Invalid anatomical edge labels")
  }
  if(anyDuplicated(e$edge_id)||any(e$from==e$to)||
     anyDuplicated(data.frame(a=pmin(e$from,e$to),b=pmax(e$from,e$to))))
    .aqt_hb_stop("Duplicate or self anatomical edges")
  max_frame_span_s<-.aqt_hb_number(max_frame_span_s,"max_frame_span_s",0)
  d<-body$landmarks
  enc<-function(x)paste0(nchar(x,type="bytes"),":",x)
  key<-paste0(enc(d$session_id),enc(d$fish_id),enc(d$frame_id))
  gr<-unname(split(seq_len(nrow(d)),key))
  result<-vector("list",length(gr));summary<-result
  for(i in seq_along(gr)) {
    z<-d[gr[[i]],,drop=FALSE]
    # Time span uses both source clocks across the entire declared frame.
    span<-max(c(z$time_a_s,z$time_b_s))-min(c(z$time_a_s,z$time_b_s))
    a<-match(e$from,z$keypoint_id);b<-match(e$to,z$keypoint_id)
    ok<-!is.na(a)&!is.na(b)
    ok[ok]<-z$valid[a[ok]]&z$valid[b[ok]]
    ok<-ok & span<=max_frame_span_s
    distance<-rep(NA_real_,nrow(e))
    if(any(ok)) {
      p<-as.matrix(z[a[ok],c("x","y","z")])
      q<-as.matrix(z[b[ok],c("x","y","z")])
      distance[ok]<-sqrt(rowSums((p-q)^2))
    }
    result[[i]]<-data.frame(session_id=z$session_id[1L],fish_id=z$fish_id[1L],
      frame_id=z$frame_id[1L],e,frame_span_s=span,valid=ok,length=distance)
    summary[[i]]<-data.frame(session_id=z$session_id[1L],fish_id=z$fish_id[1L],
      frame_id=z$frame_id[1L],frame_span_s=span,n_edges=nrow(e),
      n_valid=sum(ok),edge_sum=if(all(ok))sum(distance) else NA_real_)
  }
  structure(list(edges=do.call(rbind,result),frames=do.call(rbind,summary),
    units=body$units,coordinate_frame=body$coordinate_frame,
    interpretation="Sum of declared edge lengths only when all edges valid; not volumetric body or curved length",
    physical_validation=FALSE),class="aqt_habitat_body_metrics")
}

#' Assess prespecified physical holdout thresholds for each target trial
#' @export
aqt_habitat_physical_gate <- function(benchmark,max_trial_rmse,max_target_error,
    min_valid_fraction,min_tanks,min_trials,min_targets_per_trial=3L) {
  if(!inherits(benchmark,"aqt_target_holdout_audit")||
     !is.data.frame(benchmark$per_trial)||!nrow(benchmark$per_trial))
    .aqt_hb_stop("Expected actual target holdout audit")
  max_trial_rmse<-.aqt_hb_number(max_trial_rmse,"max_trial_rmse",0,strict=TRUE)
  max_target_error<-.aqt_hb_number(max_target_error,"max_target_error",0,strict=TRUE)
  min_valid_fraction<-.aqt_hb_number(min_valid_fraction,"min_valid_fraction",0,strict=TRUE)
  if(min_valid_fraction>1) .aqt_hb_stop("Minimum valid fraction exceeds one")
  min_tanks<-.aqt_hb_number(min_tanks,"min_tanks",1,integer=TRUE)
  min_trials<-.aqt_hb_number(min_trials,"min_trials",1,integer=TRUE)
  min_targets_per_trial<-.aqt_hb_number(min_targets_per_trial,
    "min_targets_per_trial",3,integer=TRUE)
  d<-benchmark$per_trial
  req<-c("trial_id","tank_id","n_holdout_targets","n_valid","n_invalid",
    "valid_fraction","rmse_3d","max_error_3d")
  if(!all(req %in% names(d))||anyNA(d$trial_id)||anyNA(d$tank_id)||
     anyDuplicated(d$trial_id)||any(!nzchar(as.character(d$tank_id)))||
     any(!is.finite(d$n_holdout_targets)|!is.finite(d$n_valid)|!is.finite(d$n_invalid))||
     any(d$n_holdout_targets<1|d$n_valid<0|d$n_invalid<0)||
     any(d$n_holdout_targets!=d$n_valid+d$n_invalid))
    .aqt_hb_stop("Inconsistent target counts")
  d$valid_fraction_recomputed<-d$n_valid/d$n_holdout_targets
  if(any(!is.finite(d$valid_fraction))||
     any(abs(d$valid_fraction-d$valid_fraction_recomputed)>1e-10))
    .aqt_hb_stop("Inconsistent target validity fractions")
  d$passes_support<-d$n_holdout_targets>=min_targets_per_trial &
    d$valid_fraction_recomputed>=min_valid_fraction
  d$passes_error<-is.finite(d$rmse_3d)&is.finite(d$max_error_3d)&
    d$rmse_3d>=0&d$max_error_3d>=d$rmse_3d&
    d$rmse_3d<=max_trial_rmse&d$max_error_3d<=max_target_error
  d$passed<-d$passes_support&d$passes_error
  support<-length(unique(d$tank_id))>=min_tanks && nrow(d)>=min_trials
  structure(list(per_trial=d,passed=support&&all(d$passed),
    support_passed=support,n_tanks=length(unique(d$tank_id)),n_trials=nrow(d),
    thresholds=list(max_trial_rmse=max_trial_rmse,max_target_error=max_target_error,
      min_valid_fraction=min_valid_fraction,min_tanks=min_tanks,min_trials=min_trials,
      min_targets_per_trial=min_targets_per_trial),units=benchmark$units,
    external_survey_verified=FALSE,physical_validation=FALSE,
    interpretation="Conditional numeric acceptance against supplied held-out survey targets; not independent certification"),
    class="aqt_habitat_physical_gate")
}
