import pytest
from app import app
from unittest.mock import patch

@pytest.fixture
def client():
    app.config['TESTING'] = True
    with app.test_client() as client:
        yield client

def test_view_post_valid_id(client):
    """Test viewing an existing blog post."""
    mock_posts = [
        {'title': 'Test Title 1', 'content': 'Test Content 1', 'font_family': 'Arial', 'background_color': '#ffffff'}
    ]
    with patch('app.blog_posts', mock_posts):
        response = client.get('/view/0')
        assert response.status_code == 200
        assert b'Test Title 1' in response.data
        assert b'Test Content 1' in response.data

def test_view_post_invalid_id(client):
    """Test viewing a non-existent blog post redirects to read page."""
    mock_posts = [
        {'title': 'Test Title 1', 'content': 'Test Content 1', 'font_family': 'Arial', 'background_color': '#ffffff'}
    ]
    with patch('app.blog_posts', mock_posts):
        response = client.get('/view/999')
        assert response.status_code == 302
        assert response.location == '/read'
