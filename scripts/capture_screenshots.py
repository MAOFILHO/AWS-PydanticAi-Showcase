"""Re-capture the README screenshots into docs/screenshots/.

Drives the running app in headless Chromium at a fixed 1400x700 viewport (2x density),
so re-captures come out the same size. Makes real OpenAI calls through the app.

Usage: start the app (`make run`), then `make screenshots`.
"""

import os
import sys
import urllib.request
from pathlib import Path

from playwright.sync_api import Page, sync_playwright

BASE = os.environ.get("SCREENSHOT_BASE_URL", "http://localhost:8000")
OUT = Path(__file__).resolve().parent.parent / "docs" / "screenshots"
LLM_TIMEOUT_MS = 300_000  # research runs can take a few minutes


def shot(page: Page, name: str) -> None:
    page.mouse.move(0, 0)
    page.screenshot(path=str(OUT / f"{name}.png"))
    print("saved", f"{name}.png", flush=True)


def scroll_to(page: Page, selector: str, block: str = "start") -> None:
    page.locator(selector).first.evaluate(f"el => el.scrollIntoView({{block: '{block}'}})")
    page.wait_for_timeout(300)


def open_demo(page: Page, demo_id: str) -> None:
    page.click(f'#nav-list button[data-demo-id="{demo_id}"]')
    page.wait_for_load_state("networkidle")


def main() -> None:
    try:
        urllib.request.urlopen(f"{BASE}/health", timeout=5)
    except OSError:
        sys.exit(f"App not reachable at {BASE}. Start it first with `make run`.")

    OUT.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(viewport={"width": 1400, "height": 700}, device_scale_factor=2)

        page.goto(BASE)
        page.wait_for_selector("#signin-form")
        shot(page, "01-sign-in")
        page.fill("#username", os.environ.get("SHOWCASE_DEMO_USER", "demo@contoso.com"))
        page.fill("#password", os.environ.get("SHOWCASE_DEMO_PASSWORD", "contoso"))
        page.click("#signin-button")
        page.wait_for_selector("#nav-list button")
        shot(page, "02-home")

        open_demo(page, "research")
        page.fill(
            "#question",
            "What are the tradeoffs between vector databases and full-text search for RAG?",
        )
        shot(page, "03-research-question")
        page.click("#ask-button")
        page.wait_for_timeout(15_000)
        page.locator("#progress-log").scroll_into_view_if_needed()
        shot(page, "04-research-progress")
        page.wait_for_selector("#approve-button", timeout=LLM_TIMEOUT_MS)
        scroll_to(page, ".review-actions", block="end")
        shot(page, "05-research-pending-review")
        page.click("#approve-button")
        page.wait_for_selector(".badge.final", timeout=60_000)
        scroll_to(page, "#report")
        shot(page, "06-research-approved")

        open_demo(page, "triage")
        page.wait_for_selector("#account option", state="attached")
        shot(page, "07-triage-ticket")
        page.click("#triage-button")
        page.wait_for_selector(".triage-card", timeout=LLM_TIMEOUT_MS)
        scroll_to(page, "#triage-result")
        shot(page, "08-triage-decision")

        open_demo(page, "review")
        page.click('[data-sample="python"]')
        page.wait_for_function("document.querySelector('#diff').value.length > 0")
        shot(page, "09-review-diff")
        page.click("#review-button")
        page.wait_for_selector(".review-verdict", timeout=LLM_TIMEOUT_MS)
        scroll_to(page, "#review-result")
        shot(page, "10-review-verdict")

        open_demo(page, "travel")
        page.fill("#destination", "Lisbon")
        page.fill("#interests", "food markets, museums")
        page.click("#plan-button")
        page.wait_for_selector("#refine-button", timeout=LLM_TIMEOUT_MS)
        scroll_to(page, "#travel-result")
        shot(page, "11-travel-itinerary")

        browser.close()


if __name__ == "__main__":
    main()
