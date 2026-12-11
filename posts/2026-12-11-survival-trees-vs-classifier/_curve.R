# Makes _curve.png, the real curve in the thumbnail: Kaplan-Meier on all 6,000 loans of the post's simulated
# portfolio. Regenerate the thumbnail with:
#   "C:/Program Files/R/R-4.5.3/bin/Rscript.exe" _curve.R && python _make_thumb.py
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

s <- summary(survfit(Surv(time, event) ~ 1, data = sim), times = seq(0, 36, by = 0.05), extend = TRUE)
p <- ggplot(data.frame(t = s$time, surv = s$surv), aes(t, surv)) +
  geom_step(colour = "#6ee7a0", linewidth = 2.2) +
  scale_x_continuous(breaks = c(0, 12, 24, 36), expand = c(0.01, 0)) +
  scale_y_continuous(breaks = c(0.4, 0.6, 0.8, 1)) +
  coord_cartesian(ylim = c(0.3, 1)) +
  labs(x = "month", y = "still paying") +
  theme_minimal(base_size = 24, base_family = "mono") +
  theme(plot.background = element_rect(fill = "#12161b", colour = NA),
        panel.grid = element_line(colour = "#1f252d"), panel.grid.minor = element_blank(),
        axis.text = element_text(colour = "#7c8692"), axis.title = element_text(colour = "#7c8692"))
ggsave("_curve.png", p, width = 7.6, height = 4.6, dpi = 150)
