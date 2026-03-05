import unittest
from app import app
import io
import os
import shutil
import tempfile

class AppTestCase(unittest.TestCase):
    def setUp(self):
        # Create a temporary directory for uploads
        self.test_dir = tempfile.mkdtemp()
        app.config['UPLOAD_FOLDER'] = self.test_dir
        app.config['TESTING'] = True
        self.client = app.test_client()

    def tearDown(self):
        # Remove the directory after the test
        shutil.rmtree(self.test_dir)

    def test_upload_image_success(self):
        # Create a dummy image file
        data = {
            'image': (io.BytesIO(b'dummy image content'), 'test_image.png')
        }
        response = self.client.post('/upload_image', data=data, content_type='multipart/form-data')
        self.assertEqual(response.status_code, 200)
        json_data = response.get_json()
        self.assertIn('location', json_data)
        self.assertTrue(json_data['location'].startswith('/static/uploads/'))

        # Verify file was actually created
        filename = json_data['location'].split('/')[-1]
        self.assertTrue(os.path.exists(os.path.join(self.test_dir, filename)))

    def test_upload_image_no_file(self):
        # Sending POST request without any file
        response = self.client.post('/upload_image')
        self.assertEqual(response.status_code, 200)
        json_data = response.get_json()
        self.assertEqual(json_data, {'error': 'No image found'})

    def test_upload_image_empty_filename(self):
        # Sending POST request with an empty filename
        data = {
            'image': (io.BytesIO(b''), '')
        }
        response = self.client.post('/upload_image', data=data, content_type='multipart/form-data')
        self.assertEqual(response.status_code, 200)
        json_data = response.get_json()
        self.assertEqual(json_data, {'error': 'No image found'})

if __name__ == '__main__':
    unittest.main()
