# Binary fixtures and reference-render geometry with independent known answers.
test_that("binary Gaussian import preserves parameter activation and rejects corruption", {
  p<-tempfile(fileext=".ply");on.exit(unlink(p))
  fields<-c("x","y","z","f_dc_0","f_dc_1","f_dc_2","opacity",
    paste0("scale_",0:2),paste0("rot_",0:3),"dog_opacity","f_rest_0")
  v<-c(1,2,3,0,.2,-.2,log(3),log(c(.1,.2,.3)),2,0,0,0,0,.1)
  header<-function(fmt,fields,n=1L)
    c("ply",paste("format",fmt,"1.0"),paste("element vertex",n),
      paste("property double",fields),"end_header")
  put<-function(v,endian="little") {
    con<-file(p,"wb");on.exit(close(con))
    fmt<-if(endian=="little")"binary_little_endian" else "binary_big_endian"
    writeBin(charToRaw(paste0(paste(header(fmt,fields),collapse="\n"),"\n")),con)
    writeBin(as.numeric(v),con,size=8,endian=endian)
  }
  for(endian in c("little","big")) {
    put(v,endian)
    g<-aqt_habitat_read_gaussians(p,"s")
    expect_equal(unname(g$points),matrix(c(1,2,3),1,3))
    expect_equal(unname(g$scales),matrix(c(.1,.2,.3),1,3))
    expect_equal(unname(g$rotations),matrix(c(1,0,0,0),1,4))
    expect_equal(g$alpha,.75)
    expect_equal(g$ignored_properties,c("dog_opacity","f_rest_0"))
    expect_false(g$physical_validation)
  }
  put(v[-length(v)])
  expect_error(aqt_habitat_read_gaussians(p,"s"),"Truncated Gaussian")
  put(replace(v,1,NaN))
  expect_error(aqt_habitat_read_gaussians(p,"s"),"Nonfinite")
  put(replace(v,8,1000))
  expect_error(aqt_habitat_read_gaussians(p,"s"),"scales")
  put(replace(v,11:14,0))
  expect_error(aqt_habitat_read_gaussians(p,"s"),"quaternion")
  writeLines(header("ascii",fields[-4]),p)
  expect_error(aqt_habitat_read_gaussians(p,"s"),"properties")
  writeLines(header("ascii",fields),p)
  expect_error(aqt_habitat_read_gaussians(p,"s"),"Truncated Gaussian ASCII")
  writeLines(c(header("ascii",fields),"1 2"),p)
  expect_error(aqt_habitat_read_gaussians(p,"s"),"Malformed Gaussian vertex")
})

test_that("anisotropic image covariance rotates correctly and clips off-screen centres", {
  skip_if_not_installed("png")
  d<-tempfile();dir.create(d);on.exit(unlink(d,recursive=TRUE))
  writeLines("1 SIMPLE_PINHOLE 21 21 10 10 10",file.path(d,"cameras.txt"))
  writeLines(c("1 1 0 0 0 0 0 0 1 a.png",""),file.path(d,"images.txt"))
  writeLines("1 0 0 2 0 0 0 0",file.path(d,"points3D.txt"))
  model<-aqt_habitat_read_colmap(d,"scene")
  p<-file.path(d,"g.ply")
  fields<-c("x","y","z","f_dc_0","f_dc_1","f_dc_2","opacity",
    paste0("scale_",0:2),paste0("rot_",0:3))
  row<-function(xyz,q) paste(format(c(xyz,0,0,0,0,log(c(.6,.15,.1)),q),
    digits=17,scientific=TRUE,trim=TRUE),collapse=" ")
  writeLines(c("ply","format ascii 1.0","element vertex 3",paste("property double",fields),
    "end_header",row(c(0,0,2),c(1,0,0,0)),row(c(100,0,2),c(1,0,0,0)),
    row(c(0,0,-2),c(1,0,0,0))),p)
  g<-aqt_habitat_read_gaussians(p,"scene")
  r<-aqt_habitat_render_gaussians(g,model,"1",file.path(d,"a.png"))
  im<-png::readPNG(r$path)
  expect_equal(r$n_rendered,1L);expect_equal(r$n_behind,1L);expect_equal(r$n_offscreen,1L)
  # Analytical projected variances, before 8-bit PNG quantization.
  expect_equal(im[11,13,1],.25*exp(-4/(2*(9+.3))),tolerance=.005)
  expect_equal(im[13,11,1],.25*exp(-4/(2*(.5625+.3))),tolerance=.005)
  g$rotations[1,]<-c(sqrt(.5),0,0,sqrt(.5))
  r2<-aqt_habitat_render_gaussians(g,model,"1",file.path(d,"b.png"))
  im2<-png::readPNG(r2$path)
  expect_equal(im2[13,11,1],im[11,13,1],tolerance=.005)
  expect_equal(im2[11,13,1],im[13,11,1],tolerance=.005)
  out<-file.path(d,"bad.png")
  expect_error(aqt_habitat_render_gaussians(g,model,"missing",out),"Unknown")
  expect_error(aqt_habitat_render_gaussians(g,model,"1",out,max_pixels=1),"budget")
  expect_error(aqt_habitat_render_gaussians(g,model,"1",out,background=c(0,2,0)),"background")
  bad<-g;bad$frame_id<-"wrong"
  expect_error(aqt_habitat_render_gaussians(bad,model,"1",out),"frames")
  bad<-g;bad$alpha[1]<-2
  expect_error(aqt_habitat_render_gaussians(bad,model,"1",out),"arrays")
  bad<-g;bad$scales[1,1]<-1e200
  expect_error(aqt_habitat_render_gaussians(bad,model,"1",out),"covariance")
  badmodel<-model;badmodel$cameras[["1"]]$model<-"RADIAL"
  expect_error(aqt_habitat_render_gaussians(g,badmodel,"1",out),"undistorted")
  expect_false(file.exists(out))
})
