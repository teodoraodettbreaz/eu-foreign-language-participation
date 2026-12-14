# Base R calculations for the 25 school comparisons. Invoked through run.py.
options(stringsAsFactors=FALSE, digits=15, warn=2)
source_dir <- commandArgs(trailingOnly=TRUE)[1]
D <- paste0(source_dir,"/data/")
P <- D
O <- "build/stats/"
gettab <- function(name, path=P) read.csv(paste0(path,name,".csv"), check.names=FALSE)
d <- subset(gettab("audit",D),as.logical(eligible))
stages <- gettab("stages",paste0(source_dir,"/results/"))
k <- gettab("policy_rules")
v <- gettab("clv_volume")
g <- gettab("gdp",D)
g <- g[order(g$geo,g$year), ]
g$dy <- ave(log(g$gdp),g$geo,FUN=function(x) c(NA,diff(x)))
anchor <- median(abs(g$dy[g$year>=2012 & g$year<=2022]))
d$clv <- v$clv[match(paste(d$geo,d$time-2), paste(v$geo,v$year))]
d$snap <- vapply(d$time, function(x) {a <- sort(unique(k$snapshot)); a[which.min(abs(x-a))]}, numeric(1))
d$rule <- k$mandate[match(paste(d$geo,d$snap),paste(k$geo,k$snapshot))]
d$rule[abs(d$time-d$snap)>1] <- NA
d$pre3 <- rowMeans(sapply(2:4,function(s)
    log(g$gdp[match(paste(d$geo,d$time-s),paste(g$geo,g$year))])))
if(source_dir=="."){
    d$L <- d$lo
    d$H <- d$hi
} else {
d$L <- with(d,100*(pmax(E_g-S_g+other_singles_min_g,0)/N_g-pmin(E_v,M_v)/N_v))
d$H <- with(d,100*(pmin(E_g,M_g)/N_g-pmax(E_v-S_v+other_singles_min_v,0)/N_v))
}
flag <- sapply(split(d,d$geo),function(q) any(v$geo==q$geo[1] & v$year>=min(q$year) &
                                                         v$year<=max(q$year)&v$clv_note=="b"))
count <- ave(rep(1,nrow(d)),d$geo,FUN=sum)
tw <- d[count>=2,]
pol <- d[!is.na(d$rule),]
stopifnot(nrow(pol)==108,nrow(tw)==132)
f <- subset(gettab("fields"),as.logical(detail_ok))
field <- merge(d,f[,c("geo","time","TOTAL","F041","F1013","F1015")],by=c("geo","time"))
document <- gettab("extended_specs",O)
summary <- gettab("joint_evidence",O)
res <- list()
h <- function(a,lo,hi){
    c(sum(pmin(a*lo,a*hi)),sum(pmax(a*lo,a*hi)))
}
getstage <- function(q,method){
    component <- if(method %in% c("H3","H3_country","fine_excess")) "excess" else method
    ix <- match(paste(q$geo,q$time),paste(stages$geo,stages$time))
    as.matrix(stages[ix,paste0(component,c("_lo","_hi"))])
}
# On explicit raw reconstruction also evaluate the original four corners independently.
if(source_dir!="."){
getstage <- function(q,method){
    eg <- q$E_g/q$N_g
    ev <- q$E_v/q$N_v
    gl <- with(q,pmax(E_g-S_g+other_singles_min_g,0)/E_g)
    vl <- with(q,pmax(E_v-S_v+other_singles_min_v,0)/E_v)
    gu <- with(q,pmin(E_g,M_g)/E_g)
    vu <- with(q,pmin(E_v,M_v)/E_v)
    possible <- function(x,y) {
        switch(method, excess_E_first=eg*(x-y)-(eg-ev)*y,
               excess_Q_first=ev*(x-y)-(eg-ev)*x,
               coverage=(eg-ev)*(x+y)/2,
               joint_stage=(eg+ev)*(x-y)/2,
               conditional_gap=x-y,english_gap=eg-ev,
               ev*x-eg*y)*100
    }
    mat <- cbind(possible(gl,vl),possible(gl,vu),possible(gu,vl),possible(gu,vu))
    cbind(apply(mat,1,min),apply(mat,1,max))
}
}
fit <- function(q,spec) {
    w <- rep(1,nrow(q))
    if (grepl("_country",spec)) w <- 1/ave(w,q$geo,FUN=sum)
    Z <- model.matrix(~factor(time),q)
    if(startsWith(spec,"H1a")){
        Z <- model.matrix(~factor(geo)+factor(time),q)
        x <- if (spec=="H1a_wdi") log(q$gdp) else log(q$clv)
        u <- lm.wfit(Z,x,w)$residuals
        return(h(anchor*w*u/sum(w*u*x),q$L,q$H))
    }
    if(startsWith(spec,"H1b")){
        x <- if (spec=="H1b_pre3") q$pre3 else log(q$gdp)
        u <- lm.wfit(cbind(Z,q$rule),x,w)$residuals
        return(h(log(1.1)*w*u/sum(w*u*x),q$L,q$H))
    }
    if(startsWith(spec,"H2")){
        a <- q$rule
        u <- lm.wfit(cbind(Z,log(q$gdp)),a,w)$residuals
        coeff <- w*u/sum(w*u*a)
        if(grepl("level",spec)) {
            value <- if(endsWith(spec,"1")) 1 else 0
            coeff <- w/sum(w)+(value-weighted.mean(a,w))*coeff
        }
        return(h(coeff,q$L,q$H))
    }
    bounds <- getstage(q,spec)
    if(spec=="fine_excess"){
        # Centre field composition within year at pooled student weights before estimation.
        X <- do.call(cbind,lapply(c("F041","F1013","F1015"),function(name){
            q[[name]]/q$TOTAL-ave(q[[name]],q$time,FUN=sum)/ave(q$TOTAL,q$time,FUN=sum)
        }))
        X <- cbind(Z,X)
        pred <- c(colMeans(Z),0,0,0)
        ww <- drop(X%*%solve(crossprod(X),pred))
    } else ww <- w/sum(w)
    h(ww,bounds[,1],bounds[,2])
}

