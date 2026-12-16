# Bounded conventional 3DGS reference renderer. Not OceanXL CUDA/DoG parity.
#' Import conventional Gaussian parameters from a PLY scene
#' @export
aqt_habitat_read_gaussians <- function(path,frame_id,max_vertices=100000L,
                                      max_bytes=512*1024^2) {
  bytes<-.aqt_hb_file(path,max_bytes)
  frame_id<-.aqt_hb_string(frame_id,"frame_id")
  max_vertices<-.aqt_hb_number(max_vertices,"max_vertices",1,integer=TRUE)
  con<-file(path,"rb");on.exit(close(con))
  h<-.aqt_hb_ply_header(con)
  fields<-c("x","y","z","f_dc_0","f_dc_1","f_dc_2","opacity",
    paste0("scale_",0:2),paste0("rot_",0:3))
  ix<-match(fields,h$names)
  if(anyNA(ix)) .aqt_hb_stop("Conventional 3DGS properties are missing")
  if(h$n>max_vertices || h$n>.Machine$integer.max || length(h$names)>256L)
    .aqt_hb_stop("Gaussian import budget exceeded")
  n<-as.integer(h$n);m<-length(h$names);stride<-sum(h$sizes)
  if(h$format!="ascii" && as.double(n)*stride>bytes-h$header_bytes)
    .aqt_hb_stop("Truncated Gaussian PLY")
  offsets<-c(0L,cumsum(h$sizes))
  out<-matrix(NA_real_,n,length(fields),dimnames=list(NULL,fields))
  for(start in seq.int(1L,n,by=1024L)) {
    k<-min(1024L,n-start+1L);rows<-start:(start+k-1L)
    if(h$format=="ascii") {
      lines<-readLines(con,n=k,warn=FALSE)
      if(length(lines)!=k) .aqt_hb_stop("Truncated Gaussian ASCII payload")
      tok<-lapply(lines,.aqt_hb_tokens)
      if(any(lengths(tok)!=m)) .aqt_hb_stop("Malformed Gaussian vertex")
      val<-matrix(.aqt_hb_numeric(unlist(tok,use.names=FALSE),"Gaussian vertex"),
        k,m,byrow=TRUE)
      out[rows,]<-val[,ix,drop=FALSE]
    } else {
      raw<-readBin(con,"raw",n=k*stride)
      if(length(raw)!=k*stride) .aqt_hb_stop("Truncated Gaussian binary payload")
      raw<-matrix(raw,nrow=stride)
      endian<-if(h$format=="binary_little_endian")"little" else "big"
      for(j in seq_along(ix)) {
        i<-ix[j]
        out[rows,j]<-.aqt_hb_ply_decode(
          as.raw(raw[(offsets[i]+1L):offsets[i+1L],,drop=FALSE]),
          h$types[i],h$sizes[i],endian)
      }
    }
  }
  if(any(!is.finite(out))) .aqt_hb_stop("Nonfinite Gaussian parameter")
  scales<-exp(out[,paste0("scale_",0:2),drop=FALSE])
  if(any(!is.finite(scales)|scales<=0)) .aqt_hb_stop("Invalid activated Gaussian scales")
  q<-out[,paste0("rot_",0:3),drop=FALSE]
  norm<-sqrt(rowSums(q*q))
  if(any(!is.finite(norm)|norm<=0)) .aqt_hb_stop("Invalid Gaussian quaternion")
  color<-0.5+0.28209479177387814*out[,paste0("f_dc_",0:2),drop=FALSE]
  color[]<-pmax(0,pmin(1,color))
  structure(list(points=out[,1:3,drop=FALSE],scales=scales,
    rotations=q/norm,alpha=unname(stats::plogis(out[,"opacity"])),
    color=color,
    frame_id=frame_id,source_sha256=.aqt_hb_sha(path),
    ignored_properties=setdiff(h$names,fields),
    approximation="conventional Gaussian components, spherical-harmonic DC colour only; no DoG",
    physical_validation=FALSE),class="aqt_habitat_gaussians")
}

