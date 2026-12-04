import unittest
from unittest.mock import Mock, patch

from playwright.sync_api import TimeoutError as PlaywrightTimeoutError

from infoseek import prepare_article_for_mission, process_category


class PrepareArticleForMissionTests(unittest.TestCase):
    def setUp(self) -> None:
        self.events: list[str] = []
        self.button = Mock()
        self.button.wait_for.side_effect = lambda **kwargs: self.events.append(
            "wait"
        )
        self.button.get_attribute.return_value = "reaction-icon -naruhodo"
        self.button.scroll_into_view_if_needed.side_effect = lambda: self.events.append(
            "button-scroll"
        )
        self.button.click.side_effect = lambda **kwargs: self.events.append("click")
        self.reaction_container = Mock()
        self.reaction_container.count.return_value = 1
        self.reaction_container.scroll_into_view_if_needed.side_effect = lambda: (
            self.events.append("reaction-scroll")
        )
        self.page = Mock()
        self.page.locator.side_effect = lambda selector: (
            self.reaction_container
            if selector == "#reaction-icon-container"
            else self.button
        )
        self.page.evaluate.side_effect = lambda script: self.events.append(
            "page-scroll"
        )

    def test_clicks_naruhodo_then_returns_to_reactions_after_scrolling_to_end(
        self,
    ) -> None:
        prepare_article_for_mission(self.page, 1, 1000)

        self.assertEqual(
            self.events[:4], ["wait", "button-scroll", "click", "page-scroll"]
        )
        self.assertEqual(self.events[-1], "reaction-scroll")
        self.assertEqual(self.events.count("page-scroll"), 1)
        self.button.click.assert_called_once_with(timeout=1000)
        self.reaction_container.scroll_into_view_if_needed.assert_called_once_with()

    def test_skips_already_active_naruhodo_reaction(self) -> None:
        self.button.get_attribute.return_value = (
            "reaction-icon -naruhodo js-reaction-icon is-disabled is-active"
        )

        already_pressed = prepare_article_for_mission(self.page, 1, 1000)

        self.assertTrue(already_pressed)
        self.button.wait_for.assert_called_once_with(state="visible", timeout=1000)
        self.button.click.assert_not_called()
        self.page.evaluate.assert_not_called()
        self.reaction_container.scroll_into_view_if_needed.assert_not_called()

    @patch("infoseek.prepare_article_for_mission", side_effect=[True, False])
    @patch("infoseek.navigate_to_last_article_page")
    def test_moves_to_next_article_when_reaction_is_already_active(
        self, _navigate: Mock, _prepare: Mock
    ) -> None:
        page = Mock()
        article_link = Mock()
        article_link.get_attribute.return_value = "/article"
        mission_window = Mock()
        mission_window.wait_for.side_effect = PlaywrightTimeoutError("not shown")
        page.locator.side_effect = [article_link, article_link, mission_window]

        process_category(
            page,
            {"TIMEOUT": 1},
            {"start_article": 1, "end_article": 2},
            "ライフ",
            1000,
            continue_after_claim=False,
        )

        self.assertEqual(page.locator.call_count, 3)
        self.assertEqual(
            page.locator.call_args_list[-1].args[0],
            'xpath=//*[@id="mission-window-during"]/div[1]/p[1]',
        )

    def test_scrolls_even_when_naruhodo_button_is_missing(self) -> None:
        self.button.wait_for.side_effect = PlaywrightTimeoutError("not found")

        prepare_article_for_mission(self.page, 1, 1000)

        self.button.wait_for.assert_called_once_with(state="visible", timeout=1000)
        self.assertEqual(self.events[0], "page-scroll")
        self.assertEqual(self.events[-1], "reaction-scroll")
        self.assertEqual(self.events.count("page-scroll"), 1)
        self.button.click.assert_not_called()
        self.reaction_container.scroll_into_view_if_needed.assert_called_once_with()


if __name__ == "__main__":
    unittest.main()
