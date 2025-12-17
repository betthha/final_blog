from fastapi import FastAPI, Request
from fastapi.staticfiles import StaticFiles
from starlette.middleware.sessions import SessionMiddleware
from starlette.templating import Jinja2Templates
from .config import settings
from .routers import auth, posts, users, admin, comments, favorites
import os
from app.db import engine

print("CWD =", os.getcwd())
print("DB URL =", engine.url)
print("DB FILE =", getattr(engine.url, "database", None))
print("DB PATH:", engine.url)
print("DB FILE:", engine.url.database)


app = FastAPI()

templates = Jinja2Templates(directory="templates")
app.state.templates = templates

app.add_middleware(
    SessionMiddleware,
    secret_key=settings.SESSION_SECRET,
    same_site="lax",
    https_only=False,
)

app.mount("/static", StaticFiles(directory="app/static"), name="static")

app.include_router(auth.router)
app.include_router(posts.router)
app.include_router(users.router)
app.include_router(admin.router)
app.include_router(comments.router)
app.include_router(favorites.router)

@app.get("/login")
def login_page(request: Request):
    return templates.TemplateResponse("login.html", {"request": request})

@app.get("/register")
def register_page(request: Request):
    return templates.TemplateResponse("register.html", {"request": request})
