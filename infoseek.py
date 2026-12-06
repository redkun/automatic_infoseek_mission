import json
import subprocess
import sys
import time
from pathlib import Path
from typing import Any
from urllib.parse import parse_qs, urljoin, urlsplit

from playwright.sync_api import Page
from playwright.sync_api import TimeoutError as PlaywrightTimeoutError
from playwright.sync_api import sync_playwright

import urlOpen


BASE_DIR = Path(__file__).resolve().parent
ARTICLE_LIST_XPATH = (
    "/html/body/div[1]/div/div[3]/div/section/section/div/ul/li[{article_number}]/a"
)
CATEGORIES = ("総合", "芸能", "社会", "スポーツ", "経済", "国際", "IT", "ライフ")


def load_config() -> dict[str, Any]:
    with (BASE_DIR / "settings.json").open("r", encoding="utf-8_sig") as settings_file:
        return json.load(settings_file)


def argument() -> dict[str, Any] | None:
    def print_help() -> None:
        print(
            "python infoseek.py [開始する記事(1-20)] [終了する記事(1-20)] "
            "[カテゴリ(総合 芸能 社会 スポーツ 経済 国際 IT ライフ)]\n"
            "python infoseek.py --all - 全カテゴリの1～20番目の記事を実行\n"
            "引数なしの場合: 開始する記事:1 終了する記事:20 カテゴリ:ライフ"
        )

    args = sys.argv[1:]
    if args in (["--help"], ["-h"]):
        print_help()
        return None
    if not args:
        return {
            "start_article": 1,
            "end_article": 20,
            "category": "ライフ",
        }
    if args == ["--all"]:
        return {
            "start_article": 1,
            "end_article": 20,
            "category": "ライフ",
            "all_categories": True,
        }
    if len(args) != 3:
        print("引数が正しくありません。")
        print_help()
        raise SystemExit(2)

    try:
        start_article = int(args[0])
        end_article = int(args[1])
    except ValueError:
        print("開始・終了記事には1～20の整数を指定してください。")
        print_help()
        raise SystemExit(2)

    category = args[2]
    if (
        not 1 <= start_article <= 20
        or not 1 <= end_article <= 20
        or start_article > end_article
        or category not in CATEGORIES
    ):
        print("記事番号またはカテゴリが正しくありません。")
        print_help()
        raise SystemExit(2)

    return {
        "start_article": start_article,
        "end_article": end_article,
        "category": category,
    }


def process_category(
    page: Page,
    conf: dict[str, Any],
    article_conf: dict[str, Any],
    category: str,
    timeout_ms: int,
    continue_after_claim: bool,
) -> bool:
    article_urls: list[str] = []
    for article_number in range(
        article_conf["start_article"], article_conf["end_article"] + 1
    ):
        article_link = page.locator(
            "xpath=" + ARTICLE_LIST_XPATH.format(article_number=article_number)
        )
        article_link.wait_for(state="attached", timeout=timeout_ms)
        article_url = article_link.get_attribute("href")
        if article_url is None:
            raise RuntimeError(
                f"{article_number}番目の記事URLを取得できませんでした。"
            )
        article_urls.append(article_url)

    point_claimed = False
    for article_number, article_url in enumerate(
        article_urls, start=article_conf["start_article"]
    ):
        print(
            f'\033[32m「{category}」カテゴリの '
            f"{article_number}番目の記事\033[0m"
        )
        navigate_to_last_article_page(page, article_url, article_number, timeout_ms)

        if prepare_article_for_mission(page, article_number, timeout_ms):
            print(
                f"{article_number}番目の記事: 「なるほど」は押下済みのため、"
                "次の記事へ進みます。"
            )
            continue

        mission_window = page.locator(
            'xpath=//*[@id="mission-window-during"]/div[1]/p[1]'
        )
        try:
            mission_window.wait_for(state="visible", timeout=timeout_ms)
        except PlaywrightTimeoutError:
            print(f"{article_number}番目の記事: ミッション表示なし")
            continue

        point_link = page.locator('xpath=//*[@id="mission-completed"]/a')
        next_article = page.locator(
            'xpath=//*[@id="mission-next-article-button"]/a/span'
        )
        deadline = time.monotonic() + conf["TIMEOUT"]
        while time.monotonic() < deadline:
            if point_link.is_visible():
                point_link.click()

                close_ad = page.locator(
                    'xpath=//*[@id="gn_interstitial_close_icon"]'
                )
                try:
                    close_ad.wait_for(state="visible", timeout=5000)
                except PlaywrightTimeoutError:
                    pass
                else:
                    close_ad.click()

                claim_point = page.locator(
                    "xpath=/html/body/div[1]/div/div[3]/div/section/"
                    "section[1]/div[3]/ul/li/div[2]/a"
                )
                claim_point.wait_for(state="visible", timeout=timeout_ms)
                claim_point.click()
                print("ポイント獲得処理を完了しました。")
                point_claimed = True
                if not continue_after_claim:
                    return True
                break
            if next_article.is_visible():
                break
            page.wait_for_timeout(250)
        else:
            print(
                f"{article_number}番目の記事: "
                "ミッションの完了状態を確認できませんでした。"
            )
    return point_claimed


