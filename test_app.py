import unittest
from unittest.mock import patch
import app

class TestApp(unittest.TestCase):
    def setUp(self):
        # Configure app for testing
        app.app.config['TESTING'] = True
        self.client = app.app.test_client()
        # Store original blog_posts
        self.original_blog_posts = app.blog_posts[:]

    def tearDown(self):
        # Restore original blog_posts
        app.blog_posts = self.original_blog_posts

    @patch('app.save_blog_posts')
    def test_delete_invalid_post_id(self, mock_save):
        # Set up dummy blog posts
        app.blog_posts = [{'title': 'Post 1', 'content': 'Content 1'}]

        # Test deleting an out-of-bounds index
        response = self.client.post('/delete/999')

        # Verify redirect
        self.assertEqual(response.status_code, 302)
        self.assertTrue(response.location.endswith('/read'))

        # Verify blog_posts is unchanged
        self.assertEqual(len(app.blog_posts), 1)

        # Verify save_blog_posts wasn't called
        mock_save.assert_not_called()

    @patch('app.save_blog_posts')
    def test_delete_valid_post_id(self, mock_save):
        # Set up dummy blog posts
        app.blog_posts = [{'title': 'Post 1', 'content': 'Content 1'}, {'title': 'Post 2', 'content': 'Content 2'}]

        # Test deleting a valid index
        response = self.client.post('/delete/1')

        # Verify redirect
        self.assertEqual(response.status_code, 302)
        self.assertTrue(response.location.endswith('/read'))

        # Verify blog_posts was modified
        self.assertEqual(len(app.blog_posts), 1)
        self.assertEqual(app.blog_posts[0]['title'], 'Post 1')

        # Verify save_blog_posts was called with updated blog_posts
        mock_save.assert_called_once_with(app.blog_posts)

if __name__ == '__main__':
    unittest.main()
