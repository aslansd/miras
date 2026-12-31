#!/usr/bin/env Rscript
# Compare stuck-chain frequency on the exact same longitudinal Stan dataset
# in R/rstan vs miras (CmdStanPy), to distinguish model geometry from backend.
#
# Usage:
#   Rscript scripts/check_rstan_stuck.R output/longitudinal_stan_data.json 5

suppressPackageStartupMessages({
  library(rstan)
  library(jsonlite)
})

args <- commandArgs(trailingOnly = TRUE)
data_path <- if (length(args) >= 1) args[[1]] else "output/longitudinal_stan_data.json"
n_seeds   <- if (length(args) >= 2) as.integer(args[[2]]) else 5L
stan_path <- if (length(args) >= 3) args[[3]] else "src/miras/stan/Longitudinal_Conf.stan"

if (!file.exists(data_path)) {
  stop(sprintf("Data file not found: %s (run `miras paper longitudinal` first)", data_path))
}

options(mc.cores = min(4L, parallel::detectCores()))
rstan_options(auto_write = TRUE)

dat <- fromJSON(data_path, simplifyVector = TRUE)
dat$frequencies <- matrix(unlist(dat$frequencies), nrow = dat$N, byrow = TRUE)

cat(sprintf("Compiling %s ...\n", stan_path))
mod <- stan_model(stan_path)

out_rows <- list()
idx <- 1L
for (init_r in c(2.0, 0.5)) {
  for (s in seq_len(n_seeds)) {
    cat(sprintf("Fitting rstan init_r=%.1f seed=%d ...\n", init_r, s))
    fit <- sampling(
      mod, data = dat, chains = 4, iter = 3000, warmup = 1500,
      seed = s, init_r = init_r,
      control = list(adapt_delta = 0.8, max_treedepth = 13),
      refresh = 0
    )
    summ <- summary(fit, pars = c("logit_mu", "log_theta", "logit_m"))$summary
    max_rhat <- max(summ[, "Rhat"], na.rm = TRUE)
    sp <- get_sampler_params(fit, inc_warmup = FALSE)
    per_div <- sapply(sp, function(x) sum(x[, "divergent__"]))
    tot_div <- sum(per_div)
    stuck <- sum(per_div > 750)
    conv <- (max_rhat <= 1.01) && (tot_div == 0)
    cat(sprintf("  converged=%s max_rhat=%.3f divs=[%s] stuck_chains=%d\n",
                conv, max_rhat, paste(per_div, collapse = ","), stuck))
    out_rows[[idx]] <- data.frame(
      init_r = init_r, seed = s, converged = conv,
      max_rhat = max_rhat, divergences = tot_div, stuck_chains = stuck
    )
    idx <- idx + 1L
  }
}

res <- do.call(rbind, out_rows)
out_csv <- file.path(dirname(data_path), "rstan_init_study.csv")
write.csv(res, out_csv, row.names = FALSE)
cat(sprintf("\nSaved summary to %s\n", out_csv))
print(res)