audit <- function(q,spec,ref){
    theta <- fit(q,spec)
    gs <- unique(q$geo)
    G <- length(gs)
    pseudo <- sapply(gs,function(j) G*theta-(G-1)*fit(q[q$geo!=j,],spec))
    se <- apply(pseudo,1,sd)/sqrt(G)
    p <- if (startsWith(spec,"H1")) max(pt((-5-theta[1])/se[1],G-1),pt((theta[2]-5)/se[2],G-1)) else
        min(1,2*pt(-theta[1]/se[1],G-1),2*pt(theta[2]/se[2],G-1))
    ci90 <- theta+c(-1,1)*qt(.95,G-1)*se
    ci95 <- theta+c(-1,1)*qt(.975,G-1)*se
    values <- c(nrow(q),G,theta,se,ci90,ci95,p)
    cols <- c("n","G","lo","hi","se_lo","se_hi","ci90_lo","ci90_hi","ci95_lo","ci95_hi","p")
    names(values) <- cols
    if(!("p" %in% names(ref))) ref$p <- ref$p_zero
    diff <- max(abs(values-unlist(ref[ref$spec==spec,cols])))
    stopifnot(length(diff)==1,is.finite(diff),diff<1e-7)
    data.frame(spec=spec,t(values),max_error=diff)
}
for (spec in document$spec) {
    z <- if (startsWith(spec,"H1a")) {
        if(spec=="H1a_no_break") tw[!(tw$geo %in% names(flag)[flag]),] else tw
    } else if (startsWith(spec,"H1b")||startsWith(spec,"H2")){
        if(spec=="H2_exact") pol[pol$time==pol$snap,] else pol
    } else if(spec=="fine_excess") field else d
    res[[spec]] <- audit(z,spec,document)
}
for(spec in c("english_gap","conditional_gap","coverage","joint_stage")) res[[spec]] <- audit(d,spec,gettab("stages",O))
for(spec in c("H2","H2_country","H2_exact")){
    z <- if(spec=="H2_exact") pol[pol$time==pol$snap,] else pol
    for (level in 0:1){
        name <- paste0(spec,"_level",level)
        res[[name]] <- audit(z,name,gettab("institutions",O))
    }
}
out <- do.call(rbind,res)
stopifnot(nrow(out)==25)
ix <- summary$hypothesis
raw <- out[ix,"p"]
stopifnot(max(abs(p.adjust(raw,"holm")-summary$holm_main))<1e-7)
for(j in c(2,3)){
    joint <- sapply(ix,function(n){
        a <- document[document$hypothesis==n & document$phase<=j,]
        max(out[a$spec,"p"])
    })
    expected <- if(j==2) summary$holm_conjunction else summary$holm_extended
    stopifnot(max(abs(p.adjust(joint,"holm")-expected))<1e-7)
}
write.csv(out,paste0(O,"R_check.csv"),row.names=FALSE)
cat("Verified in R:", nrow(out),"estimates. Max error", max(out$max_error),"\n")

