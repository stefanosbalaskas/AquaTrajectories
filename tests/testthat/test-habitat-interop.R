hb_landmarks <- function() rbind(c(0,0,0),c(1,0,0),c(0,1,0),c(0,0,1),
  c(1,2,3),c(-2,1,4),c(2,-1,2))
hb_metric <- function(x) cbind(10-2*x[,2L],-5+2*x[,1L],3+2*x[,3L])
hb_reg <- function() {
  s<-hb_landmarks()
  aqt_habitat_register(s,hb_metric(s),1:4,5:7,"sfm","metric","m",1e-8,1e-8)
}
hb_tracks <- function() {
  w<-rbind(c(0,0,2),c(.5,0,2),c(4,0,2),c(.5,0,2),c(0,0,2),c(0,0,-1))
  p<-hb_metric(w)
  aqt_tracks(data.frame(session_id="s",camera_id="c",track_id="001",
    time_s=c(0,1,2,3,7,8),x=p[,1],y=p[,2],z=p[,3],
    observed=c(TRUE,TRUE,TRUE,FALSE,TRUE,TRUE)),units="m",coordinate_system="tank")
}
hb_colmap <- function() {
  d<-tempfile("colmap-");dir.create(d)
  writeLines("1 PINHOLE 100 80 40 40 50 40",file.path(d,"cameras.txt"))
  writeLines(c("# image records","1 1 0 0 0 0 0 0 1 synthetic.png","50 40 1",
    "2 0.7071067811865476 0 0 0.7071067811865476 1 2 3 1 other.png",""),
    file.path(d,"images.txt"))
  writeLines(c("1 0 0 2 10 20 30 0.1 1 0","2 1 0 2 255 0 0 0.2",
    "3 0 1 2 0 255 0 0"),file.path(d,"points3D.txt"))
  d
}
hb_ply <- function(format="ascii",gs=FALSE) {
  path<-tempfile(fileext=".ply")
  props<-c("property float x","property uchar red","property double y","property float z")
  if(gs) props<-c(props,paste("property float",c("opacity","scale_0","scale_1","scale_2",
    "rot_0","rot_1","rot_2","rot_3")))
  hdr<-c("ply",paste("format",format,"1.0"),"element vertex 2",props,"end_header")
  con<-file(path,"wb");on.exit(close(con))
  writeBin(charToRaw(paste0(paste(hdr,collapse="\n"),"\n")),con)
  rows<-list(c(1,128,2,3),c(-4,255,5.25,-6))
  if(gs) rows<-lapply(rows,c,0,0,0,0,1,0,0,0)
  if(format=="ascii") {
    writeBin(charToRaw(paste0(paste(vapply(rows,paste,"",collapse=" "),collapse="\n"),"\n")),con)
  } else {
    e<-if(format=="binary_little_endian") "little" else "big"
    for(r in rows) {
      writeBin(as.numeric(r[1L]),con,size=4,endian=e)
      writeBin(as.raw(r[2L]),con)
      writeBin(as.numeric(r[3L]),con,size=8,endian=e)
      writeBin(as.numeric(r[4L]),con,size=4,endian=e)
      if(gs) writeBin(as.numeric(r[5:12]),con,size=4,endian=e)
    }
  }
  path
}

