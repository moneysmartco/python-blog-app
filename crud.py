from datetime import datetime
from typing import Optional
from sqlalchemy.orm import Session
from sqlalchemy import or_
import re

import models
import schemas
from auth import hash_password


# ── Helpers ──────────────────────────────────────────────────────

def _slugify(text: str) -> str:
    slug = re.sub(r"[^\w\s-]", "", text.lower())
    return re.sub(r"[\s_-]+", "-", slug).strip("-")


def _unique_slug(db: Session, base: str) -> str:
    slug = _slugify(base)
    counter = 1
    while db.query(models.Article).filter(models.Article.slug == (slug if counter == 1 else f"{slug}-{counter - 1}")).first():
        slug = f"{_slugify(base)}-{counter}"
        counter += 1
    return slug


# ── User ─────────────────────────────────────────────────────────

def get_user(db: Session, user_id: int) -> Optional[models.User]:
    return db.get(models.User, user_id)

def get_user_by_username(db: Session, username: str) -> Optional[models.User]:
    return db.query(models.User).filter(models.User.username == username).first()

def get_user_by_email(db: Session, email: str) -> Optional[models.User]:
    return db.query(models.User).filter(models.User.email == email).first()

def get_users(db: Session, skip: int = 0, limit: int = 20) -> list[models.User]:
    return db.query(models.User).offset(skip).limit(limit).all()

def create_user(db: Session, data: schemas.UserCreate) -> models.User:
    user = models.User(
        username=data.username,
        email=data.email,
        hashed_password=hash_password(data.password),
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user

def update_user(db: Session, user: models.User, data: schemas.UserUpdate) -> models.User:
    if data.email is not None:
        user.email = data.email
    if data.password is not None:
        user.hashed_password = hash_password(data.password)
    db.commit()
    db.refresh(user)
    return user

def delete_user(db: Session, user: models.User) -> None:
    db.delete(user)
    db.commit()


# ── Author ───────────────────────────────────────────────────────

def get_author(db: Session, author_id: int) -> Optional[models.Author]:
    return db.get(models.Author, author_id)

def get_author_by_user(db: Session, user_id: int) -> Optional[models.Author]:
    return db.query(models.Author).filter(models.Author.user_id == user_id).first()

def get_authors(db: Session, skip: int = 0, limit: int = 20) -> list[models.Author]:
    return db.query(models.Author).offset(skip).limit(limit).all()

def create_author(db: Session, user: models.User, data: schemas.AuthorCreate) -> models.Author:
    author = models.Author(user_id=user.id, **data.model_dump())
    db.add(author)
    db.commit()
    db.refresh(author)
    return author

def update_author(db: Session, author: models.Author, data: schemas.AuthorUpdate) -> models.Author:
    for field, value in data.model_dump(exclude_none=True).items():
        setattr(author, field, value)
    db.commit()
    db.refresh(author)
    return author


# ── Article ──────────────────────────────────────────────────────

def get_articles(
    db: Session,
    status: Optional[str] = "published",
    search: Optional[str] = None,
    skip: int = 0,
    limit: int = 20,
) -> list[models.Article]:
    q = db.query(models.Article)
    if status:
        q = q.filter(models.Article.status == status)
    if search:
        q = q.filter(
            or_(
                models.Article.title.ilike(f"%{search}%"),
                models.Article.body.ilike(f"%{search}%"),
            )
        )
    return q.order_by(models.Article.created_at.desc()).offset(skip).limit(limit).all()

def get_article_by_slug(db: Session, slug: str) -> Optional[models.Article]:
    return db.query(models.Article).filter(models.Article.slug == slug).first()

def get_article(db: Session, article_id: int) -> Optional[models.Article]:
    return db.get(models.Article, article_id)

def create_article(db: Session, author: models.Author, data: schemas.ArticleCreate) -> models.Article:
    article_data = data.model_dump()
    slug = _unique_slug(db, data.title)
    if not article_data["excerpt"] and article_data["body"]:
        article_data["excerpt"] = article_data["body"][:497] + "..." if len(article_data["body"]) > 500 else article_data["body"]
    published_at = datetime.utcnow() if data.status == "published" else None
    article = models.Article(**article_data, slug=slug, author_id=author.id, published_at=published_at)
    db.add(article)
    db.commit()
    db.refresh(article)
    return article

def update_article(db: Session, article: models.Article, data: schemas.ArticleUpdate) -> models.Article:
    for field, value in data.model_dump(exclude_none=True).items():
        setattr(article, field, value)
    if article.status == "published" and article.published_at is None:
        article.published_at = datetime.utcnow()
    article.updated_at = datetime.utcnow()
    db.commit()
    db.refresh(article)
    return article

def increment_views(db: Session, article: models.Article) -> None:
    article.views_count += 1
    db.commit()

def delete_article(db: Session, article: models.Article) -> None:
    db.delete(article)
    db.commit()
