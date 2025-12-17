from tests.helpers import register, login


def test_create_post_requires_auth(client):
    r = client.post("/posts", data={"title": "t", "body": "b"}, follow_redirects=False)
    assert r.status_code in (302, 303)


def test_create_edit_delete_post_flow(client):
    register(client, "u3", "u3@mail.com", "pass123")
    login(client, "u3", "pass123")

    r = client.post("/posts", data={"title": "t1", "body": "b1", "tags": "a,b"}, follow_redirects=False)
    assert r.status_code in (302, 303)
    post_id = int(r.headers["location"].rsplit("/", 1)[-1])

    r = client.post(f"/posts/{post_id}/edit", data={"title": "t2", "body": "b2", "tags": "x"}, follow_redirects=False)
    assert r.status_code in (302, 303)

    r = client.get(f"/posts/{post_id}")
    assert r.status_code == 200
    assert "t2" in r.text
    assert "b2" in r.text

    r = client.post(f"/posts/{post_id}/delete", follow_redirects=False)
    assert r.status_code in (302, 303)

    r = client.get(f"/posts/{post_id}", follow_redirects=False)
    assert r.status_code in (302, 303, 404)


def test_search_posts(client):
    register(client, "u4", "u4@mail.com", "pass123")
    login(client, "u4", "pass123")
    client.post("/posts", data={"title": "hello world", "body": "zzz", "tags": ""}, follow_redirects=False)

    r = client.get("/?search=hello")
    assert r.status_code == 200
    assert "hello world" in r.text
