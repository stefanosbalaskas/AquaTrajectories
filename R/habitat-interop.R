# Underwater scene interoperability; no empirical calibration is implied.
.aqt_hb_stop <- function(...) stop(..., call.=FALSE)
.aqt_hb_string <- function(x, label) {
  if (!is.character(x) || length(x)!=1L || is.na(x) || !nzchar(trimws(x)))
    .aqt_hb_stop(label, " must be a nonempty string")
  x
}
.aqt_hb_number <- function(x,label,lower=0,integer=FALSE,strict=FALSE) {
  if (!is.numeric(x) || length(x)!=1L || !is.finite(x) ||
      (if(strict) x<=lower else x<lower) || (integer && x!=floor(x)))
    .aqt_hb_stop("Invalid ",label)
  as.double(x)
}
.aqt_hb_xyz <- function(x,label="points",allow_empty=FALSE) {
  if (is.data.frame(x) && all(c("x","y","z") %in% names(x)))
    x <- x[,c("x","y","z"),drop=FALSE]
  x <- as.matrix(x)
  if (!is.numeric(x) || ncol(x)!=3L || (!allow_empty && nrow(x)==0L) ||
      any(!is.finite(x))) .aqt_hb_stop(label," must be a finite n-by-3 XYZ matrix")
  storage.mode(x) <- "double"
  colnames(x) <- c("x","y","z")
  x
}
.aqt_hb_file <- function(path,max_bytes) {
  .aqt_hb_string(path,"path")
  max_bytes <- .aqt_hb_number(max_bytes,"max_bytes",0,strict=TRUE)
  info <- file.info(path)
  if (is.na(info$size) || isTRUE(info$isdir) || info$size<=0 ||
      info$size>max_bytes)
    .aqt_hb_stop("Missing, empty or oversized source file: ",path)
  invisible(info$size)
}
.aqt_hb_sha <- function(path) digest::digest(file=path,algo="sha256")

#' Published OceanXL dataset catalogue
#' @export
aqt_habitat_dataset_catalog <- function() {
  data.frame(
    dataset=c(rep("Abyssal",2L),rep("OceanXplore",3L)),
    scene=c("ISRO","KWAJ","Komodo","Amirantes1","Amirantes2"),
    doi=c(rep("10.5281/zenodo.21824088",2L),rep("10.5281/zenodo.22960167",3L)),
    archive=c(rep("Abyssal.zip",2L),rep("OceanXplore.zip",3L)),
    md5=c(rep("b265eb763ca043f66b7fa226e0bc2a7d",2L),
          rep("7c7d173f032fa03859a1156e7e241314",3L)),
    license="CC BY 4.0", stringsAsFactors=FALSE)
}

#' Audit a locally downloaded OceanXL archive
#' @export
aqt_habitat_archive_audit <- function(path,dataset) {
  dataset <- match.arg(dataset,c("Abyssal","OceanXplore"))
  .aqt_hb_file(path,.Machine$double.xmax)
  catalogue <- aqt_habitat_dataset_catalog()
  expected <- unique(catalogue$md5[catalogue$dataset==dataset])
  md5 <- unname(tools::md5sum(path))
  if (!identical(tolower(md5),expected))
    .aqt_hb_stop("Archive MD5 does not match the published dataset record")
  inventory <- utils::unzip(path,list=TRUE)
  if (!nrow(inventory) || anyNA(inventory$Name) ||
      any(grepl("(^[/\\\\]|^[A-Za-z]:|(^|[/\\\\])\\.\\.([/\\\\]|$))",
                inventory$Name,perl=TRUE)))
    .aqt_hb_stop("Unsafe or empty archive inventory")
  if (anyDuplicated(inventory$Name)) .aqt_hb_stop("Duplicate archive members")
  list(dataset=dataset,md5=md5,sha256=.aqt_hb_sha(path),
       inventory=inventory,extracted=FALSE,physical_validation=FALSE)
}

