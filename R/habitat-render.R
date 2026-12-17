# External camera projection and offline, non-photorealistic habitat viewer.
#' Project registered track observations into an undistorted COLMAP view
#' @export
aqt_habitat_project_tracks <- function(tracks,model,image_id,registration,track_frame) {
  if(!inherits(model,"aqt_habitat_colmap")) .aqt_hb_stop("Expected COLMAP model")
  .aqt_hb_registration(registration)
  aqt_tracks_validate(tracks)
  if(!identical(model$frame_id,registration$source_frame) ||
     !identical(track_frame,registration$target_frame) ||
     !identical(attr(tracks,"aqt_units"),registration$target_units) ||
     !identical(attr(tracks,"aqt_dimension"),3L) ||
     !identical(attr(tracks,"aqt_coordinate_system"),"tank"))
    .aqt_hb_stop("Projection requires registered metric XYZ tracks")
  .aqt_hb_string(image_id,"image_id")
  im<-model$images[[image_id]]
  if(is.null(im)) .aqt_hb_stop("Unknown COLMAP image ID")
  cam<-model$cameras[[im$camera_id]]
  if(!cam$model %in% c("PINHOLE","SIMPLE_PINHOLE"))
    .aqt_hb_stop("Only undistorted PINHOLE or SIMPLE_PINHOLE images supported")
  K<-if(cam$model=="PINHOLE") cam$params else cam$params[c(1L,1L,2L,3L)]
  d<-as.data.frame(tracks);p<-as.matrix(d[,c("x","y","z")])
  valid<-d$observed & stats::complete.cases(p)
  u<-v<-depth<-rep(NA_real_,nrow(d))
  if(any(valid)) {
    world<-aqt_habitat_transform_points(p[valid,,drop=FALSE],registration,track_frame,TRUE)
    c3<-sweep(world%*%t(im$R_w2c),2L,im$t_w2c,"+")
    ix<-which(valid);depth[ix]<-c3[,3L];front<-c3[,3L]>0
    j<-ix[front]
    u[j]<-K[1L]*c3[front,1L]/c3[front,3L]+K[3L]
    v[j]<-K[2L]*c3[front,2L]/c3[front,3L]+K[4L]
  }
  inside<-is.finite(u)&is.finite(v)&u>=0&u<cam$width&v>=0&v<cam$height
  structure(list(positions=data.frame(source_row=seq_len(nrow(d)),
    session_id=d$session_id,camera_id=d$camera_id,track_id=d$track_id,
    time_s=d$time_s,u=u,v=v,depth_scene_units=depth,in_frame=inside),
    image=list(id=image_id,name=im$name,width=cam$width,height=cam$height),
    occlusion_assessed=FALSE,physical_validation=FALSE),
    class="aqt_habitat_projection")
}

