# Regenerate km-by-treatment.png: the real Kaplan-Meier curve by treatment
# from the disease pipeline's `fit_tx` target.
# Run from the blog repo root:
#   Rscript posts/2026-12-08-disease-survival-analysis/_km.R
# Adjust project_dir if the disease project lives elsewhere.
blog_root <- getwd()  # run from the blog repo root
project_dir <- "C:/Users/ap_da/orca/projects/disease"
out <- file.path(blog_root, "posts/2026-12-08-disease-survival-analysis/km-by-treatment.png")

setwd(project_dir)
library(survival)  # for plot.survfit()
fit_tx <- targets::tar_read(fit_tx)

BG <- "#12161b"; TEXT <- "#cfd5dc"; MUTED <- "#7c8692"
MINT <- "#6ee7a0"; AMBER <- "#f2b84b"

png(out, width = 1600, height = 1000, res = 200, bg = BG)
par(mar = c(5, 5, 4, 2), bg = BG, fg = TEXT, col.axis = TEXT,
    col.lab = TEXT, col.main = "#eef1f4", family = "sans")
plot(fit_tx, col = c(MUTED, MINT), lwd = 3, mark.time = TRUE,
     xlab = "Days", ylab = "Proportion not yet recovered",
     main = "Recovery by treatment status",
     cex.main = 1.4, cex.lab = 1.2, xaxt = "n", yaxt = "n")
axis(1, at = seq(0, 180, 30), col = TEXT, col.axis = TEXT, cex.axis = 1.1)
axis(2, at = seq(0, 1, 0.25), col = TEXT, col.axis = TEXT, cex.axis = 1.1)
abline(h = seq(0, 1, 0.25), col = "#262c35", lty = "dotted")
abline(v = seq(0, 180, 30), col = "#262c35", lty = "dotted")
legend("bottomleft", legend = c("No treatment (median 131 days)",
                                "Treatment (median 68 days)"),
       col = c(MUTED, MINT), lwd = 3, bty = "n", text.col = TEXT, cex = 1.15)
dev.off()
cat("wrote", out, "\n")
print(fit_tx)
