import unittest
from app import clean_html, app

class TestSanitization(unittest.TestCase):
    def setUp(self):
        app.testing = True
        self.app = app.test_client()

    def test_clean_html_removes_scripts(self):
        dirty_html = '<script>alert("XSS")</script><p>Safe text</p>'
        cleaned = clean_html(dirty_html)
        self.assertNotIn('<script>', cleaned)
        self.assertIn('&lt;script&gt;', cleaned)
        self.assertIn('<p>Safe text</p>', cleaned)

    def test_clean_html_allows_styles(self):
        safe_styled_html = '<p style="color: red;">Colored text</p>'
        cleaned = clean_html(safe_styled_html)
        self.assertIn('<p style="color: red;">Colored text</p>', cleaned)

    def test_clean_html_allows_images(self):
        img_html = '<img src="test.jpg" alt="test">'
        cleaned = clean_html(img_html)
        self.assertTrue('<img src="test.jpg" alt="test">' in cleaned or '<img alt="test" src="test.jpg">' in cleaned)

    def test_clean_html_allows_data_images(self):
        img_html = '<img src="data:image/png;base64,iVBORw0KGgo=" alt="test">'
        cleaned = clean_html(img_html)
        self.assertTrue('src="data:image/png;base64,iVBORw0KGgo="' in cleaned)

    def test_clean_html_allows_headers(self):
        header_html = '<h4>Header 4</h4>'
        cleaned = clean_html(header_html)
        self.assertIn('<h4>Header 4</h4>', cleaned)

if __name__ == '__main__':
    unittest.main()