test_that("dataset metadata is explicit and incorrect archives fail closed", {
  x<-aqt_habitat_dataset_catalog()
  expect_equal(nrow(x),5L)
  expect_equal(length(unique(x$doi)),2L)
  expect_true(all(nchar(x$md5)==32L))
  p<-tempfile();writeLines("not an archive",p)
  expect_error(aqt_habitat_archive_audit(p,"Abyssal"),"MD5")
  expect_error(aqt_habitat_archive_audit(p,"unknown"))
  expect_error(aqt_habitat_scene(matrix(1,2,2),"x"),"XYZ")
  expect_error(aqt_habitat_scene(matrix(1,1,3),"",units="m"),"frame_id")
  expect_error(aqt_habitat_scene(matrix(1,1,3),"f",units="px"))
})
test_that("COLMAP import preserves IDs and world-to-camera convention", {
  p<-hb_colmap();on.exit(unlink(p,recursive=TRUE))
  x<-aqt_habitat_read_colmap(p,"sfm")
  expect_equal(names(x$images),c("1","2"))
  expect_equal(x$images[["2"]]$center,c(-2,1,-3),tolerance=1e-12)
  expect_equal(x$images[["2"]]$n_observations,0L)
  expect_equal(x$scene$units,"arbitrary")
  expect_equal(x$scene$representation,"sparse_landmark")
  expect_equal(x$points$point_id,c("1","2","3"))
  expect_equal(length(x$scene$provenance$sha256),3L)
  expect_error(aqt_habitat_read_colmap(p,"sfm",max_points=2L),"budget")
  expect_error(aqt_habitat_read_colmap(p,"sfm",max_bytes=1),"oversized")
  writeLines(c("1 2 0 0 0 0 0 0 1 bad.png",""),file.path(p,"images.txt"))
  expect_error(aqt_habitat_read_colmap(p,"sfm"),"quaternion")
  writeLines(c("1 1 0 0 0 0 0 0 99 bad.png",""),file.path(p,"images.txt"))
  expect_error(aqt_habitat_read_colmap(p,"sfm"),"unknown camera")
})
test_that("ASCII and both binary byte orders preserve mixed-width XYZ", {
  truth<-rbind(c(1,2,3),c(-4,5.25,-6))
  for(fmt in c("ascii","binary_little_endian","binary_big_endian")) {
    p<-hb_ply(fmt)
    x<-aqt_habitat_read_ply(p,"sfm")
    expect_equal(unname(x$points),truth)
    expect_equal(x$provenance$format,fmt)
    expect_equal(nchar(x$provenance$sha256),64L)
    expect_error(aqt_habitat_read_ply(p,"sfm",max_vertices=1L),"budget")
    unlink(p)
  }
  p<-hb_ply("binary_little_endian",TRUE)
  x<-aqt_habitat_read_ply(p,"sfm")
  expect_equal(x$representation,"gaussian_center")
  expect_error(aqt_habitat_read_ply(p,"sfm",representation="surface_sample"),
    "Gaussian centres")
  b<-readBin(p,"raw",n=file.info(p)$size);writeBin(b[-length(b)],p)
  expect_error(aqt_habitat_read_ply(p,"sfm"),"Truncated")
  unlink(p)
  p<-tempfile();writeLines(c("ply","format ascii 1.0","element vertex 1",
    "property float x","property float y","property float z","end_header","0 NaN 0"),p)
  expect_error(aqt_habitat_read_ply(p,"sfm"),"numeric")
  unlink(p)
})
test_that("similarity is proper, independently held out and invertible", {
  s<-hb_landmarks();b<-hb_metric(s);reg<-hb_reg()
  expect_true(reg$passed)
  expect_equal(reg$scale,2,tolerance=1e-12)
  expect_equal(det(reg$rotation),1,tolerance=1e-12)
  expect_equal(reg$translation,c(10,-5,3),tolerance=1e-12)
  expect_equal(unname(aqt_habitat_transform_points(s,reg,"sfm")),b,tolerance=1e-12)
  expect_equal(unname(aqt_habitat_transform_points(b,reg,"metric",TRUE)),s,tolerance=1e-12)
  expect_error(aqt_habitat_transform_points(s,reg,"metric"),"frame mismatch")
  expect_error(aqt_habitat_register(s,b,1:4,4:7,"sfm","metric","m",1,1),"disjoint")
  bad<-b;bad[7,1]<-bad[7,1]+10
  fail<-aqt_habitat_register(s,bad,1:4,5:7,"sfm","metric","m",.1,.2)
  expect_false(fail$passed)
  expect_equal(fail$holdout_max_error,10,tolerance=1e-10)
  expect_error(aqt_habitat_transform_points(s,fail,"sfm"),"holdout")
  flat<-s;flat[1:4,3]<-0
  expect_error(aqt_habitat_register(flat,b,1:4,5:7,"sfm","metric","m",1,1),"three dimensions|Repeated")
  reflected<-b;reflected[,1]<- -reflected[,1]
  ref<-aqt_habitat_register(s,reflected,1:4,5:7,"sfm","metric","m",1e-8,1e-8)
  expect_false(ref$passed)
  expect_equal(det(ref$rotation),1,tolerance=1e-12)
})
test_that("proximity retains missingness and never bridges unsupported intervals", {
  p<-rbind(c(0,0,2),c(1,0,2),c(0,1,2))
  scene<-aqt_habitat_scene(p,"sfm","arbitrary","surface_sample")
  reg<-hb_reg()
  registered<-aqt_habitat_transform_scene(scene,reg)
  expect_equal(scene$units,"arbitrary")
  expect_equal(registered$metric_basis,"declared_landmark_holdout_pass")
  tr<-hb_tracks()
  v<-aqt_habitat_proximity(tr,registered,"metric",1.01,1.1)
  expect_equal(v$positions$source_row,1:6)
  expect_equal(v$positions$distance_to_sampled_point,c(0,1,6,NA,0,6),tolerance=1e-10)
  expect_equal(v$summary$n_observed_xyz,5L)
  expect_equal(v$summary$sample_fraction_near,3/5)
  expect_equal(v$summary$supported_interval_s,3)
  expect_equal(v$summary$both_endpoints_near_s,1)
  expect_equal(v$summary$fraction_supported_interval_both_endpoints_near,1/3)
  expect_error(aqt_habitat_proximity(tr,registered,"wrong",1,1),"frame")
  expect_error(aqt_habitat_proximity(tr,registered,"metric",1,1,max_pairs=1),"budget")
  proxy<-registered;proxy$representation<-"gaussian_center"
  expect_error(aqt_habitat_proximity(tr,proxy,"metric",1,1),"allow_proxy")
  expect_equal(aqt_habitat_proximity(tr,proxy,"metric",1,1,TRUE)$representation,
    "gaussian_center")
  tr$observed[]<-FALSE
  zero<-aqt_habitat_proximity(tr,registered,"metric",1,1)
  expect_true(is.na(zero$summary$sample_fraction_near))
  expect_equal(zero$summary$supported_interval_s,0)
})
test_that("camera overlay rejects invalid depth and viewer respects gaps", {
  p<-hb_colmap();on.exit(unlink(p,recursive=TRUE))
  model<-aqt_habitat_read_colmap(p,"sfm")
  tr<-hb_tracks();reg<-hb_reg()
  out<-aqt_habitat_project_tracks(tr,model,"1",reg,"metric")
  expect_equal(out$positions$u[1:3],c(50,60,130),tolerance=1e-10)
  expect_equal(out$positions$v[1:3],rep(40,3),tolerance=1e-10)
  expect_equal(out$positions$in_frame,c(TRUE,TRUE,FALSE,FALSE,TRUE,FALSE))
  expect_false(out$occlusion_assessed)
  model$cameras[["1"]]$model<-"RADIAL"
  expect_error(aqt_habitat_project_tracks(tr,model,"1",reg,"metric"),"undistorted")
  scene<-aqt_habitat_transform_scene(model$scene,reg)
  html<-tempfile(fileext=".html")
  h<-aqt_habitat_view_html(scene,tr,"metric",html,1.1,max_scene_points=2L)
  expect_equal(h$scene_displayed,2L);expect_equal(h$path_runs,2L)
  payload_line<-grep('<script type="application/json" id="payload">',
    readLines(html),value=TRUE,fixed=TRUE)
  expect_length(payload_line,1L)
  payload<-sub('^<script type="application/json" id="payload">','',payload_line)
  payload<-sub('</script>$','',payload)
  expect_true(jsonlite::validate(payload))
  decoded<-jsonlite::parse_json(payload,simplifyVector=FALSE)
  expect_equal(length(decoded$paths),2L)
  expect_equal(length(decoded$paths[[1L]]),3L)
  expect_equal(length(decoded$paths[[2L]]),2L)
  expect_error(aqt_habitat_view_html(scene,tr,"metric",html,1.1),"overwrite")
  unlink(html)
  if(requireNamespace("png",quietly=TRUE)) {
    im<-tempfile(fileext=".png");png::writePNG(matrix(.4,80,100),im)
    svg<-tempfile(fileext=".svg")
    a<-aqt_habitat_overlay_svg(im,out,svg,1)
    expect_equal(a$n_projected,1L)
    expect_true(any(grepl('cx="60.00000000"',readLines(svg),fixed=TRUE)))
    expect_error(aqt_habitat_overlay_svg(im,out,svg,1),"overwrite")
    unlink(c(im,svg))
  }
})

