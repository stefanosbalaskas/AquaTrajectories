test_that("native CPU Gaussian preview matches analytical alpha compositing", {
  skip_if_not_installed("png")
  d<-tempfile();dir.create(d);on.exit(unlink(d,recursive=TRUE))
  writeLines("1 PINHOLE 9 9 8 8 4 4",file.path(d,"cameras.txt"))
  writeLines(c("1 1 0 0 0 0 0 0 1 a.png",""),file.path(d,"images.txt"))
  writeLines("1 0 0 2 0 0 0 0",file.path(d,"points3D.txt"))
  model<-aqt_habitat_read_colmap(d,"scene")
  p<-file.path(d,"g.ply");hdr<-c("ply","format ascii 1.0","element vertex 2",
    paste("property float",c("x","y","z","f_dc_0","f_dc_1","f_dc_2","opacity",
      paste0("scale_",0:2),paste0("rot_",0:3))),"end_header")
  dc<-0.5/0.28209479177387814
  row<-function(z,c)paste(format(c(0,0,z,c,0,rep(log(.2),3),1,0,0,0),
    digits=17,scientific=TRUE,trim=TRUE),collapse=" ")
  writeLines(c(hdr,row(2,c(dc,-dc,-dc)),row(3,c(-dc,-dc,dc))),p)
  g<-aqt_habitat_read_gaussians(p,"scene")
  expect_equal(g$alpha,c(.5,.5))
  expect_equal(unname(g$color),rbind(c(1,0,0),c(0,0,1)),tolerance=1e-10)
  out<-file.path(d,"render.png")
  r<-aqt_habitat_render_gaussians(g,model,"1",out)
  img<-png::readPNG(out)
  expect_equal(as.numeric(img[5,5,]),c(.5,0,.25),tolerance=.005)
  expect_equal(r$n_rendered,2L)
  expect_false(r$oceanxl_renderer_parity)
  expect_error(aqt_habitat_render_gaussians(g,model,"1",out),"overwrite")
  expect_error(aqt_habitat_render_gaussians(g,model,"1",tempfile(),max_work=1),"work budget")
  expect_error(aqt_habitat_read_gaussians(p,"scene",max_vertices=1),"budget")
})
