
from fastapi import FastAPI

from .database import Base, engine
from .routes import router

app = FastAPI(
    title="URL Shortener API",
    description="A simple URL Shortener built with FastAPI, Docker, GitHub Actions and AWS",
    version="1.0.0"
)

Base.metadata.create_all(bind=engine)

app.include_router(router)


@app.get("/")
def home():
    return {
        "message": "Welcome to URL Shortener API",
        "docs": "/docs"
    }
