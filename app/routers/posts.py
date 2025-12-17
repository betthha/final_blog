from fastapi import APIRouter, Depends, Form, HTTPException, Request
from fastapi.responses import RedirectResponse
from sqlalchemy.orm import Session, joinedload
from sqlalchemy import func
from starlette import status
from ..db import get_db
from ..models import Post, Tag, Rating, Favorite, Comment
from ..deps import get_current_user, require_user
from ..services.cache import cache_get, cache_set

router = APIRouter()


def _get_or_create_tags(db: Session, tag_names: list[str]):
    tags = []
    for name in tag_names:
        name = name.strip().lower()
        if not name:
            continue

        tag = db.query(Tag).filter(Tag.name == name).first()
        if not tag:
            tag = Tag(name=name)
            db.add(tag)
            db.flush()

        tags.append(tag)
    return tags


@router.get("/")
def index(
    request: Request,
    search: str | None = None,
    page: int = 1,
    db: Session = Depends(get_db),
):
    page_size = 10
    cache_key = f"posts:index:{search}:{page}"

    cached = cache_get(cache_key)
    if cached:
        cached["request"] = request
        return request.app.state.templates.TemplateResponse("index.html", cached)

    q = db.query(Post).options(joinedload(Post.author), joinedload(Post.tags))

    if search:
        like = f"%{search}%"
        q = q.filter((Post.title.ilike(like)) | (Post.body.ilike(like)))

    total = q.count()
    posts = (
        q.order_by(Post.created_at.desc())
        .offset((page - 1) * page_size)
        .limit(page_size)
        .all()
    )

    user = None
    try:
        user = get_current_user(request, db)
    except Exception:
        pass

    rendered_posts = []
    for post in posts:
        avg_rating = (
            db.query(func.avg(Rating.value))
            .filter(Rating.post_id == post.id)
            .scalar()
        ) or 0

        is_favorite = False
        if user:
            is_favorite = db.query(Favorite).filter(
                Favorite.post_id == post.id,
                Favorite.user_id == user.id
            ).first() is not None

        rendered_posts.append({
            "id": post.id,
            "title": post.title,
            "body": post.body,
            "author": post.author.username,
            "tags": [t.name for t in post.tags],
            "avg_rating": round(float(avg_rating), 2),
            "is_favorite": is_favorite,
        })

    pages = (total + page_size - 1) // page_size

    ctx = {
        "request": request,
        "posts": rendered_posts,
        "search": search or "",
        "page": page,
        "pages": pages,
        "user": user,
    }

    cache_set(cache_key, ctx)
    return request.app.state.templates.TemplateResponse("index.html", ctx)


@router.get("/posts/new")
@router.get("/create-post")
def create_post_page(request: Request, db: Session = Depends(get_db)):
    user_or_redirect = require_user(request, db)
    if isinstance(user_or_redirect, RedirectResponse):
        return user_or_redirect

    return request.app.state.templates.TemplateResponse(
        "create_post.html",
        {"request": request, "user": user_or_redirect},
    )


@router.post("/posts")
def create_post(
    request: Request,
    title: str = Form(...),
    body: str = Form(...),
    tags: str = Form(""),
    db: Session = Depends(get_db),
):
    user = get_current_user(request, db)
    if not user:
        return RedirectResponse(
            "/auth/login",
            status_code=status.HTTP_303_SEE_OTHER,
        )

    title = title.strip()
    body = body.strip()

    if not title or not body:
        return RedirectResponse(
            "/create-post",
            status_code=status.HTTP_303_SEE_OTHER,
        )

    post = Post(
        title=title,
        body=body,
        author_id=user.id,
    )

    if tags:
        post.tags = _get_or_create_tags(db, tags.split(","))

    db.add(post)
    db.commit()
    db.refresh(post)

    return RedirectResponse(
        f"/posts/{post.id}",
        status_code=status.HTTP_303_SEE_OTHER,
    )


