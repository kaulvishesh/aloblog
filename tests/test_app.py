import pytest
from app import app, blog_posts, save_blog_posts
import json
import os

@pytest.fixture
def client():
    app.config['TESTING'] = True
    with app.test_client() as client:
        yield client

from unittest.mock import patch

@pytest.fixture(autouse=True)
def setup_teardown():
    # Setup: Create some dummy data
    original_posts = list(blog_posts)

    # We add a dummy post to ensure we have something to edit
    blog_posts.clear()
    blog_posts.append({
        'title': 'Test Title',
        'content': 'Test Content',
        'font_family': 'Arial',
        'background_color': '#ffffff'
    })

    # Mock the save_blog_posts function to avoid writing to disk during tests
    with patch('app.save_blog_posts') as mock_save:
        yield mock_save

    # Teardown: Restore original data
    blog_posts.clear()
    blog_posts.extend(original_posts)

def test_edit_post_get_valid(client):
    """Test getting the edit form for an existing post."""
    response = client.get('/edit/0')
    assert response.status_code == 200
    assert b'Test Title' in response.data
    assert b'Test Content' in response.data

def test_edit_post_get_invalid(client):
    """Test getting the edit form for a non-existing post redirects."""
    response = client.get('/edit/999')
    assert response.status_code == 302
    assert response.location.endswith('/read')

    response = client.get('/edit/-1')
    assert response.status_code == 404

def test_edit_post_post_valid(client):
    """Test updating an existing post via POST."""
    data = {
        'title': 'Updated Title',
        'content': 'Updated Content',
        'font_family': 'Roboto',
        'background_color': '#000000'
    }
    response = client.post('/edit/0', data=data)

    assert response.status_code == 302
    assert response.location.endswith('/read')

    # Verify the data was updated in memory
    assert len(blog_posts) == 1
    assert blog_posts[0]['title'] == 'Updated Title'
    assert blog_posts[0]['content'] == 'Updated Content'
    assert blog_posts[0]['font_family'] == 'Roboto'
    assert blog_posts[0]['background_color'] == '#000000'

def test_edit_post_post_invalid(client):
    """Test updating a non-existing post via POST redirects and doesn't crash."""
    data = {
        'title': 'Updated Title',
        'content': 'Updated Content',
        'font_family': 'Roboto',
        'background_color': '#000000'
    }
    response = client.post('/edit/999', data=data)

    assert response.status_code == 302
    assert response.location.endswith('/read')

    # Verify original data wasn't modified because post ID 999 doesn't exist
    assert len(blog_posts) == 1
    assert blog_posts[0]['title'] == 'Test Title'
    assert blog_posts[0]['content'] == 'Test Content'
