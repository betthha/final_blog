from fastapi import Request
from fastapi.responses import RedirectResponse
from sqlalchemy.orm import Session
from .models import User


def get_current_user(request: Request, db: Session) -> User | None:
    user_id = request.session.get("user_id")
    if not user_id:
        return None
    return db.get(User, int(user_id))


def require_user(request: Request, db: Session):
    user = get_current_user(request, db)
    if not user:
        return RedirectResponse("/auth/login", status_code=303)
    return user


def require_admin(request: Request, db: Session):
    user = get_current_user(request, db)
    if not user:
        return RedirectResponse("/auth/login", status_code=303)
    if user.role != "admin":
        return RedirectResponse("/", status_code=303)
    return user
