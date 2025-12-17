from fastapi import APIRouter, Depends, Form, HTTPException, Request
from fastapi.responses import RedirectResponse
from sqlalchemy.orm import Session
from sqlalchemy import or_, func
from ..db import get_db
from ..models import User, Post, Favorite, Comment, Rating
from ..deps import get_current_user, require_user

router = APIRouter(prefix="/users", tags=["users"])


@router.get("/me")
def me(request: Request, db: Session = Depends(get_db)):
    user = require_user(request, db)
    if isinstance(user, RedirectResponse):
        return user
    return request.app.state.templates.TemplateResponse(
        "profile.html",
        {"request": request, "user": user},
    )


@router.get("/me/edit")
def me_edit_page(request: Request, db: Session = Depends(get_db)):
    user = require_user(request, db)
    if isinstance(user, RedirectResponse):
        return user
    return request.app.state.templates.TemplateResponse(
        "profile_edit.html",
        {"request": request, "user": user},
    )


@router.post("/me/edit")
def me_edit(
    request: Request,
    username: str = Form(...),
    bio: str = Form(""),
    avatar_url: str = Form(""),
    db: Session = Depends(get_db),
):
    user = require_user(request, db)
    if isinstance(user, RedirectResponse):
        return user

    username = username.strip()
    if not username:
        raise HTTPException(400, "username пустой")

    exists = db.query(User).filter(User.username == username, User.id != user.id).first()
    if exists:
        raise HTTPException(400, "Такой username уже занят")

    user.username = username
    user.bio = bio
    user.avatar_url = avatar_url
    db.commit()

    return RedirectResponse("/users/me", status_code=303)


@router.get("/me/posts")
def my_posts(request: Request, db: Session = Depends(get_db)):
    user = require_user(request, db)
    if isinstance(user, RedirectResponse):
        return user

    posts = (
        db.query(Post)
        .filter(Post.author_id == user.id)
        .order_by(Post.created_at.desc())
        .all()
    )

    post_ids = [p.id for p in posts]

    if post_ids:
        comments_count = (
            db.query(func.count(Comment.id))
            .filter(Comment.post_id.in_(post_ids))
            .scalar()
        ) or 0

        favorites_count = (
            db.query(func.count(Favorite.id))
            .filter(Favorite.post_id.in_(post_ids))
            .scalar()
        ) or 0

        avg_rating = (
            db.query(func.avg(Rating.value))
            .filter(Rating.post_id.in_(post_ids))
            .scalar()
        )
        avg_rating = round(float(avg_rating), 2) if avg_rating is not None else 0
    else:
        comments_count = 0
        favorites_count = 0
        avg_rating = 0

    return request.app.state.templates.TemplateResponse(
        "my_posts.html",
        {
            "request": request,
            "user": user,
            "posts": posts,
            "page_title": "Мои посты",
            "empty_text": "У тебя пока нет постов.",
            "stats": {
                "posts": len(posts),
                "comments": comments_count,
                "favorites": favorites_count,
                "avg_rating": avg_rating,
            },
        },
    )


@router.get("/search")
def users_search(request: Request, q: str = "", db: Session = Depends(get_db)):
    users = []
    if q.strip():
        like = f"%{q.strip()}%"
        users = (
            db.query(User)
            .filter(or_(User.username.ilike(like), User.email.ilike(like)))
            .order_by(User.username.asc())
            .all()
        )

    current = None
    try:
        current = get_current_user(request, db)
    except Exception:
        pass

    return request.app.state.templates.TemplateResponse(
        "users_search.html",
        {"request": request, "q": q, "users": users, "user": current},
    )


@router.get("/{user_id}")
def user_profile(user_id: int, request: Request, db: Session = Depends(get_db)):
    profile = db.get(User, user_id)
    if not profile:
        raise HTTPException(status_code=404, detail="User not found")

    posts = (
        db.query(Post)
        .filter(Post.author_id == profile.id)
        .order_by(Post.created_at.desc())
        .all()
    )

    current = None
    try:
        current = get_current_user(request, db)
    except Exception:
        pass

    return request.app.state.templates.TemplateResponse(
        "user_profile.html",
        {"request": request, "profile": profile, "posts": posts, "user": current},
    )
