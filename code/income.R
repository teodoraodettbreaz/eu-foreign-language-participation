# Base R replication using full WLS design matrices and contrast rows.
options(digits=16)
source_dir <- commandArgs(trailingOnly=TRUE)[1]
D <- file.path(source_dir,"data")
d <- subset(read.csv(file.path(D,"audit.csv")),as.logical(eligible))
target <- read.csv("build/stats/estimates.csv")
u <- log(1.1)
K <- 92
one_sample <- function(dat, spec) {
  g <- dat$gdp / dat$wdi_eu
  if (spec=="preterm3") g <- exp(dat$x3avg) / dat$wdi_eu3
  if (spec=="estat_pps") g <- dat$pps / dat$eu_pps
  z <- log(g) / u
  w <- rep(1,nrow(dat))
  if (spec=="equal_country") w <- 1/as.numeric(table(dat$geo)[dat$geo])
  years <- model.matrix(~0+factor(time), dat)
  X <- cbind(z,years)
  fit <- solve(crossprod(X,w*X), t(w*X))
  h <- as.numeric(crossprod(w,years)/sum(w))
  contrasts <- rbind(c(log(4/3)/u,rep(0,length(h))),c(log(.75)/u,h),c(0,h))
  a <- contrasts %*% fit
  if(source_dir=="."){
    a1 <- sweep(a,2,dat$lo,FUN="*")
    a2 <- sweep(a,2,dat$hi,FUN="*")
  } else {
  g0 <- 100*pmax(0,dat$E_g - dat$S_g + dat$other_singles_min_g)/dat$N_g
  g1 <- 100*pmin(dat$E_g,dat$M_g)/dat$N_g
  v0 <- 100*pmax(0,dat$E_v - dat$S_v + dat$other_singles_min_v)/dat$N_v
  v1 <- 100*pmin(dat$E_v,dat$M_v)/dat$N_v
  a1 <- sweep(a,2,g0-v1,FUN="*")
  a2 <- sweep(a,2,g1-v0,FUN="*")
  }
  cbind(rowSums(pmin(a1,a2)),rowSums(pmax(a1,a2)))
}
ans <- list()
for (spec in c("main","preterm3","equal_country","estat_pps")) {
  theta <- one_sample(d,spec)
  ids <- unique(d$geo)
  G <- length(ids)
  reps <- sapply(ids, function(id) as.numeric(one_sample(d[d$geo!=id,],spec)))
  variances <- (G-1)/G * rowSums((reps-rowMeans(reps))^2)
  errs <- matrix(sqrt(variances),3,2)
  tcrit <- qt(.025/K,df=G-1,lower.tail=FALSE)
  ci <- theta + sweep(errs,2,c(-tcrit,tcrit),FUN="*")
  b0 <- c(-20,0,0)
  p <- pmin(1, 2*K*pt((b0-theta[,1])/errs[,1],df=G-1))
  stopifnot(all(ci[,1]>b0), max(p)<.05)
  keys <- c("difference","at75","at100")
  for (j in seq_along(keys)) {
    value <- c(theta[j,],errs[j,],ci[j,],p[j])
    cols <- c("lo","hi","se_lo","se_hi","ci95_lo","ci95_hi","p_adj")
    ref <- as.numeric(target[target$id==paste0(keys[j],"_",spec),cols])
    discrepancy <- max(abs(value-ref))
    stopifnot(discrepancy<1e-7)
    ans[[length(ans)+1]] <- data.frame(spec=spec,estimand=keys[j],lower=theta[j,1],upper=theta[j,2],
        simultaneous_lo=ci[j,1],simultaneous_hi=ci[j,2],p_adj=p[j],max_error=discrepancy)
  }
}
res <- do.call(rbind,ans)
write.csv(res,"build/stats/R_crosscheck.csv",row.names=FALSE)
cat("R WLS and inference check passed. Largest absolute difference",max(res$max_error),"\n")