#' Export a projected trajectory overlay on a supplied rendered PNG
#' @export
aqt_habitat_overlay_svg <- function(image_path,projection,output_path,time_s,
                                     tolerance_s=0,session_id=NULL) {
  if(!inherits(projection,"aqt_habitat_projection"))
    .aqt_hb_stop("Expected aqt_habitat_projection")
  if(!is.numeric(time_s)||length(time_s)!=1L||!is.finite(time_s))
    .aqt_hb_stop("Invalid time_s")
  tolerance_s<-.aqt_hb_number(tolerance_s,"tolerance_s",0)
  nbytes <- .aqt_hb_file(image_path,64*1024^2)
  .aqt_hb_string(output_path,"output_path")
  if(file.exists(output_path)) .aqt_hb_stop("Refusing to overwrite existing output")
  if(!requireNamespace("png",quietly=TRUE)) .aqt_hb_stop("Optional png package required")
  img <- png::readPNG(image_path,native=TRUE)
  w<-projection$image$width;h<-projection$image$height
  if(!identical(as.numeric(dim(img)[1:2]),as.numeric(c(h,w))))
    .aqt_hb_stop("Image dimensions do not match selected COLMAP camera")
  d<-projection$positions
  if(is.null(session_id)) {
    s<-unique(d$session_id)
    if(length(s)!=1L) .aqt_hb_stop("Select one session explicitly")
    session_id<-s[1L]
  }
  .aqt_hb_string(session_id,"session_id")
  d<-d[d$session_id==session_id & d$in_frame & abs(d$time_s-time_s)<=tolerance_s,,drop=FALSE]
  if(nrow(d)>10000L) .aqt_hb_stop("Overlay point budget exceeded")
  raw<-.aqt_habitat_read_bin(image_path,"raw",n=as.integer(nbytes))
  if(length(raw)!=nbytes) .aqt_hb_stop("Incomplete PNG read")
  # XML attribute normalization must not introduce whitespace into a data URI.
  b64<-gsub("[[:space:]]", "", jsonlite::base64_enc(raw))
  if(!grepl("^[A-Za-z0-9+/]+={0,2}$",b64) ||
     nchar(b64,type="bytes")!=4*ceiling(length(raw)/3))
    .aqt_hb_stop("Invalid PNG base64 encoding")
  dots<-sprintf('<circle cx="%.8f" cy="%.8f" r="4" fill="#ffb000" stroke="#111" stroke-width="1"/>',d$u,d$v)
  svg<-c(sprintf('<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="%d" height="%d" viewBox="0 0 %d %d">',w,h,w,h),
    '<title>Projected observations; occlusion and image timing not verified</title>',
    sprintf('<image x="0" y="0" width="%d" height="%d" xlink:href="data:image/png;base64,%s"/>',w,h,b64),
    dots,'</svg>')
  writeLines(svg,output_path,useBytes=TRUE)
  invisible(list(path=output_path,n_projected=nrow(d),image_sha256=.aqt_hb_sha(image_path),
    output_sha256=.aqt_hb_sha(output_path),occlusion_assessed=FALSE))
}

