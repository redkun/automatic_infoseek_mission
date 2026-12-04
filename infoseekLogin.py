import json
from pathlib import Path
from typing import Any

from playwright.sync_api import sync_playwright

import urlOpen


BASE_DIR = Path(__file__).resolve().parent


def load_config() -> dict[str, Any]:
    with (BASE_DIR / "settings.json").open("r", encoding="utf-8_sig") as settings_file:
        return json.load(settings_file)


def main() -> None:
    conf = load_config()
    state_file = BASE_DIR / conf["STORAGE_STATE_FILE"]
    if state_file.exists():
        choice = input("ブラウザー状態は設定済みです。更新しますか [y/N]: ").lower()
        if choice not in ("y", "ye", "yes"):
            return

    with sync_playwright() as playwright:
        browser, context, page = urlOpen.url_open(playwright, conf)
        try:
            login_link = page.locator('xpath=//*[@id="loginBox"]/p[1]/a')
            if login_link.count():
                login_link.first.click()
                print("ブラウザーで必要な操作（追加認証など）を行ってください。")
                input("準備ができたらEnterキーを押してください...")

                page.locator("#user_id").wait_for(
                    state="visible", timeout=int(conf["TIMEOUT"] * 1000)
                )
                page.locator("#user_id").fill(conf["USER_ID"])
                page.locator("#cta001").click()
                page.locator("#password_current").wait_for(
                    state="visible", timeout=int(conf["TIMEOUT"] * 1000)
                )
                page.locator("#password_current").fill(conf["PASSWORD"])
                page.locator("#cta011").click()

            page.locator("#userBox p.userBox_button").wait_for(
                state="visible", timeout=int(conf["TIMEOUT"] * 1000)
            )
            context.storage_state(path=str(state_file))
            print(f"ブラウザー状態を保存しました: {state_file.name}")
        finally:
            context.close()
            browser.close()


if __name__ == "__main__":
    main()
