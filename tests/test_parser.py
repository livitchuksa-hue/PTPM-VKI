import os
import unittest
from unittest.mock import patch, Mock

from src.parser import ForumParser
from src.database import DatabaseRepository

FIXTURE_PATH = os.path.join(os.path.dirname(__file__), "fixtures", "comments.html")


class TestParserHtml(unittest.TestCase):
    """Тесты парсера на сохранённом HTML-слепке (без сети)."""

    def setUp(self):
        self.parser = ForumParser()
        with open(FIXTURE_PATH, encoding="utf-8") as f:
            self.html = f.read()
        self.comments = self.parser.parse_html(self.html)

    def test_parse_extracts_all_comments(self):
        self.assertEqual(len(self.comments), 3)

    def test_parse_extracts_ids_names_and_messages(self):
        first = self.comments[0]
        self.assertEqual(first["id"], 101)
        self.assertEqual(first["name"], "ivan_2000")
        self.assertIn("статья", first["message"])

    def test_parse_preserves_inner_html_markup(self):
        first = self.parser.parse_html(self.html)[0]
        self.assertIn("<b>статья</b>", first["message"])

    def test_parse_extracts_data_comment_id_attribute(self):
        ids = {c["id"] for c in self.comments}
        self.assertEqual(ids, {101, 102, 103})


class TestParserPage(unittest.TestCase):
    """Тест parse_page: запрос через requests с заголовками."""

    def test_parse_page_sends_user_agent_header(self):
        with open(FIXTURE_PATH, encoding="utf-8") as f:
            html = f.read()
        mock_response = Mock()
        mock_response.text = html
        mock_response.raise_for_status = Mock()

        parser = ForumParser()
        with patch("src.parser.requests.get", return_value=mock_response) as mock_get:
            comments = parser.parse_page("https://forum.example.com/topic/1")

        mock_get.assert_called_once()
        _, kwargs = mock_get.call_args
        self.assertIn("User-Agent", kwargs["headers"])
        self.assertEqual(kwargs["headers"]["User-Agent"], parser.headers["User-Agent"])
        self.assertEqual(len(comments), 3)


class TestParserSaveToDb(unittest.TestCase):

    def setUp(self):
        self.parser = ForumParser()
        with open(FIXTURE_PATH, encoding="utf-8") as f:
            self.comments = self.parser.parse_html(f.read())
        self.repo = DatabaseRepository(":memory:")

    def tearDown(self):
        self.repo.close()

    def test_save_to_db_stores_all_comments(self):
        saved = self.parser.save_to_db(self.comments, self.repo)
        self.assertEqual(saved, 3)
        self.assertIsNotNone(self.repo.get_by_id(101))
        self.assertEqual(self.repo.get_by_name("maria_dev")[0]["id"], 102)

    def test_save_to_db_skips_duplicates(self):
        self.parser.save_to_db(self.comments, self.repo)
        saved = self.parser.save_to_db(self.comments, self.repo)
        self.assertEqual(saved, 0)


if __name__ == "__main__":
    unittest.main()
