
from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import RedirectResponse
from sqlalchemy.orm import Session

from .database import get_db
from .models import URL
from .schemas import URLCreate, URLResponse
from .utils import generate_short_code

router = APIRouter()


# Create Short URL
@router.post("/shorten", response_model=URLResponse)
def create_short_url(url: URLCreate, db: Session = Depends(get_db)):
    while True:
        short_code = generate_short_code()

        existing = db.query(URL).filter(URL.short_code == short_code).first()

        if not existing:
            break

    new_url = URL(
        original_url=url.original_url,
        short_code=short_code,
        clicks=0
    )

    db.add(new_url)
    db.commit()
    db.refresh(new_url)

    return new_url


# Get All URLs
@router.get("/urls")
def get_all_urls(db: Session = Depends(get_db)):
    urls = db.query(URL).all()

    return urls


# Delete URL
@router.delete("/delete/{short_code}")
def delete_url(short_code: str, db: Session = Depends(get_db)):
    url = db.query(URL).filter(URL.short_code == short_code).first()

    if not url:
        raise HTTPException(
            status_code=404,
            detail="URL not found"
        )

    db.delete(url)
    db.commit()

    return {
        "message": "URL deleted successfully"
    }


# Redirect Short URL
@router.get("/r/{short_code}")
def redirect_url(short_code: str, db: Session = Depends(get_db)):
    url = db.query(URL).filter(URL.short_code == short_code).first()

    if not url:
        raise HTTPException(
            status_code=404,
            detail="Short URL not found"
        )

    url.clicks += 1
    db.commit()

    return RedirectResponse(
        url=url.original_url,
        status_code=307
    )
