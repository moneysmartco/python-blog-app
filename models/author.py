from datetime import datetime
from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from database import Base


class Author(Base):
    """Public-facing profile for a blog writer."""

    __tablename__ = "authors"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), unique=True, nullable=False)
    bio = Column(Text, default="")
    website = Column(String(255), default="")
    twitter = Column(String(50), default="")
    created_at = Column(DateTime, default=datetime.utcnow)

    user = relationship("User", back_populates="author")
    articles = relationship("Article", back_populates="author")

    def __repr__(self):
        return f"<Author id={self.id} user_id={self.user_id}>"
