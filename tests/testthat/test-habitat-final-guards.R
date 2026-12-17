# Explicitly distinguish real fixture tests from injected dependency/I/O faults.
# No production catalogue or validation limits are changed by these tests.
test_that("archive gate validates real ZIP inventories against fixture-specific checksums", {
  fixtures<-c(
    valid="UEsDBBQAAAAAAFZTkF3uQOUFBwAAAAcAAAAJAAAAc2NlbmUudHh0Zml4dHVyZVBLAQIUAxQAAAAAAFZTkF3uQOUFBwAAAAcAAAAJAAAAAAAAAAAAAACAAQAAAABzY2VuZS50eHRQSwUGAAAAAAEAAQA3AAAALgAAAAAA",
    unsafe="UEsDBBQAAAAAAFZTkF3uQOUFBwAAAAcAAAANAAAALi4vZXNjYXBlLnR4dGZpeHR1cmVQSwECFAMUAAAAAABWU5Bd7kDlBQcAAAAHAAAADQAAAAAAAAAAAAAAgAEAAAAALi4vZXNjYXBlLnR4dFBLBQYAAAAAAQABADsAAAAyAAAAAAA=",
    duplicate="UEsDBBQAAAAAAFZTkF3uQOUFBwAAAAcAAAAIAAAAc2FtZS50eHRmaXh0dXJlUEsDBBQAAAAAAFZTkF3uQOUFBwAAAAcAAAAIAAAAc2FtZS50eHRmaXh0dXJlUEsBAhQDFAAAAAAAVlOQXe5A5QUHAAAABwAAAAgAAAAAAAAAAAAAAIABAAAAAHNhbWUudHh0UEsBAhQDFAAAAAAAVlOQXe5A5QUHAAAABwAAAAgAAAAAAAAAAAAAAIABLQAAAHNhbWUudHh0UEsFBgAAAAACAAIAbAAAAFoAAAAAAA==")
  p<-tempfile(fileext=".zip");on.exit(unlink(p))
  for(kind in names(fixtures)) {
    writeBin(jsonlite::base64_dec(fixtures[[kind]]),p)
    before<-digest::digest(file=p,algo="sha256")
    md5<-unname(tools::md5sum(p))
    # Catalogue injection is confined to this test. Hashing and unzip are real.
    testthat::with_mocked_bindings({
      if(kind=="valid") {
        result<-aqt_habitat_archive_audit(p,"Abyssal")
        expect_identical(result$inventory$Name,"scene.txt")
        expect_identical(result$sha256,before)
        expect_false(result$extracted)
      } else {
        expect_error(aqt_habitat_archive_audit(p,"Abyssal"),
          if(kind=="unsafe") "Unsafe" else "Duplicate")
      }
    },aqt_habitat_dataset_catalog=function()data.frame(dataset="Abyssal",md5=md5),
      .package="aquaTrajectories")
    expect_identical(digest::digest(file=p,algo="sha256"),before)
  }
})

