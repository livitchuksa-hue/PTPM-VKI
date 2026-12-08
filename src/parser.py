import re

import requests
from bs4 import BeautifulSoup


class ForumParser:
    """Парсер комментариев форума: requests + BeautifulSoup."""

    DEFAULT_HEADERS = {
        "User-Agent": (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/124.0.0.0 Safari/537.36"
        ),
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
        "Accept-Language": "ru-RU,ru;q=0.9,en-US;q=0.8,en;q=0.7",
    }

    AUTHOR_SELECTORS = [".author", ".username", ".login", ".user-name", "a.user", ".post-author"]
    MESSAGE_SELECTORS = [".message", ".comment-text", ".post-content", ".content", ".text"]

    def __init__(self, headers: dict = None, timeout: int = 10):
        self.headers = headers or dict(self.DEFAULT_HEADERS)
        self.timeout = timeout

    def parse_page(self, url: str) -> list:
        response = requests.get(url, headers=self.headers, timeout=self.timeout)
        response.raise_for_status()
        return self.parse_html(response.text)

    def parse_html(self, html: str) -> list:
        soup = BeautifulSoup(html, "lxml")
        comments = []
        for element in self._find_comment_elements(soup):
            comment = self._parse_comment(element)
            if comment is not None:
                comments.append(comment)
        return comments

    def save_to_db(self, parsed_data: list, repository) -> int:
        saved = 0
        for item in parsed_data:
            try:
                if repository.add(item["id"], item["name"], item["message"]):
                    saved += 1
            except ValueError:
                continue
        return saved

    def _find_comment_elements(self, soup):
        selectors = [
            "[data-comment-id]",
            "[id^='comment-']",
            "[id^='post-']",
            ".comment",
            "article.comment",
            ".post",
        ]
        seen = set()
        elements = []
        for selector in selectors:
            for el in soup.select(selector):
                if id(el) not in seen:
                    seen.add(id(el))
                    elements.append(el)
        return elements

    def _extract_id(self, element) -> int:
        data_id = element.get("data-comment-id")
        if data_id and str(data_id).isdigit():
            return int(data_id)
        element_id = element.get("id", "")
        match = re.search(r"(\d+)", element_id)
        if match:
            return int(match.group(1))
        return None

    def _extract_name(self, element) -> str:
        for selector in self.AUTHOR_SELECTORS:
            tag = element.select_one(selector)
            if tag:
                name = tag.get_text(strip=True)
                if name:
                    return name
        return "unknown"

    def _extract_message(self, element) -> str:
        for selector in self.MESSAGE_SELECTORS:
            tag = element.select_one(selector)
            if tag:
                return tag.decode_contents().strip()
        return element.decode_contents().strip()

    def _parse_comment(self, element):
        comment_id = self._extract_id(element)
        if comment_id is None:
            return None
        return {
            "id": comment_id,
            "name": self._extract_name(element),
            "message": self._extract_message(element),
        }