#' Construct an explicitly framed habitat point representation
#' @export
aqt_habitat_scene <- function(points,frame_id,units="arbitrary",
                              representation="unclassified") {
  p <- .aqt_hb_xyz(points)
  frame_id <- .aqt_hb_string(frame_id,"frame_id")
  units <- match.arg(units,c("arbitrary","m","cm"))
  representation <- match.arg(representation,
    c("unclassified","surface_sample","sparse_landmark","gaussian_center"))
  structure(list(points=p,frame_id=frame_id,units=units,
    representation=representation,metric_basis=if(units=="arbitrary")
      "unscaled" else "caller_declared",
    provenance=list(),physical_validation=FALSE),class="aqt_habitat_scene")
}
.aqt_hb_validate_scene <- function(scene) {
  if (!inherits(scene,"aqt_habitat_scene")) .aqt_hb_stop("Expected aqt_habitat_scene")
  .aqt_hb_xyz(scene$points)
  .aqt_hb_string(scene$frame_id,"scene frame")
  if (!scene$units %in% c("arbitrary","m","cm") ||
      !scene$representation %in% c("unclassified","surface_sample",
                                    "sparse_landmark","gaussian_center"))
    .aqt_hb_stop("Invalid scene metadata")
  invisible(TRUE)
}

.aqt_hb_tokens <- function(s) strsplit(trimws(s),"[[:space:]]+")[[1L]]
.aqt_hb_numeric <- function(x,label) {
  x <- suppressWarnings(as.numeric(x))
  if (any(!is.finite(x))) .aqt_hb_stop("Invalid numeric ",label)
  x
}
.aqt_hb_id <- function(x,label) {
  if (anyNA(x) || any(!grepl("^[0-9]+$",x)) || any(grepl("^0+$",x)))
    .aqt_hb_stop("Invalid ",label)
  x
}
.aqt_hb_qmat <- function(q) {
  norm <- sqrt(sum(q*q))
  if (!is.finite(norm) || abs(norm-1)>1e-5) .aqt_hb_stop("Invalid unit quaternion")
  q <- q/norm
  w<-q[1L]; x<-q[2L]; y<-q[3L]; z<-q[4L]
  matrix(c(1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w),
           2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w),
           2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)),3L,3L,byrow=TRUE)
}

