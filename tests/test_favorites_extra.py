from app.models import User, Post, Favorite, Rating
from app.security import hash_password

def _login(client, username="u1", email="u1@example.com", password="pass"):
    client.post("/auth/register", data={"username": username, "email": email, "password": password})
    client.post("/auth/login", data={"username": username, "password": password})

def test_favorites_page_requires_auth(client):
    r = client.get("/favorites", follow_redirects=False)
    assert r.status_code in (302, 303)
    assert "/auth/login" in r.headers.get("location", "")

def test_toggle_favorite_add_remove(client, db_session):
    user = User(username="u1", email="u1@example.com", password_hash=hash_password("pass"), role="user")
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)

    post = Post(title="t", body="b", author_id=user.id)
    db_session.add(post)
    db_session.commit()
    db_session.refresh(post)

    _login(client, username="u1", email="u1@example.com", password="pass")

    r1 = client.post(f"/posts/{post.id}/favorite", follow_redirects=False)
    assert r1.status_code in (302, 303)

    assert db_session.query(Favorite).filter_by(user_id=user.id, post_id=post.id).count() == 1

    r2 = client.post(f"/posts/{post.id}/favorite", follow_redirects=False)
    assert r2.status_code in (302, 303)

    assert db_session.query(Favorite).filter_by(user_id=user.id, post_id=post.id).count() == 0

def test_rate_post_create_and_update(client, db_session):
    user = User(username="u2", email="u2@example.com", password_hash=hash_password("pass"), role="user")
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)

    post = Post(title="t2", body="b2", author_id=user.id)
    db_session.add(post)
    db_session.commit()
    db_session.refresh(post)

    _login(client, username="u2", email="u2@example.com", password="pass")

    r1 = client.post(f"/posts/{post.id}/rating", data={"value": 5}, follow_redirects=False)
    assert r1.status_code in (302, 303)
    assert db_session.query(Rating).filter_by(user_id=user.id, post_id=post.id).one().value == 5

    r2 = client.post(f"/posts/{post.id}/rating", data={"value": 3}, follow_redirects=False)
    assert r2.status_code in (302, 303)
    assert db_session.query(Rating).filter_by(user_id=user.id, post_id=post.id).one().value == 3

def test_toggle_favorite_twice(client, db_session):
    from app.models import User, Post, Favorite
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

    client.post("/auth/login", data={"username": "u1", "password": "pass"})

    client.post(f"/posts/{post.id}/favorite")
    client.post(f"/posts/{post.id}/favorite")

    fav = db_session.query(Favorite).filter_by(
        user_id=user.id, post_id=post.id
    ).first()

    assert fav is None
