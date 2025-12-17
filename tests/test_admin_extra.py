from app.models import User
from app.security import hash_password


def _login(client, username, password):
    return client.post("/auth/login", data={"username": username, "password": password})


def test_admin_requires_login(client):
    r = client.get("/admin", follow_redirects=False)
    assert r.status_code in (302, 303)
    assert "/auth/login" in r.headers.get("location", "")


def test_admin_forbidden_for_non_admin(client, db_session):
    u = User(
        username="u1",
        email="u1@example.com",
        password_hash=hash_password("pass"),
        role="user",
    )
    db_session.add(u)
    db_session.commit()

    _login(client, "u1", "pass")

    r = client.get("/admin")
    assert r.status_code == 403


def _make_user(db_session, username, email, password="pass", role="user"):
    u = User(
        username=username,
        email=email,
        password_hash=hash_password(password),
        role=role,
    )
    db_session.add(u)
    db_session.commit()
    db_session.refresh(u)
    return u


def test_admin_users_forbidden_for_non_admin(client, db_session):
    _make_user(db_session, "u2", "u2@example.com", role="user")
    _login(client, "u2", "pass")

    r = client.get("/admin/users", follow_redirects=False)
    assert r.status_code == 403


def test_admin_change_role_invalid_role_400(client, db_session):
    _make_user(db_session, "admin", "admin@example.com", role="admin")
    u = _make_user(db_session, "u3", "u3@example.com", role="user")

    _login(client, "admin", "pass")

    r = client.post(f"/admin/users/{u.id}/role", data={"role": "badrole"}, follow_redirects=False)
    assert r.status_code == 400


def test_admin_change_role_user_not_found_404(client, db_session):
    _make_user(db_session, "admin", "admin@example.com", role="admin")
    _login(client, "admin", "pass")

    r = client.post("/admin/users/99999/role", data={"role": "user"}, follow_redirects=False)
    assert r.status_code == 404


def test_admin_cant_remove_admin_role_from_self_400(client, db_session):
    admin = _make_user(db_session, "admin", "admin@example.com", role="admin")
    _login(client, "admin", "pass")

    r = client.post(f"/admin/users/{admin.id}/role", data={"role": "user"}, follow_redirects=False)
    assert r.status_code == 400


def test_admin_delete_user_not_found_404(client, db_session):
    _make_user(db_session, "admin", "admin@example.com", role="admin")
    _login(client, "admin", "pass")

    r = client.post("/admin/users/99999/delete", follow_redirects=False)
    assert r.status_code == 404


def test_admin_cant_delete_self_400(client, db_session):
    admin = _make_user(db_session, "admin", "admin@example.com", role="admin")
    _login(client, "admin", "pass")

    r = client.post(f"/admin/users/{admin.id}/delete", follow_redirects=False)
    assert r.status_code == 400
