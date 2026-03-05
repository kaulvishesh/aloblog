import pytest
import app
import json

@pytest.fixture
def client(tmpdir, monkeypatch):
    test_file = tmpdir.join("test_blog_posts.json")
    monkeypatch.setattr(app, "BLOG_FILE", str(test_file))

    # Initialize some mock data
    app.blog_posts = [
        {'title': 'First Post', 'content': 'Content 1'},
        {'title': 'Second Post', 'content': 'Content 2'}
    ]

    app.app.config['TESTING'] = True
    with app.app.test_client() as client:
        yield client

def test_delete_post_success(client):
    # There are initially 2 posts
    assert len(app.blog_posts) == 2

    # Delete the first post (index 0)
    response = client.post('/delete/0')

    # Check redirect to read
    assert response.status_code == 302
    assert response.location == '/read'

    # Check that the post is deleted
    assert len(app.blog_posts) == 1
    assert app.blog_posts[0]['title'] == 'Second Post'

    # Check that it was saved to the file
    with open(app.BLOG_FILE, 'r') as f:
        saved_posts = json.load(f)
    assert len(saved_posts) == 1
    assert saved_posts[0]['title'] == 'Second Post'

def test_delete_post_out_of_bounds(client):
    # Try deleting an invalid index
    response = client.post('/delete/5')

    # Redirects to read but does not delete anything
    assert response.status_code == 302
    assert response.location == '/read'
    assert len(app.blog_posts) == 2

def test_delete_post_invalid_method(client):
    # Try GET method instead of POST
    response = client.get('/delete/0')
    assert response.status_code == 405 # Method Not Allowed
    assert len(app.blog_posts) == 2
