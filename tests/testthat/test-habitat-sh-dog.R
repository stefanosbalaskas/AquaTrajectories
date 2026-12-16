test_that("optional SH basis and signed DoG agree with closed-form centre pixel", {
  skip_if_not_installed("png")
  d<-tempfile();dir.create(d);on.exit(unlink(d,recursive=TRUE))
  writeLines("1 PINHOLE 9 9 8 8 4 4",file.path(d,"cameras.txt"))
  writeLines(c("1 1 0 0 0 0 0 0 1 a.png",""),file.path(d,"images.txt"))
  writeLines("1 0 0 2 0 0 0 0",file.path(d,"points3D.txt"))
  model<-aqt_habitat_read_colmap(d,"scene")
  fields<-c("x","y","z","f_dc_0","f_dc_1","f_dc_2","opacity",
    paste0("scale_",0:2),paste0("rot_",0:3),paste0("f_rest_",0:44),
    "dog_opacity",paste0("dog_scale_",0:2))
  v<-c(0,0,2,0,0,0,0,rep(log(.2),3),1,0,0,0,rep(0,45),0,rep(log(2),3))
  v[match("f_rest_1",fields)]<-.2
  v[match("f_rest_5",fields)]<-.1
  v[match("f_rest_11",fields)]<-.05
  p<-file.path(d,"g.ply")
  writeLines(c("ply","format ascii 1.0","element vertex 1",
    paste("property double",fields),"end_header",
    paste(format(v,digits=17,scientific=TRUE,trim=TRUE),collapse=" ")),p)
  g<-aqt_habitat_read_gaussians(p,"scene",sh_degree=3,dog=TRUE)
  expect_equal(g$dog_alpha,.25)
  expect_equal(unname(g$dog_scale),matrix(rep(.4,3),1,3))
  expect_equal(dim(g$sh),c(1L,16L,3L))
  r<-aqt_habitat_render_gaussians(g,model,"1",file.path(d,"a.png"))
  im<-png::readPNG(r$path)
  # At +z, the m=0 terms are ordinary normalized Legendre values.
  expected<-.25*(.5+.2*sqrt(3/(4*pi))+.1*sqrt(5/(4*pi))+.05*sqrt(7/(4*pi)))
  expect_lt(abs(im[5,5,1]-expected),1/255+1e-8)
  expect_lt(abs(im[5,5,2]-.125),1/255+1e-8)
  expect_true(r$signed_dog)
  expect_false(r$oceanxl_renderer_parity)
  expect_error(aqt_habitat_read_gaussians(p,"scene",sh_degree=4),"three")
  expect_error(aqt_habitat_read_gaussians(p,"scene",dog=NA),"logical")
})
