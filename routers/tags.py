from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from database import get_db
from auth import get_current_admin
import crud
import schemas
import models

router = APIRouter(prefix="/tags", tags=["Tags"])


@router.get("/", response_model=list[schemas.TagOut])
def list_tags(db: Session = Depends(get_db)):
    return crud.get_tags(db)


@router.post("/", response_model=schemas.TagOut, status_code=201)
def create_tag(
    data: schemas.TagCreate,
    db: Session = Depends(get_db),
    _admin: models.User = Depends(get_current_admin),
):
    return crud.create_tag(db, data)
