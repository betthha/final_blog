from fastapi import APIRouter, Depends, Request, HTTPException
from fastapi.responses import RedirectResponse
from sqlalchemy.orm import Session, joinedload
from starlette import status
from ..db import get_db
from ..models import Favorite, Post
from ..deps import get_current_user, require_user

router = APIRouter()


@router.post("/posts/{post_id}/favorite")
def toggle_favorite(post_id: int, request: Request, db: Session = Depends(get_db)):
    user_or_redirect = require_user(request, db)
    if isinstance(user_or_redirect, RedirectResponse):
        return RedirectResponse("/auth/login", status_code=status.HTTP_303_SEE_OTHER)
    user = user_or_redirect

    post = db.get(Post, post_id)
    if not post:
        raise HTTPException(404)

    fav = db.query(Favorite).filter(
        Favorite.post_id == post_id,
        Favorite.user_id == user.id
    ).first()

    if fav:
        db.delete(fav)
    else:
        db.add(Favorite(post_id=post_id, user_id=user.id))

    db.commit()
    return RedirectResponse(f"/posts/{post_id}", status_code=303)


@router.get("/favorites")
def favorites_page(request: Request, db: Session = Depends(get_db)):
    user_or_redirect = require_user(request, db)
    if isinstance(user_or_redirect, RedirectResponse):
        return RedirectResponse("/auth/login", status_code=status.HTTP_303_SEE_OTHER)
    user = user_or_redirect

    fav_posts = (
        db.query(Post)
        .join(Favorite, Favorite.post_id == Post.id)
        .filter(Favorite.user_id == user.id)
        .options(joinedload(Post.author), joinedload(Post.tags))
        .order_by(Post.created_at.desc())
        .all()
    )

    return request.app.state.templates.TemplateResponse(
        "my_posts.html",
        {
            "request": request,
            "user": user,
            "posts": fav_posts,
            "page_title": "Избранное",
            "empty_text": "У тебя пока нет избранных постов.",
        },
    )
