# Residual defensive-path tests. The injected I/O/third-party faults
# are deliberately distinguished from normal binary and numerical fixtures.
test_that("a short binary read after the initial size check is rejected", {
  p<-tempfile(fileext=".ply");on.exit(unlink(p))
  fields<-c("x","y","z","f_dc_0","f_dc_1","f_dc_2","opacity",
    paste0("scale_",0:2),paste0("rot_",0:3))
  v<-c(0,0,2,0,0,0,0,rep(log(.2),3),1,0,0,0)
  con<-file(p,"wb")
  # Blank header lines are harmless and should not become property records.
  writeBin(charToRaw(paste0(paste(c("ply","format binary_little_endian 1.0",
    "", "element vertex 1",paste("property double",fields),"end_header"),
    collapse="\n"),"\n")),con)
  writeBin(v,con,size=8,endian="little");close(con)
  expect_equal(unname(aqt_habitat_read_ply(p,"scene")$points),matrix(c(0,0,2),1,3))
  expect_equal(aqt_habitat_read_gaussians(p,"scene")$alpha,.5)
  # Simulate a file truncated between initial size inspection and the
  # actual bulk read; keep byte-by-byte header reads real.
  short_read<-function(con,what,n=1L,...) {
    x<-base::readBin(con,what,n=n,...)
    if(identical(what,"raw") && n>1L && length(x)) x[-length(x)] else x
  }
  testthat::with_mocked_bindings({
    expect_error(aqt_habitat_read_ply(p,"scene"),"Truncated binary PLY")
    expect_error(aqt_habitat_read_gaussians(p,"scene"),"Truncated Gaussian binary payload")
  },.aqt_habitat_read_bin=short_read,.package="aquaTrajectories")
})

test_that("degenerate numerical scale and empty metric trajectories fail closed", {
  s<-rbind(c(0,0,0),c(1,0,0),c(0,1,0),c(0,0,1),
    c(1,2,3),c(-2,1,4),c(2,-1,2))
  # Finite cross-covariance but overflow in the squared source norm.
  expect_error(aqt_habitat_register(s*1e155,s,1:4,5:7,"s","t","m",1,1),
    "Nonpositive similarity scale")
  tr<-aqt_tracks(data.frame(session_id="s",camera_id="c",track_id="001",
    time_s=0,x=0,y=0,z=0,observed=TRUE),units="m",coordinate_system="tank")
  scene<-aqt_habitat_scene(matrix(c(0,0,0),1,3),"metric","m","surface_sample")
  empty<-tr[FALSE,,drop=FALSE]
  attr(empty,"aqt_dimension")<-3L
  expect_error(aqt_habitat_proximity(empty,scene,"metric",1,1),"Empty trajectory")
  skip_if_not_installed("RANN")
  # Simulate a corrupt return from the optional compiled search backend.
  testthat::with_mocked_bindings({
    expect_error(aqt_habitat_proximity(tr,scene,"metric",1,1,engine="kd_tree"),
      "Invalid indexed nearest-neighbour result")
  },nn2=function(...)list(nn.idx=matrix(0L,1,1),nn.dists=matrix(Inf,1,1)),
    .package="RANN")
})

test_that("invalid rendered extent and genuine signed-compositing overflow are rejected", {
  skip_if_not_installed("png")
  d<-tempfile();dir.create(d);on.exit(unlink(d,recursive=TRUE))
  writeLines("1 PINHOLE 9 9 8 8 4 4",file.path(d,"cameras.txt"))
  writeLines(c("1 1 0 0 0 0 0 0 1 a.png",""),file.path(d,"images.txt"))
  writeLines("1 0 0 2 0 0 0 0",file.path(d,"points3D.txt"))
  model<-aqt_habitat_read_colmap(d,"scene")
  out<-file.path(d,"out.png")
  make<-function(n=1L)structure(list(
    points=matrix(rep(c(0,0,2),n),n,3,byrow=TRUE),
    scales=matrix(.001,n,3),rotations=matrix(rep(c(1,0,0,0),n),n,4,byrow=TRUE),
    color=matrix(.5,n,3),alpha=rep(1,n),sh_degree=0L,dog=FALSE,
    frame_id="scene",ignored_properties=character()),class="aqt_habitat_gaussians")
  g<-make()
  bad<-model;bad$cameras[["1"]]$params[3L]<-Inf
  expect_error(aqt_habitat_render_gaussians(g,bad,"1",out),"Nonfinite projected extent")
  # A wide negative DoG lobe increases transmittance exponentially.
  # This is an actual finite-input arithmetic overflow, not a mock.
  g<-make(1200L);g$dog<-TRUE;g$dog_scale<-matrix(1,1200,3)
  g$dog_alpha<-rep(1,1200)
  expect_error(aqt_habitat_render_gaussians(g,model,"1",out),"Nonfinite signed transmittance")
  # Four finite positive zonal coefficients can overflow the SH sum.
  g<-make();g$sh_degree<-3L;g$sh<-array(0,c(1L,16L,3L))
  g$sh[1,c(1,3,7,13),1]<-1.7e308
  expect_error(aqt_habitat_render_gaussians(g,model,"1",out),"Nonfinite rendered image")
  expect_false(file.exists(out))
})

test_that("overlay and viewer reject truncated reads and corrupt encoded payloads", {
  skip_if_not_installed("png")
  d<-tempfile();dir.create(d);on.exit(unlink(d,recursive=TRUE))
  p<-file.path(d,"im.png");png::writePNG(matrix(.4,2,2),p)
  projection<-structure(list(image=list(width=2,height=2),
    positions=data.frame(session_id="s",time_s=0,in_frame=TRUE,u=0,v=0)),
    class="aqt_habitat_projection")
  out<-file.path(d,"out.svg")
  testthat::with_mocked_bindings({
    expect_error(aqt_habitat_overlay_svg(p,projection,out,0),"Incomplete PNG read")
  },.aqt_habitat_read_bin=function(con,what,n=1L,...) {
    x<-base::readBin(con,what,n=n,...)
    if(identical(what,"raw") && n>1L && length(x)) x[-length(x)] else x
  },.package="aquaTrajectories")
  testthat::with_mocked_bindings({
    expect_error(aqt_habitat_overlay_svg(p,projection,out,0),"Invalid PNG base64 encoding")
  },base64_enc=function(...) "!",.package="jsonlite")
  expect_false(file.exists(out))
  tr<-aqt_tracks(data.frame(session_id="s",camera_id="c",track_id="001",
    time_s=0,x=0,y=0,z=0,observed=TRUE),units="m",coordinate_system="tank")
  scene<-aqt_habitat_scene(matrix(c(0,0,0),1,3),"metric","m","surface_sample")
  html<-file.path(d,"out.html")
  # Valid JSON containing an HTML delimiter is still unsafe in a script tag.
  testthat::with_mocked_bindings({
    expect_error(aqt_habitat_view_html(scene,tr,"metric",html,1),"Invalid or unsafe viewer payload")
  },toJSON=function(...) '"<script>"',.package="jsonlite")
  expect_false(file.exists(html))
})
