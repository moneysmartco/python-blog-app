from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from database import get_db
from auth import get_current_user
import crud
import schemas
import models

router = APIRouter(prefix="/authors", tags=["Authors"])


@router.get("/", response_model=list[schemas.AuthorOut])
def list_authors(skip: int = 0, limit: int = 20, db: Session = Depends(get_db)):
    return crud.get_authors(db, skip=skip, limit=limit)


@router.get("/{author_id}", response_model=schemas.AuthorOut)
def get_author(author_id: int, db: Session = Depends(get_db)):
    author = crud.get_author(db, author_id)
    if not author:
        raise HTTPException(status_code=404, detail="Author not found")
    return author


@router.post("/", response_model=schemas.AuthorOut, status_code=201)
def create_author(
    data: schemas.AuthorCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    if crud.get_author_by_user(db, current_user.id):
        raise HTTPException(status_code=400, detail="Author profile already exists for this user")
    return crud.create_author(db, current_user, data)


@router.patch("/me", response_model=schemas.AuthorOut)
def update_my_author_profile(
    data: schemas.AuthorUpdate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    author = crud.get_author_by_user(db, current_user.id)
    if not author:
        raise HTTPException(status_code=404, detail="No author profile — POST /authors first")
    return crud.update_author(db, author, data)
