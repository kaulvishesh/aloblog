import pytest
from app import app, blog_posts

@pytest.fixture
def client():
    app.config['TESTING'] = True
    with app.test_client() as client:
        yield client

def test_read_route_empty(client):
    # Setup
    blog_posts.clear()

    # Action
    response = client.get('/read')

    # Assert
    assert response.status_code == 200
    assert b"Read Blogs - AloBlog" in response.data
    assert b"No blogs posted yet." in response.data

def test_read_route_with_posts(client):
    # Setup
    blog_posts.clear()
    blog_posts.append({
        'title': 'Test Post 1',
        'content': 'Test Content 1',
        'font_family': 'Arial',
        'background_color': '#ffffff'
    })
    blog_posts.append({
        'title': 'Test Post 2',
        'content': 'Test Content 2',
        'font_family': 'Helvetica',
        'background_color': '#eeeeee'
    })

    # Action
    response = client.get('/read')

    # Assert
    assert response.status_code == 200
    assert b"Read Blogs - AloBlog" in response.data
    assert b"Test Post 1" in response.data
    assert b"Test Content 1" in response.data
    assert b"Test Post 2" in response.data
    assert b"Test Content 2" in response.data

    # Check that "No blogs posted yet" is not displayed
    assert b"No blogs posted yet." not in response.data
