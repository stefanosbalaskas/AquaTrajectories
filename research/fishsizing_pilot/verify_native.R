suppressPackageStartupMessages(library(aquaTrajectories))
a<-commandArgs(trailingOnly=TRUE);stopifnot(length(a)==2L)
d<-read.csv(file.path(a[1],"matches.csv"))
P<-jsonlite::read_json(file.path(a[1],"projections.json"),simplifyVector=TRUE)
# read_json can simplify equally shaped JSON arrays to a 2 x 3 x 4 array.
P1<-matrix(P[1,,],3,4);P2<-matrix(P[2,,],3,4)
r<-aqt_triangulate_pairs(as.matrix(d[,c("u1","v1")]),as.matrix(d[,c("u2","v2")]),P1,P2)
stopifnot(all(r$valid),all(r$z>0))
err<-max(abs(as.matrix(r[,c("x","y","z")])-as.matrix(d[,c("x","y","z")])))
stopifnot(err<1e-8)
stats<-lapply(split(seq_len(nrow(r)),d$frame),function(i) {
  p<-as.matrix(r[i,c("x","y","z")]);center<-scale(p,center=TRUE,scale=FALSE)
  v<-svd(center,nu=0,nv=1)$v
  as.numeric(diff(quantile(center%*%v,c(.01,.99)))*100)
})
j<-jsonlite::read_json(file.path(a[2],"pilot.json"),simplifyVector=FALSE)
for(x in j$frame_results)if(x$status=="accepted")stopifnot(abs(stats[[as.character(x$planned_left_ordinal)]]-x$extent_cm)<1e-7)
jsonlite::write_json(list(matched_points=nrow(d),coordinate_comparisons=3*nrow(d),
  max_absolute_difference_m=err,extent_comparisons=length(stats),
  physical_validation=FALSE),file.path(a[2],"native-parity.json"),auto_unbox=TRUE,pretty=TRUE)
cat("AQT_FISHSIZING_NATIVE_DLT_PARITY_PASS\n")