def prepare_article_for_mission(
    page: Page, article_number: int, timeout_ms: int
) -> bool:
    naruhodo_button = page.locator(
        '#reaction-icon-container button[data-ratid="MainArticle_reactions_naruhodo"]'
    )
    try:
        naruhodo_button.wait_for(state="visible", timeout=timeout_ms)
    except PlaywrightTimeoutError:
        print(f"{article_number}番目の記事: 「なるほど」ボタンが見つかりませんでした。")
    else:
        button_classes = (naruhodo_button.get_attribute("class") or "").split()
        if "is-active" in button_classes:
            return True

        naruhodo_button.scroll_into_view_if_needed()
        naruhodo_button.click(timeout=timeout_ms)
        print(f"{article_number}番目の記事で「なるほど」を押しました。")

    page.evaluate(
        "() => {"
        "window.scrollBy(0, document.body.scrollHeight);"
        "window.scrollTo(0, document.body.scrollHeight);"
        "}"
    )
    reaction_container = page.locator("#reaction-icon-container")
    if reaction_container.is_visible():
        try:
            reaction_container.scroll_into_view_if_needed(timeout=timeout_ms)
        except PlaywrightTimeoutError:
            print(
                f"{article_number}番目の記事: "
                "リアクション領域へスクロールできませんでした。"
            )
    else:
        print(
            f"{article_number}番目の記事: "
            "リアクション領域が非表示のため、スクロールをスキップします。"
        )
    return False


def navigate_to_last_article_page(
    page: Page, article_url: str, article_number: int, timeout_ms: int
) -> None:
    page.goto(
        urljoin(page.url, article_url),
        wait_until="domcontentloaded",
        timeout=timeout_ms,
    )
    page_links = page.locator(".pager .pager3_page-number a")
    if not page_links.count():
        return

    last_page_href = page_links.last.get_attribute("href")
    if last_page_href is None:
        raise RuntimeError("記事の最終ページURLを取得できませんでした。")

    page_numbers = parse_qs(urlsplit(last_page_href).query).get("p")
    if not page_numbers:
        raise RuntimeError("記事の最終ページ番号を取得できませんでした。")
    if int(page_numbers[-1]) <= 1:
        return

    last_page_url = urljoin(page.url, last_page_href)
    if last_page_url != page.url:
        page.goto(
            last_page_url,
            wait_until="domcontentloaded",
            timeout=timeout_ms,
        )
        print(f"{article_number}番目の記事を最終ページへ移動しました。")


def main() -> None:
    article_conf = argument()
    if article_conf is None:
        return

    conf = load_config()
    state_file = BASE_DIR / conf["STORAGE_STATE_FILE"]
    if not state_file.exists():
        subprocess.run(
            [sys.executable, str(BASE_DIR / "infoseekLogin.py")],
            cwd=BASE_DIR,
            check=True,
        )

    with sync_playwright() as playwright:
        browser, context, page = urlOpen.url_open(
            playwright, conf, storage_state=str(state_file)
        )
        try:
            timeout_ms = int(conf["TIMEOUT"] * 1000)
            print("START")
            categories = (
                CATEGORIES
                if article_conf.get("all_categories")
                else (article_conf["category"],)
            )
            for category_number, category in enumerate(categories):
                if category_number:
                    page.goto(
                        conf["WEB_URL"],
                        wait_until="domcontentloaded",
                        timeout=timeout_ms,
                    )

                ranking_link = page.locator(
                    'xpath=//*[@id="ranking-category-all"]/div[2]/a'
                )
                ranking_link.wait_for(state="visible", timeout=timeout_ms)
                ranking_link.click()
                page.get_by_role("link", name=category, exact=True).first.click()

                point_claimed = process_category(
                    page,
                    conf,
                    article_conf,
                    category,
                    timeout_ms,
                    continue_after_claim=article_conf.get("all_categories", False),
                )
                if point_claimed and not article_conf.get("all_categories"):
                    return
        finally:
            context.close()
            browser.close()


if __name__ == "__main__":
    main()
