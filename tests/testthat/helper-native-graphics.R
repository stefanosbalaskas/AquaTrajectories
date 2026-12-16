# Probe the actual native device, not the operating-system name.
# The plot and output validation are real; no device implementation is mocked.
.cov100_native_device_works <- function(format) {
  path <- tempfile(fileext=paste0(".",format))
  original <- grDevices::dev.cur()
  on.exit({
    if(grDevices::dev.cur()!=original && grDevices::dev.cur()!=1L)
      try(grDevices::dev.off(),silent=TRUE)
    unlink(path)
  },add=TRUE)
  tryCatch({
    if(format=="svg") grDevices::svg(path,width=3,height=3)
    else grDevices::png(path,width=300,height=300,res=100)
    graphics::plot(1:3,1:3)
    grDevices::dev.off()
    if(!file.exists(path) || is.na(file.info(path)$size) ||
       file.info(path)$size<=100L) return(FALSE)
    if(format=="svg") {
      s <- paste(readLines(path,warn=FALSE),collapse="\n")
      return(grepl("<svg",s,fixed=TRUE) && grepl("</svg>",s,fixed=TRUE))
    }
    identical(readBin(path,"raw",n=8L),as.raw(c(137,80,78,71,13,10,26,10)))
  },error=function(e) {
    message("Native ",format," device probe failed: ",conditionMessage(e))
    FALSE
  },warning=function(w) {
    message("Native ",format," device probe warned: ",conditionMessage(w))
    FALSE
  })
}
