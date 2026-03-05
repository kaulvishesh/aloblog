import unittest
from unittest.mock import patch, mock_open
import json
import app

class TestApp(unittest.TestCase):
    @patch('os.path.exists')
    def test_load_blog_posts_file_does_not_exist(self, mock_exists):
        mock_exists.return_value = False
        result = app.load_blog_posts()
        self.assertEqual(result, [])
        mock_exists.assert_called_once_with(app.BLOG_FILE)

    @patch('os.path.exists')
    @patch('builtins.open', new_callable=mock_open, read_data='[{"title": "Test Post", "content": "This is a test."}]')
    def test_load_blog_posts_file_exists_valid_json(self, mock_file, mock_exists):
        mock_exists.return_value = True
        result = app.load_blog_posts()
        expected = [{"title": "Test Post", "content": "This is a test."}]
        self.assertEqual(result, expected)
        mock_exists.assert_called_once_with(app.BLOG_FILE)
        mock_file.assert_called_once_with(app.BLOG_FILE, 'r')

    @patch('os.path.exists')
    @patch('builtins.open', new_callable=mock_open, read_data='invalid json')
    def test_load_blog_posts_file_exists_invalid_json(self, mock_file, mock_exists):
        mock_exists.return_value = True
        with self.assertRaises(json.JSONDecodeError):
            app.load_blog_posts()
        mock_exists.assert_called_once_with(app.BLOG_FILE)
        mock_file.assert_called_once_with(app.BLOG_FILE, 'r')

if __name__ == '__main__':
    unittest.main()