test_that("Gaussian renderer rejects incomplete optional fields and malformed state", {
  skip_if_not_installed("png")
  d<-tempfile();dir.create(d);on.exit(unlink(d,recursive=TRUE))
  writeLines("1 PINHOLE 9 9 8 8 4 4",file.path(d,"cameras.txt"))
  writeLines(c("1 1 0 0 0 0 0 0 1 a.png",""),file.path(d,"images.txt"))
  writeLines("1 0 0 2 0 0 0 0",file.path(d,"points3D.txt"))
  model<-aqt_habitat_read_colmap(d,"scene")
  fields<-c("x","y","z","f_dc_0","f_dc_1","f_dc_2","opacity",
    paste0("scale_",0:2),paste0("rot_",0:3),
    paste0("f_rest_",0:8),"dog_opacity",paste0("dog_scale_",0:2))
  v<-c(0,0,2,0,0,0,0,rep(log(.2),3),1,0,0,0,rep(0,9),0,rep(0,3))
  p<-file.path(d,"g.ply");out<-file.path(d,"bad.png")
  put<-function(fields,v)writeLines(c("ply","format ascii 1.0","element vertex 1",
    paste("property double",fields),"end_header",
    paste(format(v,digits=17,scientific=TRUE,trim=TRUE),collapse=" ")),p)
  put(fields,v)
  expect_error(aqt_habitat_read_gaussians(p,"scene",sh_degree=2),"SH fields")
  g<-aqt_habitat_read_gaussians(p,"scene",sh_degree=1,dog=TRUE)
  bad<-g;bad$sh_degree<-4
  expect_error(aqt_habitat_render_gaussians(bad,model,"1",out),"three")
  bad<-g;bad$sh<-array(0,c(1,1,3))
  expect_error(aqt_habitat_render_gaussians(bad,model,"1",out),"SH coefficient")
  bad<-g;bad$dog_alpha<-1
  expect_error(aqt_habitat_render_gaussians(bad,model,"1",out),"DoG arrays")
  bad<-g;bad$dog_scale[1,1]<-1e200
  expect_error(aqt_habitat_render_gaussians(bad,model,"1",out),"DoG covariance")
  bad<-g;bad$points[1,1]<-1e308
  badmodel<-model;badmodel$images[["1"]]$t_w2c[1]<-1e308
  expect_error(aqt_habitat_render_gaussians(bad,badmodel,"1",out),"Nonfinite camera")
  put(fields,replace(v,match("dog_scale_0",fields),1000))
  expect_error(aqt_habitat_read_gaussians(p,"scene",dog=TRUE),"DoG scales")
  old<-aqt_habitat_read_gaussians(p,"scene")
  old$sh_degree<-NULL
  expect_invisible(aqt_habitat_render_gaussians(old,model,"1",file.path(d,"legacy.png")))
  testthat::with_mocked_bindings({
    expect_error(aqt_habitat_render_gaussians(g,model,"1",out),"Optional png")
  },requireNamespace=function(package,...) {
    if(package=="png") FALSE else base::requireNamespace(package,...)
  },.package="aquaTrajectories")
  expect_false(file.exists(out))
})

test_that("proximity refuses overflow and absent optional search backend", {
  p<-matrix(c(0,0,0),1,3)
  tr<-aqt_tracks(data.frame(session_id="s",camera_id="c",track_id="001",
    time_s=0,x=0,y=0,z=0,observed=TRUE),units="m",coordinate_system="tank")
  scene<-aqt_habitat_scene(p,"mframe","m","surface_sample")
  bad<-aqt_habitat_scene(matrix(c(1e200,0,0),1,3),"mframe","m","surface_sample")
  expect_error(aqt_habitat_proximity(tr,bad,"mframe",1,1),"Nonfinite squared")
  testthat::with_mocked_bindings({
    expect_error(aqt_habitat_proximity(tr,scene,"mframe",1,1,engine="kd_tree"),"Optional RANN")
  },requireNamespace=function(package,...) {
    if(package=="RANN") FALSE else base::requireNamespace(package,...)
  },.package="aquaTrajectories")
  s<-rbind(c(0,0,0),c(1,0,0),c(0,1,0),c(0,0,1),
    c(1,2,3),c(-2,1,4),c(2,-1,2))
  b<-s;b[7,1]<-1e200
  expect_error(aqt_habitat_register(s,b,1:4,5:7,"s","t","m",1,1),
    "Nonfinite registration residual")
})

test_that("overlay budget and missing optional image backend are enforced", {
  skip_if_not_installed("png")
  d<-tempfile();dir.create(d);on.exit(unlink(d,recursive=TRUE))
  p<-file.path(d,"image.png");png::writePNG(matrix(.4,2,2),p)
  projection<-structure(list(image=list(width=2,height=2),
    positions=data.frame(session_id="s",time_s=rep(0,10001L),
      in_frame=TRUE,u=0,v=0)),class="aqt_habitat_projection")
  out<-file.path(d,"out.svg")
  expect_error(aqt_habitat_overlay_svg(p,projection,out,0),"point budget")
  testthat::with_mocked_bindings({
    expect_error(aqt_habitat_overlay_svg(p,projection,out,0),"Optional png")
  },requireNamespace=function(package,...) {
    if(package=="png") FALSE else base::requireNamespace(package,...)
  },.package="aquaTrajectories")
  expect_false(file.exists(out))
})