#' Import a COLMAP text reconstruction with explicit scene frame
#' @export
aqt_habitat_read_colmap <- function(directory,frame_id,max_points=2000000L,
                                     max_bytes=512*1024^2) {
  .aqt_hb_string(directory,"directory")
  .aqt_hb_string(frame_id,"frame_id")
  max_points <- .aqt_hb_number(max_points,"max_points",1,integer=TRUE)
  paths <- file.path(directory,c("cameras.txt","images.txt","points3D.txt"))
  for (p in paths) .aqt_hb_file(p,max_bytes)
  clean <- function(p,blank=FALSE) {
    z <- readLines(p,warn=FALSE)
    z <- z[!grepl("^\\s*#",z,perl=TRUE)]
    if(!blank) z <- z[nzchar(trimws(z))]
    z
  }
  cams <- lapply(clean(paths[1L]),function(line) {
    tok <- .aqt_hb_tokens(line)
    if(length(tok)<5L) .aqt_hb_stop("Malformed COLMAP camera")
    id <- .aqt_hb_id(tok[1L],"camera ID")
    wh <- .aqt_hb_numeric(tok[3:4],"image dimensions")
    p <- .aqt_hb_numeric(tok[-(1:4)],"camera parameters")
    if(any(wh<1 | wh!=floor(wh))) .aqt_hb_stop("Invalid image dimensions")
    expected <- c(SIMPLE_PINHOLE=3L,PINHOLE=4L,SIMPLE_RADIAL=4L,
      RADIAL=5L,OPENCV=8L,OPENCV_FISHEYE=8L,FULL_OPENCV=12L,FOV=5L,
      SIMPLE_RADIAL_FISHEYE=4L,RADIAL_FISHEYE=5L,THIN_PRISM_FISHEYE=12L)
    if(tok[2L] %in% names(expected) && length(p)!=expected[[tok[2L]]])
      .aqt_hb_stop("Incorrect camera parameter count")
    if(p[1L]<=0 || (tok[2L] %in% c("PINHOLE","OPENCV","FULL_OPENCV",
      "OPENCV_FISHEYE","FOV","THIN_PRISM_FISHEYE") && p[2L]<=0))
      .aqt_hb_stop("Nonpositive focal length")
    list(id=id,model=tok[2L],width=wh[1L],height=wh[2L],params=p)
  })
  if(!length(cams)) .aqt_hb_stop("No COLMAP cameras")
  names(cams) <- vapply(cams,function(x)x$id,"")
  if(anyDuplicated(names(cams))) .aqt_hb_stop("Duplicate camera IDs")
  lines <- clean(paths[2L],TRUE)
  images <- list(); i<-1L
  while(i<=length(lines)) {
    if(!nzchar(trimws(lines[i]))) {i<-i+1L;next}
    tok <- .aqt_hb_tokens(lines[i])
    if(length(tok)<10L || i==length(lines)) .aqt_hb_stop("Malformed image record or missing observation row")
    id <- .aqt_hb_id(tok[1L],"image ID")
    if(id %in% names(images)) .aqt_hb_stop("Duplicate image ID")
    camera <- .aqt_hb_id(tok[9L],"image camera ID")
    if(!camera %in% names(cams)) .aqt_hb_stop("Image refers to an unknown camera")
    R <- .aqt_hb_qmat(.aqt_hb_numeric(tok[2:5],"quaternion"))
    tr <- .aqt_hb_numeric(tok[6:8],"translation")
    obs <- trimws(lines[i+1L])
    n_obs <- 0L
    if(nzchar(obs)) {
      o <- .aqt_hb_tokens(obs)
      if(length(o)%%3L!=0L) .aqt_hb_stop("Malformed COLMAP observation triples")
      k <- seq.int(1L,length(o),by=3L)
      .aqt_hb_numeric(o[c(k,k+1L)],"2D observations")
      if(any(!grepl("^(-1|[0-9]+)$",o[k+2L])))
        .aqt_hb_stop("Invalid observation point IDs")
      n_obs <- length(k)
    }
    images[[id]] <- list(id=id,camera_id=camera,name=paste(tok[10:length(tok)],collapse=" "),
      R_w2c=R,t_w2c=tr,center=as.vector(-t(R)%*%tr),n_observations=n_obs)
    i <- i+2L
  }
  if(!length(images)) .aqt_hb_stop("No COLMAP images")
  pt <- clean(paths[3L])
  if(!length(pt) || length(pt)>max_points) .aqt_hb_stop("Empty or over-budget COLMAP points")
  rows <- lapply(pt,function(line) {
    tok <- .aqt_hb_tokens(line)
    if(length(tok)<8L || (length(tok)-8L)%%2L!=0L)
      .aqt_hb_stop("Malformed COLMAP 3D point")
    id <- .aqt_hb_id(tok[1L],"point ID")
    v <- .aqt_hb_numeric(tok[2:8],"3D point")
    if(any(v[4:6]<0 | v[4:6]>255 | v[4:6]!=floor(v[4:6])) || v[7L]<0)
      .aqt_hb_stop("Invalid point colour or reprojection error")
    if(length(tok)>8L) {
      k <- seq.int(9L,length(tok),by=2L)
      if(any(!grepl("^[0-9]+$",tok[k+1L])) ||
          any(!tok[k] %in% names(images))) .aqt_hb_stop("Invalid point track reference")
    }
    list(id=id,v=v)
  })
  point_id <- vapply(rows,function(x)x$id,"")
  if(anyDuplicated(point_id)) .aqt_hb_stop("Duplicate point IDs")
  v <- do.call(rbind,lapply(rows,function(x)x$v))
  scene <- aqt_habitat_scene(v[,1:3,drop=FALSE],frame_id,"arbitrary","sparse_landmark")
  scene$provenance <- list(format="COLMAP text",sha256=stats::setNames(
    vapply(paths,.aqt_hb_sha,""),basename(paths)))
  structure(list(cameras=cams,images=images,scene=scene,
    points=data.frame(point_id=point_id,x=v[,1L],y=v[,2L],z=v[,3L],
      red=v[,4L],green=v[,5L],blue=v[,6L],reprojection_error_px=v[,7L]),
    frame_id=frame_id,physical_validation=FALSE),class="aqt_habitat_colmap")
}

