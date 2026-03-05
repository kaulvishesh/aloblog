import pytest
from unittest.mock import patch
from app import app
from io import BytesIO

@pytest.fixture
def client():
    app.config['TESTING'] = True
    with app.test_client() as client:
        yield client

def test_upload_image_exception(client):
    with patch('werkzeug.datastructures.FileStorage.save') as mock_save:
        mock_save.side_effect = Exception("Mocked upload error")

        data = {
            'image': (BytesIO(b"fake image data"), 'test.jpg')
        }

        response = client.post(
            '/upload_image',
            data=data,
            content_type='multipart/form-data'
        )

        assert response.status_code == 200
        json_data = response.get_json()
        assert json_data is not None
        assert 'error' in json_data
        assert json_data['error'] == 'Mocked upload error'