#' Export an offline interactive 3D point-and-trajectory habitat preview
#' @export
aqt_habitat_view_html <- function(scene,tracks,track_frame,output_path,max_gap_s,
    max_scene_points=20000L,max_track_points=50000L) {
  .aqt_hb_track_check(tracks,scene,track_frame)
  .aqt_hb_string(output_path,"output_path")
  if(file.exists(output_path)) .aqt_hb_stop("Refusing to overwrite existing output")
  max_gap_s<-.aqt_hb_number(max_gap_s,"max_gap_s",0,strict=TRUE)
  max_scene_points<-.aqt_hb_number(max_scene_points,"max_scene_points",1,integer=TRUE)
  max_track_points<-.aqt_hb_number(max_track_points,"max_track_points",1,integer=TRUE)
  if(nrow(tracks)>max_track_points || max_scene_points>100000L ||
     max_track_points>100000L) .aqt_hb_stop("Viewer budget exceeded")
  ix<-unique(as.integer(round(seq(1,nrow(scene$points),
      length.out=min(nrow(scene$points),max_scene_points)))))
  d<-as.data.frame(tracks)
  paths<-list()
  for(g in .aqt_hb_groups(d)) {
    z<-d[g[order(d$time_s[g])],,drop=FALSE]
    for(run in .aqt_observed_path_runs(z,max_gap_s,c("x","y","z"))) {
      pts<-as.matrix(z[run,c("x","y","z"),drop=FALSE])
      paths[[length(paths)+1L]]<-unname(pts)
    }
  }
  payload<-list(scene=unname(scene$points[ix,,drop=FALSE]),paths=paths,
    units=scene$units,representation=scene$representation,
    scene_total=nrow(scene$points),scene_displayed=length(ix))
  # The payload contains only XYZ numbers, controlled enums and counts.
  # Direct JSON avoids redundant binary encoding and decoder differences.
  data<-as.character(jsonlite::toJSON(payload,auto_unbox=TRUE,
    digits=NA,matrix="rowmajor"))
  if(length(data)!=1L || !jsonlite::validate(data) || grepl("<",data,fixed=TRUE))
    .aqt_hb_stop("Invalid or unsafe viewer payload")
  html<-c('<!doctype html><html lang="en"><meta charset="utf-8">',
    '<meta name="viewport" content="width=device-width,initial-scale=1">',
    '<title>AquaTrajectories habitat preview</title>',
    '<style>body{font:16px system-ui;margin:1.5rem;background:#fff;color:#15232b}canvas{width:100%;height:65vh;display:block;background:#101b25;touch-action:none}button{margin:.5rem}p{max-width:75ch}</style>',
    '<h1>Habitat and observed trajectories</h1><p id="info"></p>',
    '<p>Drag to rotate, use the wheel to zoom. Grey: sampled scene points. Coloured: observed trajectory runs. This is a geometric preview, not Gaussian-splat rendering or a calibrated surface.</p>',
    '<button id="reset">Reset view</button><canvas id="view" aria-label="Interactive habitat point preview"></canvas>',
    paste0('<script type="application/json" id="payload">',data,'</script>'),
    '<script>"use strict";const D=JSON.parse(document.getElementById("payload").textContent);',
    'const cv=document.getElementById("view"),ctx=cv.getContext("2d");let ax=.45,ay=.6,zoom=1,drag=null;',
    'document.getElementById("info").textContent=D.representation+"; "+D.scene_displayed+"/"+D.scene_total+" scene points displayed ("+D.units+"); "+D.paths.length+" observed path runs.";',
    'let lo=[Infinity,Infinity,Infinity],hi=[-Infinity,-Infinity,-Infinity];function bounds(points){for(const p of points)for(let k=0;k<3;k++){lo[k]=Math.min(lo[k],p[k]);hi[k]=Math.max(hi[k],p[k])}}bounds(D.scene);for(const run of D.paths)bounds(run);const mid=lo.map((x,k)=>x/2+hi[k]/2),extent=Math.max(1e-12,...hi.map((x,k)=>x-lo[k]));',
    'function proj(p){let [x,y,z]=p.map((v,k)=>(v-mid[k])/extent);let X=Math.cos(ay)*x+Math.sin(ay)*z,Z=-Math.sin(ay)*x+Math.cos(ay)*z,Y=Math.cos(ax)*y-Math.sin(ax)*Z;let s=Math.min(cv.width,cv.height)*.78*zoom;return [cv.width/2+X*s,cv.height/2-Y*s]}',
    'function draw(){const r=cv.getBoundingClientRect();cv.width=Math.max(1,Math.round(r.width*devicePixelRatio));cv.height=Math.max(1,Math.round(r.height*devicePixelRatio));ctx.fillStyle="#101b25";ctx.fillRect(0,0,cv.width,cv.height);ctx.fillStyle="#8296a3";for(const p of D.scene){const q=proj(p);ctx.fillRect(q[0],q[1],1.6*devicePixelRatio,1.6*devicePixelRatio)}for(let i=0;i<D.paths.length;i++){const run=D.paths[i];ctx.strokeStyle=ctx.fillStyle="hsl("+((i*137.5)%360)+" 86% 67%)";ctx.lineWidth=2*devicePixelRatio;ctx.beginPath();run.forEach((p,j)=>{let q=proj(p);if(j)ctx.lineTo(...q);else ctx.moveTo(...q)});ctx.stroke();for(const p of run){const q=proj(p);ctx.beginPath();ctx.arc(q[0],q[1],2.5*devicePixelRatio,0,Math.PI*2);ctx.fill()}}}',
    'cv.addEventListener("pointerdown",e=>{drag=[e.clientX,e.clientY];cv.setPointerCapture(e.pointerId)});cv.addEventListener("pointermove",e=>{if(!drag)return;ay+=(e.clientX-drag[0])*.009;ax+=(e.clientY-drag[1])*.009;drag=[e.clientX,e.clientY];draw()});cv.addEventListener("pointerup",()=>drag=null);cv.addEventListener("pointercancel",()=>drag=null);cv.addEventListener("wheel",e=>{e.preventDefault();zoom=Math.max(.2,Math.min(8,zoom*Math.exp(-e.deltaY*.001)));draw()},{passive:false});document.getElementById("reset").onclick=()=>{ax=.45;ay=.6;zoom=1;draw()};window.addEventListener("resize",draw);draw();</script></html>')
  writeLines(html,output_path,useBytes=TRUE)
  invisible(list(path=output_path,sha256=.aqt_hb_sha(output_path),
    scene_total=nrow(scene$points),scene_displayed=length(ix),path_runs=length(paths),
    physical_validation=FALSE))
}
