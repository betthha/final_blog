import json
import os
from datetime import datetime
from typing import Dict, List, Optional


class Storage:
    def __init__(self):
        self.users_db: Dict[int, Dict] = {}
        self.posts_db: Dict[int, Dict] = {}
        self.user_id_counter = 1
        self.post_id_counter = 1

        self.data_dir = "data"
        self.users_file = os.path.join(self.data_dir, "users.json")
        self.posts_file = os.path.join(self.data_dir, "posts.json")

        self.load_data()
        self._create_test_user()

    def _create_test_user(self):
        if not self.users_db:
            user = {
                "id": self.user_id_counter,
                "email": "test@example.com",
                "username": "testuser",
                "password": "123",
                "created_at": datetime.now().isoformat(),
                "updated_at": datetime.now().isoformat()
            }
            self.users_db[user["id"]] = user
            self.user_id_counter += 1
            self.save_data()

    def load_data(self):
        try:
            if os.path.exists(self.users_file):
                with open(self.users_file, 'r', encoding='utf-8') as f:
                    users_loaded = json.load(f)
                    self.users_db.update({int(k): v for k, v in users_loaded.items()})

                    if self.users_db:
                        self.user_id_counter = max(self.users_db.keys()) + 1

            if os.path.exists(self.posts_file):
                with open(self.posts_file, 'r', encoding='utf-8') as f:
                    posts_loaded = json.load(f)
                    self.posts_db.update({int(k): v for k, v in posts_loaded.items()})

                    if self.posts_db:
                        self.post_id_counter = max(self.posts_db.keys()) + 1

            print(f"Загружено {len(self.users_db)} пользователей и {len(self.posts_db)} постов")

        except Exception as e:
            print(f"Ошибка при загрузке: {e}")

    def save_data(self):
        try:
            os.makedirs(self.data_dir, exist_ok=True)

            with open(self.users_file, 'w', encoding='utf-8') as f:
                json.dump(self.users_db, f, ensure_ascii=False, indent=2)

            with open(self.posts_file, 'w', encoding='utf-8') as f:
                json.dump(self.posts_db, f, ensure_ascii=False, indent=2)

        except Exception as e:
            print(f"Ошибка при сохранении: {e}")

    def find_user_by_email(self, email: str) -> Optional[Dict]:
        for user in self.users_db.values():
            if user["email"] == email:
                return user
        return None

    def find_user_by_username(self, username: str) -> Optional[Dict]:
        for user in self.users_db.values():
            if user["username"] == username:
                return user
        return None

    def get_user_posts(self, user_id: int) -> List[Dict]:
        return [post for post in self.posts_db.values() if post["author_id"] == user_id]

storage = Storage()