import pytest
from app import app, blog_posts

@pytest.fixture
def client():
    app.config['TESTING'] = True
    with app.test_client() as client:
        yield client

def test_view_post_invalid_id(client):
    """Test that viewing an invalid post ID redirects to the read page."""
    invalid_id = 999
    # Ensure invalid_id is out of bounds
    assert invalid_id >= len(blog_posts)

    response = client.get(f'/view/{invalid_id}')
    assert response.status_code == 302
    assert response.headers['Location'] == '/read'
