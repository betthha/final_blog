from app.models import User


def register(client, username="u1", email="u1@mail.com", password="pass1234"):
    return client.post(
        "/auth/register",
        data={"username": username, "email": email, "password": password},
        allow_redirects=False,
    )


def login(client, username="u1", password="pass1234"):
    return client.post(
        "/auth/login",
        data={"username": username, "password": password},
        allow_redirects=False,
    )


def test_register_ok(client, db_session):
    r = register(client)
    assert r.status_code in (302, 303)

    u = db_session.query(User).filter(User.username == "u1").first()
    assert u is not None
    assert u.email == "u1@mail.com"


def test_register_duplicate_username_shows_error(client):
    register(client, username="same", email="a@mail.com")
    r = register(client, username="same", email="b@mail.com")
    assert r.status_code in (200, 400)


def test_register_duplicate_email_shows_error(client):
    register(client, username="a1", email="same@mail.com")
    r = register(client, username="a2", email="same@mail.com")
    assert r.status_code in (200, 400)


def test_login_ok_sets_session(client):
    register(client)
    r = login(client)
    assert r.status_code in (302, 303)
    me = client.get("/users/me", allow_redirects=False)
    assert me.status_code == 200


def test_logout_works(client):
    register(client)
    login(client)
    out = client.post("/auth/logout", allow_redirects=False)
    assert out.status_code in (302, 303)
    me = client.get("/users/me", allow_redirects=False)
    assert me.status_code in (302, 303)
