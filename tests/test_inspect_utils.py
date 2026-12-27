import unittest

from datacamp_downloader.inspect_utils import format_inspect_report, matching_paths, _walk_keys


class TestInspectUtils(unittest.TestCase):
    def test_interesting_fields_highlighted(self):
        course = {
            "title": "Intro",
            "description": "Course overview text",
            "chapters": [
                {
                    "number": 1,
                    "title": "Ch1",
                    "description": "Chapter summary here",
                    "slides_link": "https://example.com/slides.pdf",
                }
            ],
        }
        report = format_inspect_report(1, course)
        self.assertIn("Course overview", report)
        self.assertIn("Chapter summary", report)
        self.assertIn("slides_link", report)

    def test_matching_paths(self):
        paths = _walk_keys({"ai_hint_enabled": True, "id": 1})
        matched = matching_paths(paths)
        self.assertTrue(any("ai_hint" in p for p, _ in matched))


if __name__ == "__main__":
    unittest.main()
