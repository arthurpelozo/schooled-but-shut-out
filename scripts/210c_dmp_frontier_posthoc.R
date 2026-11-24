# POST-HOC (added after seeing rxbar* = 0.40 in 210b): DMP breakdown frontier, cbar = 1, direction = "rybar".
# For each rxbar (strength of the omitted variable's relation to cohort, relative to observed controls), the
# smallest rybar (its relation to the outcome, relative to observed controls) that would overturn beta > 0.
suppressPackageStartupMessages(library(regsensitivity))
root <- normalizePath(file.path(dirname(sub("--file=", "", grep("--file=", commandArgs(FALSE), value = TRUE))), ".."))
d <- read.csv(file.path(root, "data_raw/restricted/young_lives/derived/dmp_input_ethiopia.csv"))
controls <- c("math_pct", "enrol15", "wi15", "female", "urban15", "caredu15", "grade15")
sites <- grep("^site_", names(d), value = TRUE)
f <- as.formula(paste("neet ~ yc +", paste(c(controls, sites), collapse = " + ")))
fr <- regsen_breakdown(f, data = d, analysis = "dmp", nocompare = sites, cbar = 1, direction = "rybar",
                       rxbar = c(0.25, 0.4, 0.5, 0.75, 1, 1.5, 2), beta = bnd_lb(0))
tab <- data.frame(rxbar = fr$results$index, rybar_breakdown = fr$results$breakdown)
print(tab)
p <- file.path(root, "results/dmp_sensitivity_2026_11_20.json")
r <- jsonlite::fromJSON(p)
r$POSTHOC_breakdown_frontier_cbar1 <- tab
r$POSTHOC_label <- "Breakdown frontier (direction = rybar, cbar = 1), added after seeing rxbar* = 0.40"
writeLines(jsonlite::toJSON(r, auto_unbox = TRUE, digits = 6, pretty = TRUE), p)