@router.get("/posts/{post_id}")
def post_detail(request: Request, post_id: int, db: Session = Depends(get_db)):
    post = (
        db.query(Post)
        .options(
            joinedload(Post.author),
            joinedload(Post.tags),
            joinedload(Post.comments).joinedload(Comment.author),  # важно: НЕ строкой
        )
        .filter(Post.id == post_id)
        .first()
    )
    if not post:
        raise HTTPException(404)

    avg_rating = (
        db.query(func.avg(Rating.value))
        .filter(Rating.post_id == post.id)
        .scalar()
    ) or 0

    user = None
    try:
        user = get_current_user(request, db)
    except Exception:
        pass

    is_favorite = False
    user_rating = None
    if user:
        is_favorite = db.query(Favorite).filter(
            Favorite.post_id == post.id,
            Favorite.user_id == user.id
        ).first() is not None

        rating = db.query(Rating).filter(
            Rating.post_id == post.id,
            Rating.user_id == user.id
        ).first()
        user_rating = rating.value if rating else None

    return request.app.state.templates.TemplateResponse(
        "post_detail.html",
        {
            "request": request,
            "post": post,
            "avg_rating": round(float(avg_rating), 2),
            "is_favorite": is_favorite,
            "user_rating": user_rating,
            "user": user,
        }
    )


@router.get("/posts/{post_id}/edit")
def edit_post_page(request: Request, post_id: int, db: Session = Depends(get_db)):
    user = get_current_user(request, db)
    post = db.get(Post, post_id)
    if not post:
        raise HTTPException(404)

    if post.author_id != user.id and user.role != "admin":
        raise HTTPException(403)

    return request.app.state.templates.TemplateResponse(
        "edit_post.html",
        {"request": request, "post": post, "user": user}
    )


@router.post("/posts/{post_id}/edit")
def edit_post(
    post_id: int,
    request: Request,
    title: str = Form(...),
    body: str = Form(...),
    tags: str = Form(""),
    db: Session = Depends(get_db),
):
    user = get_current_user(request, db)
    post = db.get(Post, post_id)
    if not post:
        raise HTTPException(404)

    if post.author_id != user.id and user.role != "admin":
        raise HTTPException(403)

    post.title = title
    post.body = body
    post.tags = _get_or_create_tags(db, tags.split(","))

    db.commit()
    return RedirectResponse(f"/posts/{post.id}", status_code=303)


@router.post("/posts/{post_id}/delete")
def delete_post(post_id: int, request: Request, db: Session = Depends(get_db)):
    user = get_current_user(request, db)
    post = db.get(Post, post_id)
    if not post:
        raise HTTPException(404)

    if post.author_id != user.id and user.role != "admin":
        raise HTTPException(403)

    db.delete(post)
    db.commit()
    return RedirectResponse("/", status_code=303)


@router.post("/posts/{post_id}/rating")
def rate_post(
    post_id: int,
    request: Request,
    value: int = Form(...),
    db: Session = Depends(get_db),
):
    user = get_current_user(request, db)
    if not user:
        return RedirectResponse("/auth/login", status_code=status.HTTP_303_SEE_OTHER)

    if value < 1 or value > 5:
        raise HTTPException(400)

    rating = db.query(Rating).filter(Rating.post_id == post_id, Rating.user_id == user.id).first()
    if rating:
        rating.value = value
    else:
        rating = Rating(post_id=post_id, user_id=user.id, value=value)
        db.add(rating)

    db.commit()
    return RedirectResponse(f"/posts/{post_id}", status_code=303)


@router.post("/posts/{post_id}/comment")
def add_comment(
    post_id: int,
    request: Request,
    body: str = Form(...),
    db: Session = Depends(get_db),
):
    user = get_current_user(request, db)
    if not user:
        return RedirectResponse("/auth/login", status_code=status.HTTP_303_SEE_OTHER)

    post = db.get(Post, post_id)
    if not post:
        raise HTTPException(404)

    text = body.strip()
    if not text:
        return RedirectResponse(f"/posts/{post_id}", status_code=303)

    c = Comment(post_id=post_id, author_id=user.id, body=text)
    db.add(c)
    db.commit()
    return RedirectResponse(f"/posts/{post_id}", status_code=303)


@router.get("/favorites")
def favorites_page(request: Request, db: Session = Depends(get_db)):
    user_or_redirect = require_user(request, db)
    if isinstance(user_or_redirect, RedirectResponse):
        return user_or_redirect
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