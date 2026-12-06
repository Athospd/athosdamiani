# Thumbnail plot (simulated, like the thumbnail's L matrix): default rate from a logistic regression with an
# interaction, logit = a + b*u + c*v + d*u*v (u = score, v = log limit), whose 15% cutoff bends like an L.
#   Rscript _thumb_plots.R   -> _strategic-dark.png; then python _make_thumb.py and the Chrome screenshot
library(tidyverse)
grid <- expand_grid(score = seq(0, 1000, length.out = 300),
                    limit = exp(seq(log(10), log(500), length.out = 300))) |>
  mutate(u = score / 250, v = log(limit / 10),
         p = plogis(3 - 0.3 * u - 0.3 * v - 0.9 * u * v))
fill <- scale_fill_gradient2(low = "#6cc4ff", mid = "#12161b", high = "#ff7eb6", midpoint = 0.15, transform = "logit",
                             limits = c(0.02, 0.6), oob = scales::squish, guide = "none")
g <- ggplot(grid, aes(score, limit, fill = p)) + geom_raster() +
  geom_contour(aes(z = p), breaks = 0.15, colour = "#f2b84b", linewidth = 1.4) +
  fill + scale_y_log10() + coord_cartesian(expand = FALSE) + labs(x = "score", y = "credit limit (log)") +
  theme_minimal(base_size = 22, base_family = "mono") +
  theme(plot.background = element_rect(fill = "#12161b", colour = NA), panel.grid = element_blank(),
        axis.text = element_text(colour = "#7c8692"), axis.title = element_text(colour = "#7c8692"),
        plot.margin = margin(10, 40, 10, 10))
ggsave("_strategic-dark.png", g, width = 9.6, height = 6.9, dpi = 100)
