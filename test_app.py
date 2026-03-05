import unittest
from unittest.mock import mock_open, patch, MagicMock
import tempfile
import os
import json

import app

class TestAppSaveBlogPosts(unittest.TestCase):

    def setUp(self):
        # Save the original BLOG_FILE to restore it after tests
        self.original_blog_file = app.BLOG_FILE

    def tearDown(self):
        # Restore the original BLOG_FILE
        app.BLOG_FILE = self.original_blog_file

    @patch('app.json.dump')
    def test_save_blog_posts_mocked(self, mock_json_dump):
        # Test saving blog posts using mocks for open and json.dump
        posts = [{'title': 'Test Post', 'content': 'Test Content'}]
        m_open = mock_open()

        with patch('builtins.open', m_open):
            app.save_blog_posts(posts)

        m_open.assert_called_once_with(self.original_blog_file, 'w')
        # Check that json.dump was called with the posts list and the mock file handle
        mock_json_dump.assert_called_once_with(posts, m_open())

    def test_save_blog_posts_temp_file(self):
        # Test saving blog posts by writing to an actual temporary file
        posts = [
            {'title': 'Temp File Post', 'content': 'Temp content', 'font_family': 'Arial', 'background_color': '#ffffff'},
            {'title': 'Another Post', 'content': 'More content'}
        ]

        # Create a temporary file
        fd, temp_path = tempfile.mkstemp()
        os.close(fd) # Close it so save_blog_posts can write to it

        try:
            # Override BLOG_FILE with the temporary file
            app.BLOG_FILE = temp_path

            # Call the function
            app.save_blog_posts(posts)

            # Read back the file to verify the contents
            with open(temp_path, 'r') as f:
                saved_posts = json.load(f)

            self.assertEqual(saved_posts, posts)

        finally:
            # Clean up the temporary file
            if os.path.exists(temp_path):
                os.remove(temp_path)

if __name__ == '__main__':
    unittest.main()
