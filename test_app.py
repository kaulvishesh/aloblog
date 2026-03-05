import unittest
import os
import tempfile
import json
from io import BytesIO
import app

class FlaskAppTests(unittest.TestCase):
    def setUp(self):
        self.upload_dir = tempfile.TemporaryDirectory()
        app.app.config["UPLOAD_FOLDER"] = self.upload_dir.name

        # Create a temporary file to act as the blog database
        self.db_fd, app.BLOG_FILE = tempfile.mkstemp()

        # Reset the in-memory blog posts
        app.blog_posts = []

        app.app.config['TESTING'] = True
        self.client = app.app.test_client()

    def tearDown(self):
        self.upload_dir.cleanup()

        os.close(self.db_fd)
        os.unlink(app.BLOG_FILE)
        app.blog_posts = []

    def test_index_redirect(self):
        response = self.client.get('/')
        self.assertEqual(response.status_code, 302)
        self.assertTrue('/write' in response.headers.get('Location'))

    def test_write_get(self):
        response = self.client.get('/write')
        self.assertEqual(response.status_code, 200)

    def test_write_post(self):
        response = self.client.post('/write', data={
            'title': 'Test Title',
            'content': 'Test Content',
            'font_family': 'Arial',
            'background_color': '#ffffff'
        })
        self.assertEqual(response.status_code, 302)
        self.assertTrue('/read' in response.headers.get('Location'))

        # Verify in memory
        self.assertEqual(len(app.blog_posts), 1)
        self.assertEqual(app.blog_posts[0]['title'], 'Test Title')

        # Verify on disk
        with open(app.BLOG_FILE, 'r') as f:
            data = json.load(f)
            self.assertEqual(len(data), 1)
            self.assertEqual(data[0]['title'], 'Test Title')

    def test_read_get(self):
        app.blog_posts.append({
            'title': 'Existing Title',
            'content': 'Existing Content',
            'font_family': 'Arial',
            'background_color': '#ffffff'
        })
        response = self.client.get('/read')
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'Existing Title', response.data)

    def test_view_post_valid(self):
        app.blog_posts.append({
            'title': 'View Title',
            'content': 'View Content',
            'font_family': 'Arial',
            'background_color': '#ffffff'
        })
        response = self.client.get('/view/0')
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'View Title', response.data)

    def test_view_post_invalid(self):
        response = self.client.get('/view/999')
        self.assertEqual(response.status_code, 302)
        self.assertTrue('/read' in response.headers.get('Location'))

    def test_edit_post_get_valid(self):
        app.blog_posts.append({
            'title': 'Edit Title',
            'content': 'Edit Content',
            'font_family': 'Arial',
            'background_color': '#ffffff'
        })
        response = self.client.get('/edit/0')
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'Edit Title', response.data)

    def test_edit_post_get_invalid(self):
        response = self.client.get('/edit/999')
        self.assertEqual(response.status_code, 302)
        self.assertTrue('/read' in response.headers.get('Location'))

    def test_edit_post_post(self):
        app.blog_posts.append({
            'title': 'Old Title',
            'content': 'Old Content',
            'font_family': 'Arial',
            'background_color': '#ffffff'
        })
        response = self.client.post('/edit/0', data={
            'title': 'New Title',
            'content': 'New Content',
            'font_family': 'Roboto',
            'background_color': '#000000'
        })
        self.assertEqual(response.status_code, 302)
        self.assertTrue('/read' in response.headers.get('Location'))
        self.assertEqual(app.blog_posts[0]['title'], 'New Title')
        self.assertEqual(app.blog_posts[0]['content'], 'New Content')

    def test_delete_post(self):
        app.blog_posts.append({
            'title': 'To Delete',
            'content': 'Content',
            'font_family': 'Arial',
            'background_color': '#ffffff'
        })
        response = self.client.post('/delete/0')
        self.assertEqual(response.status_code, 302)
        self.assertTrue('/read' in response.headers.get('Location'))
        self.assertEqual(len(app.blog_posts), 0)

    def test_delete_post_invalid(self):
        response = self.client.post('/delete/999')
        self.assertEqual(response.status_code, 302)
        self.assertTrue('/read' in response.headers.get('Location'))

    def test_upload_image_success(self):
        data = {
            'image': (BytesIO(b'my file contents'), 'test.png')
        }
        response = self.client.post('/upload_image', data=data, content_type='multipart/form-data')
        self.assertEqual(response.status_code, 200)
        response_data = json.loads(response.data)
        self.assertIn('location', response_data)
        self.assertTrue(response_data['location'].endswith('.png'))

    def test_upload_image_no_image(self):
        response = self.client.post('/upload_image')
        self.assertEqual(response.status_code, 200)
        response_data = json.loads(response.data)
        self.assertIn('error', response_data)
        self.assertEqual(response_data['error'], 'No image found')


    def test_load_blog_posts_no_file(self):
        # Temporarily move BLOG_FILE to ensure it doesn't exist
        old_blog_file = app.BLOG_FILE
        app.BLOG_FILE = 'non_existent_file.json'
        posts = app.load_blog_posts()
        self.assertEqual(posts, [])
        app.BLOG_FILE = old_blog_file

    def test_upload_image_save_exception(self):
        from unittest.mock import patch
        with patch('werkzeug.datastructures.FileStorage.save', side_effect=Exception('Test Exception')):
            data = {
                'image': (BytesIO(b'my file contents'), 'test.png')
            }
            response = self.client.post('/upload_image', data=data, content_type='multipart/form-data')
            self.assertEqual(response.status_code, 200)
            response_data = json.loads(response.data)
            self.assertIn('error', response_data)
            self.assertEqual(response_data['error'], 'Test Exception')

if __name__ == '__main__':
    unittest.main()

# A dummy block just to trigger coverage on app.run if we really want to, but standard practice is ignoring it.
