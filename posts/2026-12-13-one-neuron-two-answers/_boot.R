# Regenerate _boot.rds (the 1,000 bootstrap fits the post reads):
#   "/c/Program Files/R/R-4.5.3/bin/Rscript.exe" _boot.R   (run from this folder, ~10 min on 8 workers)
# Same model and data as the gist https://gist.github.com/Athospd/6979801242fe99e443ea2c18b0141c12,
# plus a torch seed per fit (set.seed() does not seed torch) and the starting weights kept.
library(torch)
library(dplyr)
library(tidyr)
library(purrr)
library(rsample)
library(furrr)

set.seed(1)
df <- tibble(
  x = rnorm(500),
  y = 4 + 3 * tanh(-1 + 1 * x) + rnorm(500, sd = 0.25)
)

sim_nn <- nn_module(
  "simNN",
  initialize = function() {
    self$lin1 <- nn_linear(1, 1)
    self$lin2 <- nn_linear(1, 1)
  },
  forward = function(x) {
    x |> self$lin1() |> torch_tanh() |> self$lin2()
  }
)

flat <- function(m) {
  p <- map_dbl(m$parameters, as.numeric)
  c(b3 = p[["lin1.weight"]], b2 = p[["lin1.bias"]], b1 = p[["lin2.weight"]], b0 = p[["lin2.bias"]])
}

fit_one <- function(data, seed, steps) {
  torch_manual_seed(seed)
  m <- sim_nn()
  start <- flat(m)
  opt <- optim_adam(m$parameters, lr = 0.1)
  loss_fn <- nn_mse_loss()
  x <- torch_tensor(data$x)$unsqueeze(2)
  y <- torch_tensor(data$y)$unsqueeze(2)
  for (step in 1:steps) {
    opt$zero_grad()
    loss <- loss_fn(m(x), y)
    loss$backward()
    opt$step()
  }
  c(flat(m), mse = as.numeric(loss_fn(m(x), y)), setNames(start, paste0("start_", names(start))))
}

plan(multisession, workers = 8)
set.seed(2021)
boots <- bootstraps(df, times = 1000)
run <- function(steps) {
  boots |>
    mutate(
      seed = row_number(),
      fit = future_map2(splits, seed, \(s, i) fit_one(analysis(s), i, steps),
                        .options = furrr_options(seed = TRUE, packages = "torch"))
    ) |>
    select(id, seed, fit) |>
    unnest_wider(fit) |>
    mutate(steps = steps)
}
out <- bind_rows(run(250), run(1000))
plan(sequential)
saveRDS(out, "_boot.rds")
print(count(out, steps, mode = sign(b1)))
