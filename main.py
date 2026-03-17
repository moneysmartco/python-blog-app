from fastapi import FastAPI
from database import engine, Base
from routers import auth, users, authors, articles, tags

# Create all tables on startup
Base.metadata.create_all(bind=engine)

app = FastAPI(title="Blog API", version="1.0.0")

app.include_router(auth.router)
app.include_router(users.router)
app.include_router(authors.router)
app.include_router(articles.router)
app.include_router(tags.router)


@app.get("/", tags=["Health"])
def root():
    return {"status": "ok", "docs": "/docs"}
