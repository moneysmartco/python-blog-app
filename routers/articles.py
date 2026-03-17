from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from database import get_db
from auth import get_current_user
import crud
import schemas
import models

router = APIRouter(prefix="/articles", tags=["Articles"])


@router.get("/", response_model=list[schemas.ArticleListOut])
def list_articles(
    status: str = "published",
    tag: Optional[str] = None,
    search: Optional[str] = Query(None),
    skip: int = 0,
    limit: int = 20,
    db: Session = Depends(get_db),
):
    return crud.get_articles(db, status=status, tag_slug=tag, search=search, skip=skip, limit=limit)


@router.get("/{slug}", response_model=schemas.ArticleOut)
def get_article(slug: str, db: Session = Depends(get_db)):
    article = crud.get_article_by_slug(db, slug)
    if not article:
        raise HTTPException(status_code=404, detail="Article not found")
    crud.increment_views(db, article)
    return article


@router.post("/", response_model=schemas.ArticleOut, status_code=201)
def create_article(
    data: schemas.ArticleCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    author = crud.get_author_by_user(db, current_user.id)
    if not author:
        raise HTTPException(status_code=400, detail="Create an author profile first — POST /authors")
    return crud.create_article(db, author, data)


@router.patch("/{slug}", response_model=schemas.ArticleOut)
def update_article(
    slug: str,
    data: schemas.ArticleUpdate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    article = crud.get_article_by_slug(db, slug)
    if not article:
        raise HTTPException(status_code=404, detail="Article not found")
    author = crud.get_author_by_user(db, current_user.id)
    if not author or article.author_id != author.id:
        raise HTTPException(status_code=403, detail="Not your article")
    return crud.update_article(db, article, data)


@router.delete("/{slug}", status_code=204)
def delete_article(
    slug: str,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    article = crud.get_article_by_slug(db, slug)
    if not article:
        raise HTTPException(status_code=404, detail="Article not found")
    author = crud.get_author_by_user(db, current_user.id)
    if not author or article.author_id != author.id:
        raise HTTPException(status_code=403, detail="Not your article")
    crud.delete_article(db, article)


# ── Comments (nested under articles) ─────────────────────────────

@router.get("/{slug}/comments", response_model=list[schemas.CommentOut])
def list_comments(slug: str, db: Session = Depends(get_db)):
    article = crud.get_article_by_slug(db, slug)
    if not article:
        raise HTTPException(status_code=404, detail="Article not found")
    return crud.get_comments(db, article.id)


@router.post("/{slug}/comments", response_model=schemas.CommentOut, status_code=201)
def add_comment(
    slug: str,
    data: schemas.CommentCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    article = crud.get_article_by_slug(db, slug)
    if not article:
        raise HTTPException(status_code=404, detail="Article not found")
    return crud.create_comment(db, article, current_user, data)


@router.delete("/{slug}/comments/{comment_id}", status_code=204)
def delete_comment(
    slug: str,
    comment_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    article = crud.get_article_by_slug(db, slug)
    if not article:
        raise HTTPException(status_code=404, detail="Article not found")
    comment = db.get(models.Comment, comment_id)
    if not comment or comment.article_id != article.id:
        raise HTTPException(status_code=404, detail="Comment not found")
    if comment.user_id != current_user.id and not current_user.is_admin:
        raise HTTPException(status_code=403, detail="Not your comment")
    crud.delete_comment(db, comment)
