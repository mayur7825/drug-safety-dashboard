"""Browser-level QA against a local Streamlit server, not the live cloud."""
import os
from pathlib import Path
import pandas as pd
from playwright.sync_api import sync_playwright, expect

URL = os.environ.get("QA_URL", "http://127.0.0.1:8501")
PAGES = [
    ("Overview", "Project Overview"),
    ("Model Performance", "Random Forest vs XGBoost"),
    ("Reporting Trends", "Annual FDA reporting trends"),
    ("Safety Signal Explorer", "Drug safety signal explorer"),
    ("Explainable AI", "Explainable AI (XAI)"),
    ("Project Information", "About this project"),
]
OUT = Path("qa-screenshots")
OUT.mkdir(exist_ok=True)
q = pd.read_csv("review_queue.csv")
def navigate(page, name, heading):
    sidebar = page.get_by_test_id("stSidebar")
    option = sidebar.get_by_text(name, exact=True)
    # Playwright considers off-screen collapsed sidebar elements visible.
    # Check viewport coordinates, then open the sidebar using the actual control.
    bounds = option.bounding_box()
    if not bounds or bounds["x"] + bounds["width"] <= 0 or bounds["x"] >= page.viewport_size["width"]:
        toggle = page.locator('[data-testid="stExpandSidebarButton"]:visible, [data-testid="stSidebarCollapsedControl"] button:visible, [data-testid="collapsedControl"] button:visible, button[aria-label="Open sidebar"]:visible, button[aria-label="Expand sidebar"]:visible').first
        toggle.click(timeout=10000)
        page.wait_for_function("""() => { const s = document.querySelector('[data-testid="stSidebar"]'); if (!s) return false; const r = s.getBoundingClientRect(); return r.right > 100 && r.left >= -2; }""")
    option.click(timeout=20000)
    expect(page.get_by_role("heading", name=heading, exact=True)).to_be_visible(timeout=30000)
    if page.viewport_size["width"] < 800:
        close = sidebar.locator('[data-testid="stSidebarCollapseButton"] button, button[data-testid="stSidebarCollapseButton"], button[aria-label="Close sidebar"], button[aria-label="Collapse sidebar"]').first
        if close.is_visible():
            close.click()
    expect(page.get_by_test_id("stException")).to_have_count(0)

def chart(page, count):
    plots = page.get_by_test_id("stVegaLiteChart")
    expect(plots).to_have_count(count, timeout=20000)
    for p in plots.all():
        expect(p).to_be_visible()
        expect(p.locator("canvas, svg").first).to_be_visible(timeout=20000)

def metric(page, n):
    expect(page.get_by_test_id("stMetricValue").first).to_have_text(f"{n:,}", timeout=20000)

with sync_playwright() as p:
    browser = p.chromium.launch()
    for width, height in [(1440, 900), (768, 1024), (390, 844)]:
        page = browser.new_page(viewport={"width": width, "height": height}, is_mobile=False)
        page.goto(URL)
        expect(page.get_by_role("heading", name="Project Overview", exact=True)).to_be_visible(timeout=60000)
        for name, heading in PAGES:
            navigate(page, name, heading)
            if name == "Model Performance":
                chart(page, 1)
            elif name == "Reporting Trends":
                chart(page, 2)
            elif name == "Explainable AI":
                chart(page, 3)
            elif name == "Safety Signal Explorer":
                search = page.get_by_role("textbox", name="Search drug or adverse reaction")
                expect(search).to_be_visible()
                term = str(q.loc[q.a >= 3, "drug"].iloc[0])
                for keyword in [term, term.lower(), str(q.loc[q.a >= 3, "reaction"].iloc[0]), "qa-no-match-7d4f3"]:
                    base = q[q.a >= 3]
                    expected = base[base.drug.str.contains(keyword, case=False, regex=False, na=False) | base.reaction.str.contains(keyword, case=False, regex=False, na=False)]
                    search.fill(keyword)
                    search.press("Enter")
                    metric(page, len(expected))
                search.fill("")
                search.press("Enter")
                metric(page, int((q.a >= 3).sum()))
                chart(page, 1)
            # The page itself must not force horizontal document scrolling.
            assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth + 2"), (width, name, "document overflow")
            page.screenshot(path=str(OUT / f"{width}-{name.lower().replace(' ', '-')}.png"), full_page=False)
            print(f"PASS {width}px: {name}")
        page.close()
    browser.close()
print(f"Browser QA finished for {URL}. These are emulated viewport tests, not physical device tests.")
