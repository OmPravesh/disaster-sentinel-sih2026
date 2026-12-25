"""Run python -m tools.check_dashboard with Playwright and Chrome installed.

Uses a temporary local server. CDN assets require internet access.
"""
from threading import Thread

from playwright.sync_api import expect, sync_playwright
from werkzeug.serving import make_server

from web.server import app


def check_page(page, url, name):
    page.set_viewport_size({"width": 1380, "height": 900})
    page.goto(f"{url}/{name}", wait_until="domcontentloaded")
    page.wait_for_function("!!window.sentinel_latest_data")
    if name == "dashboard":
        page.keyboard.press("/")
        page.fill("#jump input", "specs")
        expect(page.locator("#jump a:visible")).to_have_count(1)
        page.keyboard.press("Escape")
        page.locator("#viewSwitch button").last.click()
        expect(page.locator("#forecastView")).to_be_visible()
    elif name in ("about", "hardware", "monitoring"):
        page.locator("main details summary").first.click()
        expect(page.locator("main details").first).to_have_attribute("open", "")
    elif name == "alerts":
        page.fill("#incidentSearch", "boot")
    elif name in ("map", "map3d"):
        page.locator(".map-options summary").click()
        if name == "map":
            page.click("#btnStyleTopo")

    page.set_viewport_size({"width": 375, "height": 800})
    page.wait_for_function("document.body.scrollWidth <= innerWidth")
    if name == "dashboard":
        page.click('[aria-label="Open menu"]')
        page.keyboard.press("Escape")
        expect(page.locator("#dashboardSidebar")).to_be_hidden()
    print(f"Passed /{name}")


def main():
    errors = []
    with make_server("127.0.0.1", 0, app, threaded=True) as server, sync_playwright() as pw:
        Thread(target=server.serve_forever, daemon=True).start()
        browser = pw.chromium.launch(channel="chrome")
        page = browser.new_page()
        page.on("pageerror", errors.append)
        # Prevent sending commands to hardware or dispatching SOS during tests.
        page.route("**/api/**", lambda r: r.continue_() if r.request.method == "GET" else r.abort())
        for name in ("dashboard", "hardware", "about", "monitoring", "alerts", "analytics", "map", "map3d"):
            check_page(page, f"http://127.0.0.1:{server.server_port}", name)
            assert not errors, (name, errors)
        browser.close()
        server.shutdown()


if __name__ == "__main__":
    main()
