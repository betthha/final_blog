from app.models import User, Post
from app.security import hash_password


def _login(client, username, password):
    return client.post("/auth/login", data={"username": username, "password": password})


def test_cannot_delete_other_users_post(client, db_session):
    u1 = User(username="u1", email="u1@example.com", password_hash=hash_password("pass"), role="user")
    u2 = User(username="u2", email="u2@example.com", password_hash=hash_password("pass"), role="user")
    db_session.add_all([u1, u2])
    db_session.commit()
    db_session.refresh(u1)
    db_session.refresh(u2)

    post = Post(title="t", body="b", author_id=u1.id)
    db_session.add(post)
    db_session.commit()
    db_session.refresh(post)

    _login(client, "u2", "pass")

    r = client.post(f"/posts/{post.id}/delete")
    assert r.status_code == 403


def test_cannot_edit_other_users_post(client, db_session):
    u1 = User(username="u1", email="u1@example.com", password_hash=hash_password("pass"), role="user")
    u2 = User(username="u2", email="u2@example.com", password_hash=hash_password("pass"), role="user")
    db_session.add_all([u1, u2])
    db_session.commit()
    db_session.refresh(u1)
    db_session.refresh(u2)

    post = Post(title="t", body="b", author_id=u1.id)
    db_session.add(post)
    db_session.commit()
    db_session.refresh(post)

    _login(client, "u2", "pass")

    r = client.post(f"/posts/{post.id}/edit", data={"title": "x", "body": "y", "tags": ""})
    assert r.status_code == 403
