import unittest
from unittest.mock import patch

from tools import tavily_tool


class TavilyToolTests(unittest.TestCase):
    def test_returns_valid_source_links_for_the_report(self):
        response = {
            "results": [
                {
                    "title": "Destination guide",
                    "url": "https://example.com/guide",
                    "content": "Things to do in the destination.",
                },
                {
                    "title": "Invalid source",
                    "url": "javascript:alert(1)",
                    "content": "This URL should not be cited.",
                },
            ]
        }

        with patch.object(tavily_tool.client, "search", return_value=response):
            result = tavily_tool.tavily_search("destination activities")

        self.assertEqual(
            result["sources"],
            [{"title": "Destination guide", "url": "https://example.com/guide"}],
        )
        self.assertIn("https://example.com/guide", result["content"])
        self.assertNotIn("javascript:", result["content"])


if __name__ == "__main__":
    unittest.main()
