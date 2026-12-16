test_that("refractive anatomical positions agree with independently solved Snell paths", {
  # Solve the scalar Snell law for a horizontal radial interface offset.
  # Unlike the implementation, this fixture starts at physical XYZ truth.
  K<-diag(3);depth_interface<-1;eta<-1/1.333
  a<-aqt_refractive_camera(K,diag(3),c(-1,0,0),c(0,0,1),c(0,0,1),1,1.333,"m")
  b<-aqt_refractive_camera(K,diag(3),c(1,0,0),c(0,0,1),c(0,0,1),1,1.333,"m")
  pixel<-function(p,center) {
    delta<-p[1:2]-center[1:2];r<-sqrt(sum(delta^2))
    if(r==0)return(c(0,0))
    f<-function(q) {
      sa<-q/sqrt(q*q+depth_interface^2)
      sw<-eta*sa
      q+(p[3]-depth_interface)*sw/sqrt(1-sw^2)-r
    }
    q<-stats::uniroot(f,c(0,r),tol=1e-13)$root
    delta/r*q/depth_interface
  }
  truth<-rbind(c(.2,.3,3),c(.5,1.1,3.8),c(-.3,.7,5))
  pa<-t(apply(truth,1,pixel,center=a$center))
  pb<-t(apply(truth,1,pixel,center=b$center))
  pairs<-data.frame(session_id="s",fish_id="001",frame_id="f0",
    keypoint_id=c("head","mid","tail"),source_id_a=paste0("a",1:3),
    source_id_b=paste0("b",1:3),time_a_s=0,time_b_s=0,
    a_u_px=pa[,1],a_v_px=pa[,2],b_u_px=pb[,1],b_v_px=pb[,2],
    observed_a=TRUE,observed_b=TRUE)
  reconstruct<-function(p=pairs,ca=a,cb=b,angle=1)
    aqt_habitat_body_reconstruct(p,ca,cb,"tank",.01,1e-8,angle)
  ans<-reconstruct()
  expect_equal(ans$n_valid,3L)
  expect_equal(unname(as.matrix(ans$landmarks[,c("x","y","z")])),truth,tolerance=1e-9)
  edges<-data.frame(edge_id=c("e1","e2"),from=c("head","mid"),to=c("mid","tail"))
  m<-aqt_habitat_body_metrics(ans,edges,.01)
  expect_equal(m$edges$length,c(sqrt(sum((truth[1,]-truth[2,])^2)),
    sqrt(sum((truth[2,]-truth[3,])^2))),tolerance=1e-9)
  expect_error(reconstruct(pairs[,-1]),"complete")
  expect_error(reconstruct(cb=a),"physically distinct")
  expect_error(reconstruct(angle=91),"90")
  p<-pairs;p$fish_id[1]<-NA_character_
  expect_error(reconstruct(p),"Missing scoped")
  p<-pairs;p$a_u_px[1]<-Inf
  expect_error(reconstruct(p),"numeric observation")
  p<-pairs;p$time_a_s[1]<-NA_real_
  expect_error(reconstruct(p),"Aligned times")
  p<-pairs;p$observed_b[1]<-NA
  expect_error(reconstruct(p),"logical observation")
  p<-pairs;p$observed_a[]<-FALSE
  expect_equal(reconstruct(p)$n_valid,0L)
  p<-pairs;p$b_v_px[1]<-p$b_v_px[1]+.5
  expect_equal(reconstruct(p)$landmarks$reason[1],"triangulation_rejected")
  expect_error(aqt_habitat_body_metrics(list(),edges,.01),"Expected")
  expect_error(aqt_habitat_body_metrics(ans,edges[,-1],.01),"Require")
  e<-edges;e$from[1]<-NA_character_
  expect_error(aqt_habitat_body_metrics(ans,e,.01),"labels")
  e<-edges;e$to[1]<-e$from[1]
  expect_error(aqt_habitat_body_metrics(ans,e,.01),"self")
  e<-edges;e$to[1]<-"absent"
  expect_true(is.na(aqt_habitat_body_metrics(ans,e,.01)$frames$edge_sum))
})

test_that("physical gate rejects malformed support counts and thresholds", {
  d<-data.frame(trial_id="a",tank_id="A",n_holdout_targets=5,
    n_valid=5,n_invalid=0,valid_fraction=1,rmse_3d=.01,max_error_3d=.02)
  b<-structure(list(per_trial=d,units="m"),class="aqt_target_holdout_audit")
  expect_error(aqt_habitat_physical_gate(list(),.03,.05,.8,1,1),"Expected")
  expect_error(aqt_habitat_physical_gate(b,.03,.05,1.1,1,1),"exceeds")
  b$per_trial$n_valid<-4
  expect_error(aqt_habitat_physical_gate(b,.03,.05,.8,1,1),"counts")
})
