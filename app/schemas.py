from pydantic import BaseModel, EmailStr, Field
from typing import List, Optional

class UserCreate(BaseModel):
    username: str = Field(min_length=3, max_length=50)
    email: EmailStr
    password: str = Field(min_length=6)

class UserOut(BaseModel):
    id: int
    username: str
    email: EmailStr
    bio: str | None = ""
    avatar_url: str | None = ""
    role: str
    class Config:
        from_attributes = True

class UserUpdate(BaseModel):
    username: Optional[str] = Field(default=None, min_length=3, max_length=50)
    bio: Optional[str] = None
    avatar_url: Optional[str] = None

class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


class PostCreate(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    body: str = Field(min_length=1)
    tags: List[str] = []

class PostUpdate(BaseModel):
    title: Optional[str] = Field(default=None, min_length=1, max_length=200)
    body: Optional[str] = Field(default=None, min_length=1)
    tags: Optional[List[str]] = None

class PostOut(BaseModel):
    id: int
    title: str
    body: str
    author: UserOut
    tags: List[str]
    avg_rating: float
    is_favorite: bool = False
    class Config:
        from_attributes = True


class CommentCreate(BaseModel):
    body: str = Field(min_length=1, max_length=2000)

class CommentOut(BaseModel):
    id: int
    body: str
    author: UserOut
    class Config:
        from_attributes = True


class RatingCreate(BaseModel):
    value: int = Field(ge=1, le=5)