#' Render a bounded CPU reference image of conventional Gaussian components
#' @export
aqt_habitat_render_gaussians <- function(gaussians,model,image_id,
    output_path,background=c(0,0,0),max_pixels=1000000L,max_work=50000000,
    sigma_cutoff=3,near=1e-6) {
  if(!inherits(gaussians,"aqt_habitat_gaussians") ||
     !inherits(model,"aqt_habitat_colmap") ||
     !identical(gaussians$frame_id,model$frame_id))
    .aqt_hb_stop("Gaussian and COLMAP frames must match")
  image_id<-.aqt_hb_string(image_id,"image_id")
  im<-model$images[[image_id]]
  if(is.null(im)) .aqt_hb_stop("Unknown COLMAP image ID")
  cam<-model$cameras[[im$camera_id]]
  if(!cam$model %in% c("PINHOLE","SIMPLE_PINHOLE"))
    .aqt_hb_stop("Reference renderer requires undistorted pinhole camera")
  k<-if(cam$model=="PINHOLE")cam$params else cam$params[c(1L,1L,2L,3L)]
  w<-cam$width;h<-cam$height
  max_pixels<-.aqt_hb_number(max_pixels,"max_pixels",1,integer=TRUE)
  max_work<-.aqt_hb_number(max_work,"max_work",1,integer=TRUE)
  sigma_cutoff<-.aqt_hb_number(sigma_cutoff,"sigma_cutoff",0,strict=TRUE)
  near<-.aqt_hb_number(near,"near",0,strict=TRUE)
  if(w*h>max_pixels || w>.Machine$integer.max || h>.Machine$integer.max ||
     sigma_cutoff>8) .aqt_hb_stop("Renderer pixel or cutoff budget exceeded")
  if(!is.numeric(background)||length(background)!=3L ||
     any(!is.finite(background)|background<0|background>1))
    .aqt_hb_stop("Invalid RGB background")
  .aqt_hb_string(output_path,"output_path")
  if(file.exists(output_path)) .aqt_hb_stop("Refusing to overwrite render")
  if(!requireNamespace("png",quietly=TRUE)) .aqt_hb_stop("Optional png required")
  p<-.aqt_hb_xyz(gaussians$points)
  n<-nrow(p)
  shape<-function(x,nc) is.matrix(x)&&is.numeric(x)&&
    identical(dim(x),c(n,as.integer(nc)))&&all(is.finite(x))
  if(!shape(gaussians$scales,3L)||any(gaussians$scales<=0)||
     !shape(gaussians$rotations,4L)||!shape(gaussians$color,3L)||
     any(gaussians$color<0|gaussians$color>1)||
     !is.numeric(gaussians$alpha)||length(gaussians$alpha)!=n||
     any(!is.finite(gaussians$alpha)|gaussians$alpha<0|gaussians$alpha>1))
    .aqt_hb_stop("Invalid Gaussian arrays")
  xyz<-sweep(p%*%t(im$R_w2c),2L,im$t_w2c,"+")
  if(any(!is.finite(xyz))) .aqt_hb_stop("Nonfinite camera coordinates")
  # Near-to-far centre-depth ordering, no full per-pixel ray ordering.
  order_idx<-order(xyz[,3L],seq_len(n))
  image<-array(0,c(as.integer(h),as.integer(w),3L))
  trans<-matrix(1,h,w)
  work<-0;rendered<-0L;behind<-0L;offscreen<-0L
  for(i in order_idx) {
    z<-xyz[i,3L]
    if(z<=near) {behind<-behind+1L;next}
    x<-xyz[i,1L];y<-xyz[i,2L]
    u<-k[1L]*x/z+k[3L];v<-k[2L]*y/z+k[4L]
    R<-.aqt_hb_qmat(gaussians$rotations[i,])
    C<-R%*%diag(gaussians$scales[i,]^2,3L)%*%t(R)
    C<-im$R_w2c%*%C%*%t(im$R_w2c)
    J<-matrix(c(k[1L]/z,0,-k[1L]*x/z^2,0,k[2L]/z,-k[2L]*y/z^2),
      2L,3L,byrow=TRUE)
    # A declared pixel covariance floor keeps very small splats nonsingular.
    V<-J%*%C%*%t(J)+diag(.3,2L)
    if(any(!is.finite(V))||any(diag(V)<=0)) .aqt_hb_stop("Invalid projected covariance")
    radius<-sigma_cutoff*sqrt(diag(V))
    lo<-pmax(c(0,0),ceiling(c(u,v)-radius))
    hi<-pmin(c(w-1,h-1),floor(c(u,v)+radius))
    if(any(!is.finite(c(lo,hi)))) .aqt_hb_stop("Nonfinite projected extent")
    if(any(lo>hi)) {offscreen<-offscreen+1L;next}
    xs<-seq.int(lo[1L],hi[1L]);ys<-seq.int(lo[2L],hi[2L])
    work<-work+length(xs)*length(ys)
    if(work>max_work) .aqt_hb_stop("Renderer work budget exceeded")
    inv<-solve(V)
    # COLMAP pixel coordinates, zero-based; no half-pixel translation.
    dx<-rep(xs-u,each=length(ys));dy<-rep(ys-v,length(xs))
    q<-inv[1,1]*dx^2+2*inv[1,2]*dx*dy+inv[2,2]*dy^2
    a<-matrix(ifelse(q<=sigma_cutoff^2,pmin(.99,gaussians$alpha[i]*exp(-q/2)),0),
      length(ys),length(xs))
    yy<-ys+1L;xx<-xs+1L
    T<-trans[yy,xx,drop=FALSE];weight<-T*a
    for(ch in seq_len(3L))
      image[yy,xx,ch]<-image[yy,xx,ch]+weight*gaussians$color[i,ch]
    trans[yy,xx]<-T*(1-a)
    rendered<-rendered+1L
  }
  for(ch in seq_len(3L)) image[,,ch]<-image[,,ch]+trans*background[ch]
  png::writePNG(image,output_path)
  invisible(list(path=output_path,sha256=.aqt_hb_sha(output_path),
    width=w,height=h,n_input=n,n_rendered=rendered,n_behind=behind,n_offscreen=offscreen,
    pixel_work=work,model="CPU DC-only Gaussian reference preview",
    pixel_covariance_floor=.3,alpha_cap=.99,sigma_cutoff=sigma_cutoff,
    ignored_properties=gaussians$ignored_properties,
    oceanxl_renderer_parity=FALSE,physical_validation=FALSE))
}
