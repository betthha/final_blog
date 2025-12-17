from fastapi import APIRouter, Depends, Request, Form, HTTPException
from fastapi.responses import RedirectResponse
from sqlalchemy.orm import Session
from ..db import get_db
from ..models import User, Post
from ..deps import require_user

router = APIRouter(prefix="/admin", tags=["admin"])


def require_admin(request: Request, db: Session) -> User:
    user = require_user(request, db)
    if isinstance(user, RedirectResponse):
        return user

    if user.role != "admin":
        raise HTTPException(status_code=403, detail="Только для администратора")
    return user

@router.get("")
@router.get("/")
def admin_dashboard(request: Request, db: Session = Depends(get_db)):
    admin = require_admin(request, db)
    if isinstance(admin, RedirectResponse):
        return admin

    stats = {
        "users": db.query(User).count(),
        "posts": db.query(Post).count(),
    }

    return request.app.state.templates.TemplateResponse(
        "admin_dashboard.html",
        {
            "request": request,
            "user": admin,
            "stats": stats,
        },
    )

@router.get("/users")
def admin_users(request: Request, db: Session = Depends(get_db)):
    admin = require_admin(request, db)
    if isinstance(admin, RedirectResponse):
        return admin

    users = db.query(User).order_by(User.id.asc()).all()

    return request.app.state.templates.TemplateResponse(
        "admin_users.html",
        {
            "request": request,
            "user": admin,
            "users": users,
        },
    )


@router.post("/users/{user_id}/role")
def change_user_role(
    user_id: int,
    request: Request,
    role: str = Form(...),
    db: Session = Depends(get_db),
):
    admin = require_admin(request, db)
    if isinstance(admin, RedirectResponse):
        return admin

    role = role.lower()
    if role not in ("user", "admin"):
        raise HTTPException(400)

    u = db.get(User, user_id)
    if not u:
        raise HTTPException(404)

    if u.id == admin.id and role != "admin":
        raise HTTPException(400, "Нельзя снять админку с себя")

    u.role = role
    db.commit()

    return RedirectResponse("/admin/users", status_code=303)


@router.post("/users/{user_id}/delete")
def delete_user(user_id: int, request: Request, db: Session = Depends(get_db)):
    admin = require_admin(request, db)
    if isinstance(admin, RedirectResponse):
        return admin

    u = db.get(User, user_id)
    if not u:
        raise HTTPException(404)

    if u.id == admin.id:
        raise HTTPException(400, "Нельзя удалить себя")

    db.delete(u)
    db.commit()

    return RedirectResponse("/admin/users", status_code=303)

@router.get("/posts")
def admin_posts(request: Request, db: Session = Depends(get_db)):
    admin = require_admin(request, db)
    if isinstance(admin, RedirectResponse):
        return admin

    posts = db.query(Post).order_by(Post.created_at.desc()).all()

    return request.app.state.templates.TemplateResponse(
        "admin_posts.html",
        {
            "request": request,
            "user": admin,
            "posts": posts,
        },
    )


@router.post("/posts/{post_id}/delete")
def admin_delete_post(post_id: int, request: Request, db: Session = Depends(get_db)):
    admin = require_admin(request, db)
    if isinstance(admin, RedirectResponse):
        return admin

    post = db.get(Post, post_id)
    if not post:
        raise HTTPException(404)

    db.delete(post)
    db.commit()

    return RedirectResponse("/admin/posts", status_code=303)