test_that("indexed exact nearest distances agree with the brute oracle", {
  skip_if_not_installed("RANN")
  tr<-hb_tracks()
  s<-aqt_habitat_scene(hb_metric(rbind(c(0,0,2),c(1,0,2),c(0,1,2))),
    "metric","m","surface_sample")
  a<-aqt_habitat_proximity(tr,s,"metric",1.01,1.1)
  b<-aqt_habitat_proximity(tr,s,"metric",1.01,1.1,engine="kd_tree")
  expect_equal(b$positions$distance_to_sampled_point,a$positions$distance_to_sampled_point)
  expect_equal(b$summary,a$summary)
  expect_equal(b$approximation_epsilon,0)
})

test_that("viewer payload contains complete XYZ arrays including singletons", {
  tr<-hb_tracks()
  tr$observed[]<-FALSE
  tr$observed[2L]<-TRUE
  scene<-aqt_habitat_scene(matrix(c(1,2,3),1L,3L),"metric","m","surface_sample")
  h<-tempfile(fileext=".html")
  aqt_habitat_view_html(scene,tr,"metric",h,1.1)
  line<-grep('<script type="application/json" id="payload">',readLines(h),
    value=TRUE,fixed=TRUE)
  p<-sub('</script>$','',sub('^<script type="application/json" id="payload">','',line))
  x<-jsonlite::parse_json(p,simplifyVector=FALSE)
  expect_length(x$scene,1L)
  expect_equal(unlist(x$scene[[1L]]),c(1,2,3))
  expect_length(x$paths,1L)
  expect_length(x$paths[[1L]],1L)
  expect_equal(unlist(x$paths[[1L]][[1L]]),c(10,-4,7))
  unlink(h)
})
