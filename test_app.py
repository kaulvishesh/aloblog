import pytest
from app import app, blog_posts

@pytest.fixture
def client():
    app.config['TESTING'] = True
    with app.test_client() as client:
        yield client

def test_edit_invalid_post_id_get(client):
    invalid_id = len(blog_posts) + 999
    response = client.get(f'/edit/{invalid_id}')
    assert response.status_code == 302
    assert response.location == '/read'

def test_edit_invalid_post_id_post(client):
    invalid_id = len(blog_posts) + 999
    response = client.post(f'/edit/{invalid_id}', data={
        'title': 'New Title',
        'content': 'New Content'
    })
    assert response.status_code == 302
    assert response.location == '/read'

def test_edit_negative_post_id_get(client):
    response = client.get('/edit/-1')
    # werkzeug's `<int:post_id>` does not match negative numbers.
    # Therefore, we expect a 404 response from Flask.
    assert response.status_code == 404
