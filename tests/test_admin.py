from app.models import User
from tests.test_auth import register, login


def make_admin(db_session, username: str):
    u = db_session.query(User).filter(User.username == username).first()
    u.role = "admin"
    db_session.commit()
    return u


def test_admin_requires_admin_role(client, db_session):
    register(client, username="u", email="u@mail.com")
    login(client, username="u")

    r = client.get("/admin", allow_redirects=False)
    assert r.status_code in (302, 303, 403)


def test_admin_page_ok_for_admin(client, db_session):
    register(client, username="admin", email="admin@mail.com")
    login(client, username="admin")
    make_admin(db_session, "admin")

    r = client.get("/admin")
    assert r.status_code == 200
