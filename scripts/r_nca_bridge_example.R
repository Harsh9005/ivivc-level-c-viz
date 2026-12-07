#!/usr/bin/env Rscript
# MIT License — Copyright (c) 2025-2026 Harshvardhan Modh
#
# Standalone companion bridge example showing how to connect the synthetic
# PLGA depot data in this MIT repository with externally installed R packages
# (PowerTOST, NonCompart, replicateBE, PKNCA) and a separate user checkout of
# Robterheine/ncaassistant v2.0.0 (GPL-3.0-or-later).
#
# Note: No GPL-3.0 source code is bundled in this repository. Clone upstream
# separately if you want full Shiny or pipeline.R execution:
#   git clone --depth 1 --branch v2.0.0 https://github.com/Robterheine/ncaassistant.git
#
# Usage:
#   Rscript scripts/r_nca_bridge_example.R [--nca-dir /path/to/ncaassistant]

args <- commandArgs(trailingOnly = TRUE)
nca_dir <- Sys.getenv("NCA_ASSISTANT_DIR", unset = "")
if (length(args) >= 2 && args[1] == "--nca-dir") {
  nca_dir <- args[2]
}

cat("=== Depot PK / Bioequivalence R Companion Bridge ===\n")

# 1. Compute synthetic depot partial AUCs from data/synthetic_pk_profiles.csv
pk_csv <- file.path("data", "synthetic_pk_profiles.csv")
if (file.exists(pk_csv)) {
  pk <- read.csv(pk_csv, stringsAsFactors = FALSE)
  trapz <- function(x, y) sum(diff(x) * (head(y, -1) + tail(y, -1)) / 2)
  cat("\n[1] Trapezoidal pAUC check on synthetic normalized PK (0.5-168 h vs 168-840 h):\n")
  for (fm in c("A", "B", "C")) {
    col <- paste0("pk_", fm, "_norm")
    tot <- trapz(pk$time_h, pk[[col]])
    m1 <- pk$time_h <= 168
    m2 <- pk$time_h >= 168
    b7 <- trapz(pk$time_h[m1], pk[[col]][m1])
    p35 <- trapz(pk$time_h[m2], pk[[col]][m2])
    cat(sprintf("  Formulation %s: Total = %6.2f h | pAUC(0-7 d) = %6.2f h (%4.1f%%) | pAUC(7-35 d) = %6.2f h (%4.1f%%)\n",
                fm, tot, b7, 100 * b7 / tot, p35, 100 * p35 / tot))
  }
} else {
  cat("Run this script from the repository root containing data/synthetic_pk_profiles.csv.\n")
}

# 2. Optional PowerTOST sample-size check (HVD at CV = 40%, GMR = 0.909 / 1.10)
cat("\n[2] PowerTOST replicate HVD sizing check (CV = 40%, theta0 = 0.90, 80% power):\n")
if (requireNamespace("PowerTOST", quietly = TRUE)) {
  suppressMessages({
    ema3 <- PowerTOST::sampleN.scABEL(CV = 0.40, theta0 = 0.90, targetpower = 0.80,
                                      design = "2x3x3", regulator = "EMA",
                                      print = FALSE, details = FALSE)
    ema4 <- PowerTOST::sampleN.scABEL(CV = 0.40, theta0 = 0.90, targetpower = 0.80,
                                      design = "2x2x4", regulator = "EMA",
                                      print = FALSE, details = FALSE)
    fda4 <- PowerTOST::sampleN.RSABE(CV = 0.40, theta0 = 0.90, targetpower = 0.80,
                                     design = "2x2x4", print = FALSE, details = FALSE)
  })
  cat(sprintf("  EMA ABEL 2x3x3: N = %d (power %.3f)\n", ema3[["Sample size"]], ema3[["Achieved power"]]))
  cat(sprintf("  EMA ABEL 2x2x4: N = %d (power %.3f)\n", ema4[["Sample size"]], ema4[["Achieved power"]]))
  cat(sprintf("  FDA RSABE 2x2x4: N = %d (power %.3f; FDA regulatory floor N >= 24)\n",
              fda4[["Sample size"]], fda4[["Achieved power"]]))
} else {
  cat("  PowerTOST not installed. Install via: install.packages('PowerTOST')\n")
}

# 3. Check optional external upstream NCA Assistant checkout (never auto-sourced if absent)
cat("\n[3] External NCA Assistant v2.0.0 checkout (GPL-3.0, separate install):\n")
if (nzchar(nca_dir) && file.exists(file.path(nca_dir, "R", "pipeline.R"))) {
  cat("  Found R/pipeline.R at:", nca_dir, "\n")
  cat("  To launch Shiny interactively:  Rscript", file.path(nca_dir, "install_and_run.R"), "\n")
  cat("  To run validation suite:        (cd", nca_dir, "&& Rscript validation/validation.R)\n")
} else {
  cat("  Not linked. Set NCA_ASSISTANT_DIR or pass --nca-dir after cloning:\n")
  cat("    git clone --depth 1 --branch v2.0.0 https://github.com/Robterheine/ncaassistant.git\n")
}
