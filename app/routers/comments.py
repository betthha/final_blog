from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.responses import RedirectResponse
from sqlalchemy.orm import Session
from starlette import status
from ..db import get_db
from ..models import Comment
from ..deps import get_current_user

router = APIRouter(prefix="/comments", tags=["comments"])


@router.post("/{comment_id}/delete")
def delete_comment(comment_id: int, request: Request, db: Session = Depends(get_db)):
    user = get_current_user(request, db)
    if not user:
        return RedirectResponse("/auth/login", status_code=status.HTTP_303_SEE_OTHER)

    comment = db.get(Comment, comment_id)
    if not comment:
        raise HTTPException(status_code=404, detail="Комментарий не найден")

    if comment.author_id != user.id and user.role != "admin":
        raise HTTPException(status_code=403, detail="Нет прав удалять комментарий")

    post_id = comment.post_id
    db.delete(comment)
    db.commit()

    return RedirectResponse(f"/posts/{post_id}", status_code=status.HTTP_303_SEE_OTHER)