# Read a bounded PLY header without read-ahead into binary vertices.
.aqt_hb_ply_header <- function(con) {
  lines <- character(); total<-0L; bytes<-raw()
  repeat {
    b <- .aqt_habitat_read_bin(con,"raw",1L);total<-total+1L
    if(!length(b) || total>65536L) .aqt_hb_stop("Incomplete or oversized PLY header")
    if(b==as.raw(10L)) {
      line <- sub("\\r$","",rawToChar(bytes))
      lines <- c(lines,line);bytes<-raw()
      if(identical(line,"end_header")) break
    } else bytes<-c(bytes,b)
  }
  if(!identical(lines[1L],"ply")) .aqt_hb_stop("Not a PLY file")
  if(length(lines)<4L) .aqt_hb_stop("Incomplete PLY header")
  fmt <- .aqt_hb_tokens(lines[2L])
  if(length(fmt)!=3L || fmt[1L]!="format" || fmt[3L]!="1.0" ||
      !fmt[2L] %in% c("ascii","binary_little_endian","binary_big_endian"))
    .aqt_hb_stop("Unsupported PLY format")
  element <- ""; props <- list(); n<-NULL; seen<-FALSE
  for(line in lines[-c(1L,2L,length(lines))]) {
    tok <- .aqt_hb_tokens(line)
    if(!length(tok)) next
    if(tok[1L]=="element") {
      if(length(tok)!=3L) .aqt_hb_stop("Malformed PLY element")
      if(!seen && tok[2L]!="vertex") .aqt_hb_stop("Vertex element must be first")
      if(tok[2L]=="vertex") {
        if(seen) .aqt_hb_stop("Duplicate vertex element")
        n <- .aqt_hb_number(.aqt_hb_numeric(tok[3L],"vertex count"),
                            "vertex count",1,integer=TRUE)
        seen<-TRUE
      }
      element<-tok[2L]
    } else if(tok[1L]=="property" && element=="vertex") {
      if(length(tok)!=3L || tok[2L]=="list") .aqt_hb_stop("Only scalar vertex properties supported")
      props[[length(props)+1L]] <- c(type=tok[2L],name=tok[3L])
    } else if(!tok[1L] %in% c("comment","obj_info","property","")) {
      .aqt_hb_stop("Unsupported PLY header entry")
    }
  }
  if(is.null(n) || !length(props)) .aqt_hb_stop("Missing PLY vertices")
  p <- do.call(rbind,props)
  if(anyDuplicated(p[,"name"]) || !all(c("x","y","z") %in% p[,"name"]))
    .aqt_hb_stop("Missing or duplicate XYZ/property names")
  sizes <- c(char=1L,int8=1L,uchar=1L,uint8=1L,short=2L,int16=2L,
    ushort=2L,uint16=2L,int=4L,int32=4L,uint=4L,uint32=4L,
    float=4L,float32=4L,double=8L,float64=8L)
  if(any(!p[,"type"] %in% names(sizes))) .aqt_hb_stop("Unsupported scalar PLY type")
  list(format=fmt[2L],n=n,types=p[,"type"],names=p[,"name"],
       sizes=unname(sizes[p[,"type"]]),header_bytes=total)
}
.aqt_hb_ply_decode <- function(raw,type,size,endian) {
  if(type %in% c("float","float32","double","float64"))
    return(.aqt_habitat_read_bin(raw,"double",n=length(raw)/size,size=size,endian=endian))
  b <- matrix(as.integer(raw),nrow=size)
  if(endian=="big") b<-b[rev(seq_len(size)),,drop=FALSE]
  v <- as.vector(crossprod(256^(seq_len(size)-1L),b))
  if(type %in% c("char","int8","short","int16","int","int32"))
    v[v>=2^(size*8-1)] <- v[v>=2^(size*8-1)]-2^(size*8)
  v
}

