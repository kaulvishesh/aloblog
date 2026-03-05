import pytest
import os
import tempfile
from io import BytesIO
from app import app

@pytest.fixture
def client():
    app.config['TESTING'] = True
    with tempfile.TemporaryDirectory() as temp_dir:
        app.config['UPLOAD_FOLDER'] = temp_dir
        with app.test_client() as client:
            yield client

def test_upload_image_success(client):
    data = {
        'image': (BytesIO(b"fake image data"), 'test_image.png')
    }
    response = client.post('/upload_image', data=data, content_type='multipart/form-data')
    assert response.status_code == 200
    json_data = response.get_json()
    assert 'location' in json_data
    assert json_data['location'].startswith('/static/uploads/')
    assert json_data['location'].endswith('.png')

    filename = json_data['location'].split('/')[-1]
    saved_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
    assert os.path.exists(saved_path)

def test_upload_image_no_image_in_request(client):
    response = client.post('/upload_image', data={}, content_type='multipart/form-data')
    assert response.status_code == 200
    json_data = response.get_json()
    assert 'error' in json_data
    assert json_data['error'] == 'No image found'

def test_upload_image_empty_filename(client):
    data = {
        'image': (BytesIO(b""), '')
    }
    response = client.post('/upload_image', data=data, content_type='multipart/form-data')
    assert response.status_code == 200
    json_data = response.get_json()
    assert 'error' in json_data
    assert json_data['error'] == 'No image found'

def test_upload_image_invalid_extension(client):
    data = {
        'image': (BytesIO(b"fake script data"), 'test_script.py')
    }
    response = client.post('/upload_image', data=data, content_type='multipart/form-data')
    assert response.status_code == 200
    json_data = response.get_json()
    assert 'error' in json_data
    assert json_data['error'] == 'Invalid file type'

def test_upload_image_exception(client, monkeypatch):
    data = {
        'image': (BytesIO(b"fake image data"), 'test_image.png')
    }

    import werkzeug.datastructures
    def mock_save(*args, **kwargs):
        raise IOError("Disk full")

    monkeypatch.setattr(werkzeug.datastructures.FileStorage, 'save', mock_save)

    response = client.post('/upload_image', data=data, content_type='multipart/form-data')
    assert response.status_code == 200
    json_data = response.get_json()
    assert 'error' in json_data
    assert 'Disk full' in json_data['error']
