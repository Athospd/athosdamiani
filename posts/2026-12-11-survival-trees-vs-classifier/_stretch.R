# Makes _stretch.png, the real curve in the thumbnail: Kaplan-Meier on the first 6, 60, 600 and 6,000 loans of
# the post's simulated portfolio, against the true curve. Regenerate the thumbnail with:
#   "C:/Program Files/R/R-4.5.3/bin/Rscript.exe" _stretch.R && python _make_thumb.py
#   chrome --headless=new --hide-scrollbars --window-size=1600,900 --virtual-time-budget=6000 \
#     --screenshot=thumbnail.png _thumb.html
library(survival)
library(ggplot2)
set.seed(20261211)                                     # same draws, same order as index.qmd
N <- 6000
x <- runif(N); z <- rbinom(N, 1, 0.35)
eta <- 2 * (x - 0.5) + 0.7 * z
true_time <- 40 * (-log(runif(N)) / exp(eta))^(1 / 1.3)
age <- runif(N, 0, 36)
sim <- data.frame(time = pmin(true_time, age), event = as.integer(true_time <= age))
stopifnot(sum(sim$event) == 2233)

grid <- seq(0, 36, by = 0.05)
ns <- c(6, 60, 600, 6000)
km <- do.call(rbind, lapply(ns, function(n) {
  s <- summary(survfit(Surv(time, event) ~ 1, data = sim[1:n, ]), times = grid, extend = TRUE)
  data.frame(n = n, t = s$time, surv = s$surv)
}))
truth <- data.frame(t = grid, surv = sapply(grid, function(t) mean(exp(-(t / 40)^1.3 * exp(eta)))))
cols <- c("6" = "#3d6f8c", "60" = "#5a8fb0", "600" = "#6cc4ff", "6000" = "#6ee7a0")
p <- ggplot(km, aes(t, surv, colour = factor(n), linewidth = factor(n))) +
  geom_step() +
  geom_line(data = truth, aes(t, surv), inherit.aes = FALSE, colour = "#cfd5dc", linetype = "22", linewidth = 0.9) +
  scale_colour_manual(values = cols, guide = "none") +
  scale_linewidth_manual(values = c(0.9, 0.9, 1.1, 1.8), guide = "none") +
  scale_x_continuous(breaks = c(0, 12, 24, 36), expand = c(0.01, 0)) +
  coord_cartesian(ylim = c(0.3, 1)) +
  labs(x = "month", y = "still paying") +
  theme_minimal(base_size = 22, base_family = "mono") +
  theme(plot.background = element_rect(fill = "#12161b", colour = NA),
        panel.grid = element_line(colour = "#1f252d"), panel.grid.minor = element_blank(),
        axis.text = element_text(colour = "#7c8692"), axis.title = element_text(colour = "#7c8692"))
ggsave("_stretch.png", p, width = 9.2, height = 5.4, dpi = 150)
