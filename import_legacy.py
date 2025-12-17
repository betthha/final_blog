import json
from app.db import SessionLocal
from app.models import User, Post
from app.auth import hash_password

def main():
    db = SessionLocal()
    with open("data.json", "r", encoding="utf-8") as f:
        data = json.load(f)

    users_map = {}
    for u in data.get("users", []):
        user = User(
            username=u["username"],
            email=u.get("email", f'{u["username"]}@mail.local'),
            password_hash=hash_password(u.get("password", "password")),
            bio=u.get("bio", "")
        )
        db.add(user)
        db.flush()
        users_map[u["id"]] = user.id

    for p in data.get("posts", []):
        post = Post(
            author_id=users_map.get(p["author_id"]),
            title=p["title"],
            body=p["body"]
        )
        db.add(post)

    db.commit()
    db.close()
    print("Imported!")

if __name__ == "__main__":
    main()
