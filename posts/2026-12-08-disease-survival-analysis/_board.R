# Regenerate pipeline-graph.png: launch {targetsboard} on the disease
# pipeline (this script, in the background), screenshot it with
# _board_shot.py (Playwright, "Functions and globals" switch off), then
# crop to the graph with _crop_graph.py. This script keeps the board
# alive for 3 minutes while the screenshot is taken.
setwd("C:/Users/ap_da/orca/projects/disease")
library(targetsboard)
app <- tar_board(port = 9999, browse = FALSE)
cat("board alive:", app$is_alive(), "\n")
flush.console()
Sys.sleep(180)
