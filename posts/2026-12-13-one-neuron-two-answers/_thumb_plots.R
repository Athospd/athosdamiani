# Writes _weights.png (b1 from the 1,000 bootstrap fits) and _curves.png (their 1,000 curves), the real
# R output embedded in the thumbnail. Needs _boot.rds (from _boot.R). Run from this folder:
#   "/c/Program Files/R/R-4.5.3/bin/Rscript.exe" _thumb_plots.R && python _make_thumb.py
library(dplyr)
library(ggplot2)
boot <- readRDS("_boot.rds") |>
  filter(steps == 1000) |>
  mutate(mode = if_else(b1 > 0, "pos", "neg"))
stopifnot(nrow(boot) == 1000, sum(boot$mode == "pos") > 400, sum(boot$mode == "neg") > 400)
cols <- c(pos = "#6cc4ff", neg = "#ff7eb6")
dark <- theme_void() +
  theme(plot.background = element_rect(fill = "#12161b", colour = NA),
        axis.text.x = element_text(colour = "#7c8692", size = 16, margin = margin(t = 6)),
        legend.position = "none", plot.margin = margin(10, 16, 10, 16))

p_w <- ggplot(boot, aes(b1, fill = mode)) +
  geom_histogram(bins = 70) +
  scale_fill_manual(values = cols) +
  scale_x_continuous(breaks = c(-3, 0, 3)) +
  coord_cartesian(xlim = c(-3.6, 3.6)) +
  dark
ggsave("_weights.png", p_w, width = 6.4, height = 3.6, dpi = 150)

x <- seq(-3, 3.8, length.out = 120)
curves <- boot |>
  select(id, mode, b0, b1, b2, b3) |>
  tidyr::crossing(x = x) |>
  mutate(yhat = b0 + b1 * tanh(b2 + b3 * x))
p_c <- ggplot(curves, aes(x, yhat, group = id, colour = mode)) +
  geom_line(alpha = 0.05, linewidth = 0.8) +
  scale_colour_manual(values = cols) +
  scale_x_continuous(breaks = NULL) +
  dark
ggsave("_curves.png", p_c, width = 6.4, height = 3.6, dpi = 150)
