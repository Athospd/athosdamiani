# Dark versions of the post's "same picture at full resolution" plot, for the thumbnail (same split and models as index.qmd).
#   Rscript _thumb_plots.R   -> _matrix-dark.png, _strategic-dark.png; then python _make_thumb.py and the Chrome screenshot
library(tidyverse); library(rsample); library(mgcv)
credit <- ISLR::Credit |> as_tibble() |> select(Balance, score = Rating, Income, Age)
set.seed(123); split <- initial_split(credit, prop = 0.70); train <- training(split)
bands <- function(x, k = 5) { b <- quantile(x, seq(0, 1, length.out = k + 1)); b[c(1, k + 1)] <- c(-Inf, Inf); b }
b_score <- bands(train$score); b_income <- bands(train$Income)
mat <- train |> mutate(band_score = cut(score, b_score), band_income = cut(Income, b_income)) |>
  summarise(expected = mean(Balance), .by = c(band_score, band_income))
edges <- function(b, x) { b[1] <- min(x); b[length(b)] <- max(x); b }
es <- edges(b_score, credit$score); ei <- edges(b_income, credit$Income)
tiles <- mat |> mutate(i = as.integer(band_score), j = as.integer(band_income),
                       xmin = es[i], xmax = es[i + 1], ymin = ei[j], ymax = ei[j + 1])
gm <- gam(Balance ~ s(score) + s(Income), data = train)
grid <- expand_grid(score = seq(min(credit$score), max(credit$score), length.out = 200),
                    Income = seq(min(credit$Income), max(credit$Income), length.out = 200)) |>
  mutate(expected = as.numeric(predict(gm, newdata = pick(everything()))))
fill <- scale_fill_gradient2(low = "#ff7eb6", mid = "#12161b", high = "#6cc4ff", midpoint = 600,
                             limits = c(-300, 1700), oob = scales::squish, guide = "none")
dark <- list(fill, coord_cartesian(expand = FALSE), labs(x = "score", y = "income"),
  theme_minimal(base_size = 22, base_family = "mono") +
  theme(plot.background = element_rect(fill = "#12161b", colour = NA), panel.grid = element_blank(),
        axis.text = element_text(colour = "#7c8692"), axis.title = element_text(colour = "#7c8692")))
ggsave("_matrix-dark.png", ggplot(tiles) + geom_rect(aes(xmin = xmin, xmax = xmax, ymin = ymin, ymax = ymax, fill = expected),
       colour = "#0b0d10", linewidth = 1.5) + dark, width = 9.6, height = 6.9, dpi = 100)
ggsave("_strategic-dark.png", ggplot(grid, aes(score, Income, fill = expected)) + geom_raster() +
       geom_contour(aes(z = expected), breaks = 600, colour = "#f2b84b", linewidth = 1.2) + dark, width = 9.6, height = 6.9, dpi = 100)
