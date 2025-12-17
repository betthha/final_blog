from starlette.testclient import TestClient


def register(client: TestClient, username: str, email: str, password: str):
    return client.post(
        "/auth/register",
        data={"username": username, "email": email, "password": password},
        follow_redirects=False,
    )


def login(client: TestClient, username: str, password: str):
    return client.post(
        "/auth/login",
        data={"username": username, "password": password},
        follow_redirects=False,
    )


def logout(client: TestClient):
    return client.post("/auth/logout", follow_redirects=False)
