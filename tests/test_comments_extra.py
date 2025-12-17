from app.models import User, Post, Comment
from app.security import hash_password

def _login(client, username="u1", email="u1@example.com", password="pass"):
    client.post("/auth/register", data={"username": username, "email": email, "password": password})
    client.post("/auth/login", data={"username": username, "password": password})

def test_comment_requires_auth(client, db_session):
    user = User(username="u1", email="u1@example.com", password_hash=hash_password("pass"), role="user")
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)

    post = Post(title="t", body="b", author_id=user.id)
    db_session.add(post)
    db_session.commit()
    db_session.refresh(post)

    r = client.post(f"/posts/{post.id}/comment", data={"body": "hi"}, follow_redirects=False)
    assert r.status_code in (302, 303)
    assert "/auth/login" in r.headers.get("location", "")

def test_comment_add_ok(client, db_session):
    user = User(username="u2", email="u2@example.com", password_hash=hash_password("pass"), role="user")
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)

    post = Post(title="t2", body="b2", author_id=user.id)
    db_session.add(post)
    db_session.commit()
    db_session.refresh(post)

    _login(client, username="u2", email="u2@example.com", password="pass")

    r = client.post(f"/posts/{post.id}/comment", data={"body": "hi"}, follow_redirects=False)
    assert r.status_code in (302, 303)

    assert db_session.query(Comment).filter_by(post_id=post.id, author_id=user.id).count() == 1

def test_comment_empty_body_redirects(client, db_session):
    user = User(username="u3", email="u3@example.com", password_hash=hash_password("pass"), role="user")
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)

    post = Post(title="t3", body="b3", author_id=user.id)
    db_session.add(post)
    db_session.commit()
    db_session.refresh(post)

    _login(client, username="u3", email="u3@example.com", password="pass")

    r = client.post(f"/posts/{post.id}/comment", data={"body": "   "}, follow_redirects=False)
    assert r.status_code in (302, 303)
    assert f"/posts/{post.id}" in r.headers.get("location", "")

def test_empty_comment_redirects(client, db_session):
    from app.models import User, Post
    from app.security import hash_password

    user = User(
        username="u1",
        email="u1@example.com",
        password_hash=hash_password("pass"),
        role="user",
    )
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)

    post = Post(title="t", body="b", author_id=user.id)
    db_session.add(post)
    db_session.commit()
    db_session.refresh(post)

    client.post(
        "/auth/login",
        data={"username": "u1", "password": "pass"},
    )

    r = client.post(
        f"/posts/{post.id}/comment",
        data={"body": "   "},
        follow_redirects=False,
    )

    assert r.status_code in (302, 303)