#' Import XYZ centres from an ASCII or binary scalar-vertex PLY
#' @export
aqt_habitat_read_ply <- function(path,frame_id,units="arbitrary",
                                  representation="unclassified",
                                  max_vertices=2000000L,max_bytes=512*1024^2) {
  bytes <- .aqt_hb_file(path,max_bytes)
  max_vertices <- .aqt_hb_number(max_vertices,"max_vertices",1,integer=TRUE)
  con <- file(path,"rb");on.exit(close(con))
  h <- .aqt_hb_ply_header(con)
  if(h$n>max_vertices || h$n>.Machine$integer.max)
    .aqt_hb_stop("PLY exceeds declared vertex budget")
  n <- as.integer(h$n);m <- length(h$names)
  if(m>256L) .aqt_hb_stop("PLY exceeds scalar property budget")
  kind <- match.arg(representation,c("unclassified","surface_sample",
    "sparse_landmark","gaussian_center"))
  has_gs <- all(c("opacity","scale_0","scale_1","scale_2",
    "rot_0","rot_1","rot_2","rot_3") %in% h$names)
  if(has_gs && kind=="surface_sample")
    .aqt_hb_stop("Gaussian centres cannot be declared sampled surfaces")
  if(has_gs) kind <- "gaussian_center"
  p <- matrix(NA_real_,n,3L)
  xyz <- match(c("x","y","z"),h$names)
  row_bytes <- sum(h$sizes)
  if(h$format!="ascii" && as.double(n)*row_bytes>bytes-h$header_bytes)
    .aqt_hb_stop("Truncated binary PLY vertex payload")
  offsets <- c(0L,cumsum(h$sizes))
  for(start in seq.int(1L,n,by=2048L)) {
    k <- min(2048L,n-start+1L)
    if(h$format=="ascii") {
      z <- readLines(con,n=k,warn=FALSE)
      if(length(z)!=k) .aqt_hb_stop("Truncated ASCII PLY")
      tok <- lapply(z,.aqt_hb_tokens)
      if(any(lengths(tok)!=m)) .aqt_hb_stop("Malformed ASCII vertex")
      mat <- matrix(.aqt_hb_numeric(unlist(tok,use.names=FALSE),"PLY vertex"),
                    k,m,byrow=TRUE)
      p[start:(start+k-1L),] <- mat[,xyz,drop=FALSE]
    } else {
      raw <- .aqt_habitat_read_bin(con,"raw",n=k*row_bytes)
      if(length(raw)!=k*row_bytes) .aqt_hb_stop("Truncated binary PLY")
      b <- matrix(raw,nrow=row_bytes)
      endian <- if(h$format=="binary_little_endian") "little" else "big"
      for(j in seq_len(3L)) {
        ix <- xyz[j]
        p[start:(start+k-1L),j] <- .aqt_hb_ply_decode(
          as.raw(b[(offsets[ix]+1L):offsets[ix+1L],,drop=FALSE]),
          h$types[ix],h$sizes[ix],endian)
      }
    }
  }
  scene <- aqt_habitat_scene(p,frame_id,units,kind)
  scene$provenance <- list(format=h$format,sha256=.aqt_hb_sha(path),
    vertex_count=n,source_properties=h$names,gaussian_schema_detected=has_gs,
    ignored_non_xyz=TRUE,mesh_faces_used=FALSE)
  scene
}

# Internal I/O seam for deterministic short-read fault injection.
.aqt_habitat_read_bin <- function(...) base::readBin(...)
