# Dark versions of the post's "matrix vs full resolution" plot for the thumbnail (same data, split and models as index.qmd).
#   Rscript _thumb_plots.R   -> _matrix-dark.png, _strategic-dark.png; then python _make_thumb.py and the Chrome screenshot
library(tidyverse); library(rsample); library(mgcv)
zip <- tempfile(fileext = ".zip")
download.file("https://archive.ics.uci.edu/static/public/350/default+of+credit+card+clients.zip", zip, mode = "wb", quiet = TRUE)
clients <- readxl::read_excel(unzip(zip, exdir = tempdir()), skip = 1) |>
  transmute(default = `default payment next month`, limit = LIMIT_BAL / 1000, across(PAY_0:PAY_6), across(PAY_AMT1:PAY_AMT6, log1p))
set.seed(123); split <- initial_split(clients, prop = 0.70); train <- training(split)
sm <- glm(default ~ ., family = binomial, data = select(train, default, starts_with("PAY")))
train <- mutate(train, score = round(1000 * (1 - predict(sm, train, type = "response"))))
bands <- function(x, k = 5) { b <- quantile(x, seq(0, 1, length.out = k + 1)); b[c(1, k + 1)] <- c(-Inf, Inf); b }
bs <- bands(train$score); bl <- bands(train$limit)
cells <- function(d) mutate(d, band_score = cut(score, bs), band_limit = cut(limit, bl))
mat <- cells(train) |> summarise(matrix = mean(default), .by = c(band_score, band_limit))
gm <- gam(default ~ s(score) + s(limit), family = binomial, data = train)
grid <- expand_grid(score = seq(quantile(train$score, 0.02), max(train$score), length.out = 200),
                    limit = seq(min(train$limit), quantile(train$limit, 0.99), length.out = 200)) |>
  cells() |> left_join(mat, by = c("band_score", "band_limit")) |>
  mutate(strategic = as.numeric(predict(gm, newdata = pick(score, limit), type = "response")))
fill <- scale_fill_gradient2(low = "#6cc4ff", mid = "#12161b", high = "#ff7eb6", midpoint = 0.15,
                             limits = c(0, 0.6), oob = scales::squish, guide = "none")
dark <- list(fill, coord_cartesian(expand = FALSE), labs(x = "score", y = "credit limit"),
  theme_minimal(base_size = 22, base_family = "mono") +
  theme(plot.background = element_rect(fill = "#12161b", colour = NA), panel.grid = element_blank(),
        axis.text = element_text(colour = "#7c8692"), axis.title = element_text(colour = "#7c8692")))
ggsave("_matrix-dark.png", ggplot(grid, aes(score, limit, fill = matrix)) + geom_raster() + dark,
       width = 9.6, height = 6.9, dpi = 100)
ggsave("_strategic-dark.png", ggplot(grid, aes(score, limit, fill = strategic)) + geom_raster() +
       geom_contour(aes(z = strategic), breaks = 0.15, colour = "#f2b84b", linewidth = 1.2) + dark,
       width = 9.6, height = 6.9, dpi = 100)
