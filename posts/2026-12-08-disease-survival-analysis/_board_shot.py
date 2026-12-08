# Screenshot the {targetsboard} board for pipeline-graph.png, with the
# "Functions and globals" switch turned off so only target nodes show.
# Run while _board.R is serving the board on port 9999:
#   python posts/2026-12-08-disease-survival-analysis/_board_shot.py
# Then crop with _crop_graph.py.
import pathlib

from playwright.sync_api import sync_playwright

here = pathlib.Path(__file__).parent
out = here / "_pipeline-graph-raw.png"

with sync_playwright() as p:
    browser = p.chromium.launch(channel="chrome", headless=True)
    page = browser.new_page(viewport={"width": 2100, "height": 760},
                            device_scale_factor=2)
    page.goto("http://127.0.0.1:9999", wait_until="networkidle", timeout=60000)
    page.wait_for_timeout(5000)
    page.get_by_text("Functions and globals").click()
    page.wait_for_timeout(5000)
    page.screenshot(path=str(out))
    browser.close()
print("wrote", out)
