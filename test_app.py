import pytest
import os
import json
from app import app, BLOG_FILE, USERS_FILE, blog_posts, users

@pytest.fixture
def client():
    app.config['TESTING'] = True
    app.secret_key = 'test_secret_key'

    # Backup original files and variables
    global blog_posts, users
    original_blog_posts = list(blog_posts)
    original_users = dict(users)

    blog_posts.clear()
    users.clear()

    with app.test_client() as client:
        yield client

    # Restore original state
    blog_posts.clear()
    blog_posts.extend(original_blog_posts)
    users.clear()
    users.update(original_users)

def test_register_and_login(client):
    # Test Registration
    response = client.post('/register', data={'username': 'testuser', 'password': 'testpassword'}, follow_redirects=True)
    assert b'Registration successful' in response.data

    # Test Login
    response = client.post('/login', data={'username': 'testuser', 'password': 'testpassword'}, follow_redirects=True)
    assert b'Logged in successfully' in response.data
    assert b'testuser' in response.data

def test_unauthorized_access(client):
    # Access write page without login
    response = client.get('/write', follow_redirects=True)
    assert b'Please log in to write a post' in response.data

    # Add a dummy post for delete/edit tests
    blog_posts.append({
        'title': 'Test Post',
        'content': 'Content',
        'font_family': 'Arial',
        'background_color': '#fff',
        'author': 'otheruser'
    })

    # Attempt delete without login
    response = client.post('/delete/0', follow_redirects=True)
    assert b'Please log in to delete a post' in response.data

    # Attempt edit without login
    response = client.get('/edit/0', follow_redirects=True)
    assert b'Please log in to edit a post' in response.data

def test_authorized_actions(client):
    # Login
    client.post('/register', data={'username': 'testuser', 'password': 'testpassword'})
    client.post('/login', data={'username': 'testuser', 'password': 'testpassword'})

    # Write Post
    response = client.post('/write', data={
        'title': 'My Post',
        'content': 'My Content',
        'font_family': 'Arial',
        'background_color': '#000'
    }, follow_redirects=True)

    assert b'My Post' in response.data

    # Ensure post exists and author is testuser
    assert len(blog_posts) > 0
    assert blog_posts[-1]['author'] == 'testuser'

    post_index = len(blog_posts) - 1

    # Edit Post
    response = client.post(f'/edit/{post_index}', data={
        'title': 'Edited Post',
        'content': 'Edited Content',
        'font_family': 'Arial',
        'background_color': '#000'
    }, follow_redirects=True)

    assert b'Edited Post' in response.data

    # Delete Post
    response = client.post(f'/delete/{post_index}', follow_redirects=True)
    assert len(blog_posts) == post_index # the post is deleted

def test_cannot_edit_others_posts(client):
    # Register and login user 1
    client.post('/register', data={'username': 'user1', 'password': 'pwd'})
    client.post('/login', data={'username': 'user1', 'password': 'pwd'})

    # Write Post
    client.post('/write', data={
        'title': 'User 1 Post',
        'content': 'Content',
        'font_family': 'Arial',
        'background_color': '#000'
    }, follow_redirects=True)

    post_index = len(blog_posts) - 1

    # Logout and login as user 2
    client.get('/logout')
    client.post('/register', data={'username': 'user2', 'password': 'pwd'})
    client.post('/login', data={'username': 'user2', 'password': 'pwd'})

    # Attempt to edit user 1's post
    response = client.get(f'/edit/{post_index}', follow_redirects=True)
    assert b'You are not authorized to edit this post.' in response.data

    # Attempt to delete user 1's post
    response = client.post(f'/delete/{post_index}', follow_redirects=True)
    assert b'You are not authorized to delete this post.' in response.data

    # Verify post was not deleted
    assert len(blog_posts) > post_index
    assert blog_posts[post_index]['title'] == 'User 1 Post'
