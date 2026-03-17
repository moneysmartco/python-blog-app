from sqlalchemy import Column, Integer, ForeignKey, Table
from database import Base

# Many-to-many junction table: articles ↔ tags
article_tags = Table(
    "article_tags",
    Base.metadata,
    Column("article_id", Integer, ForeignKey("articles.id"), primary_key=True),
    Column("tag_id", Integer, ForeignKey("tags.id"), primary_key=True),
)
