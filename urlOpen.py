from typing import Any

from playwright.sync_api import Browser, BrowserContext, Page, Playwright


def url_open(
    playwright: Playwright,
    conf: dict[str, Any],
    storage_state: str | None = None,
) -> tuple[Browser, BrowserContext, Page]:
    launch_options: dict[str, Any] = {"channel": "chrome", "headless": False}
    if "POSITION" in conf:
        launch_options["args"] = [
            f"--window-position={conf['POSITION'][0]},{conf['POSITION'][1]}"
        ]
    browser = playwright.chromium.launch(**launch_options)
    context_options: dict[str, Any] = {}
    if "WINDOW_SIZE" in conf:
        context_options["viewport"] = {
            "width": conf["WINDOW_SIZE"][0],
            "height": conf["WINDOW_SIZE"][1],
        }
    if storage_state is not None:
        context_options["storage_state"] = storage_state

    context = browser.new_context(**context_options)
    page = context.new_page()

    page.goto(
        conf["WEB_URL"],
        wait_until="domcontentloaded",
        timeout=int(conf["TIMEOUT"] * 1000),
    )
    return browser, context, page
