# D10: Diegert, Masten & Poirier sensitivity for the pooled cohort coefficient (ANALYSIS_LOG #46).
# PRE-SPECIFIED HERE BEFORE RUNNING (20 Nov 2026). Package: regsensitivity 0.3.0 (CRAN; Masten & Poirier).
#
# Model (as in N4 / C-11): pooled OC + YC LPM, neet ~ yc + main-spec controls + R1-site dummies (Ethiopia, Gate-B sample).
# Calibration ('compare') set: the 7 preparation/background controls. Site dummies are fixed effects and are
# excluded from the calibration set ('nocompare').
# A) DMP breakdown point rxbar* for H: beta_long > 0 (the cohort divergence stays positive), over
#    cbar = 0, 0.1, ..., 1 (cbar = largest allowed correlation between the omitted variable and the observed
#    controls; cbar = 0 is the Oster-style exogenous-controls case), rybar = Inf (no restriction on outcome
#    selection). Reading: rxbar* > 1 means selection on unobservables would have to exceed selection on all
#    observed controls together to overturn the sign.
# B) Oster, for comparison with the earlier delta = 9.4:
#    (i) explain-away delta (beta = bnd_eq(0)), which should reproduce about 9.4 with r2long = 1.3 x R2 medium;
#    (ii) sign-change breakdown (beta = bnd_lb(0)), capped at 1 (Masten & Poirier, Theorem 2).
# Output: aggregates only (JSON in results/).
suppressPackageStartupMessages(library(regsensitivity))
args <- commandArgs(trailingOnly = TRUE)
root <- normalizePath(file.path(dirname(sub("--file=", "", grep("--file=", commandArgs(FALSE), value = TRUE))), ".."))
d <- read.csv(file.path(root, "data_raw/restricted/young_lives/derived/dmp_input_ethiopia.csv"))
controls <- c("math_pct", "enrol15", "wi15", "female", "urban15", "caredu15", "grade15")
sites <- grep("^site_", names(d), value = TRUE)
stopifnot(all(controls %in% names(d)), length(sites) == 19)
f <- as.formula(paste("neet ~ yc +", paste(c(controls, sites), collapse = " + ")))
med <- lm(f, data = d)
b_med <- unname(coef(med)["yc"]); r2_med <- summary(med)$r.squared
res <- list(n = nrow(d), beta_medium = b_med, r2_medium = r2_med, package_version = as.character(packageVersion("regsensitivity")))

bk <- regen_try <- tryCatch(
  regsen_breakdown(f, data = d, analysis = "dmp", nocompare = sites, cbar = seq(0, 1, 0.1), beta = bnd_lb(0)),
  error = function(e) stop("DMP breakdown failed: ", conditionMessage(e)))
res$dmp_breakdown <- data.frame(cbar = bk$results$index, rxbar_breakdown = bk$results$breakdown)

ost_eq <- regsen_breakdown(f, data = d, analysis = "oster", nocompare = sites, r2long = 1.3, r2long_type = "relative", beta = bnd_eq(0))
ost_lb <- regsen_breakdown(f, data = d, analysis = "oster", nocompare = sites, r2long = 1.3, r2long_type = "relative", beta = bnd_lb(0))
res$oster_explain_away_delta_r2long_1.3 <- data.frame(index = ost_eq$results$index, delta = ost_eq$results$breakdown)
res$oster_sign_change_breakdown_r2long_1.3 <- data.frame(index = ost_lb$results$index, delta = ost_lb$results$breakdown)

out <- file.path(root, "results/dmp_sensitivity_2026_11_20.json")
if (!requireNamespace("jsonlite", quietly = TRUE)) stop("jsonlite needed for output")
writeLines(jsonlite::toJSON(res, auto_unbox = TRUE, digits = 6, pretty = TRUE), out)
print(res)
