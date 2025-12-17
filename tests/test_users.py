from app.models import User
from tests.test_auth import register, login


def test_users_search_returns_200(client):
    r = client.get("/users/search?q=test")
    assert r.status_code == 200


def test_user_profile_page(client, db_session):
    register(client, username="p1", email="p1@mail.com")
    u = db_session.query(User).filter(User.username == "p1").first()

    r = client.get(f"/users/{u.id}")
    assert r.status_code == 200


def test_me_edit_keeps_logged_in(client):
    register(client, username="old", email="old@mail.com")
    login(client, username="old")

    r = client.post(
        "/users/me/edit",
        data={"username": "new", "bio": "x", "avatar_url": ""},
        allow_redirects=False,
    )
    assert r.status_code in (302, 303)

    me = client.get("/users/me", allow_redirects=False)
    assert me.status_code == 200
