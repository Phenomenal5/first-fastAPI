# Routes for posts: /posts
# Reading is public; creating, updating and deleting need a logged-in user.
from fastapi import APIRouter, Depends, status, HTTPException, Response, Query
from sqlalchemy.orm import Session

from .. import models, schemas, oauth2
from ..database import get_db

router = APIRouter(
    prefix="/posts",
    tags=['Posts']
)


# Create a post. The owner is the logged-in user, taken from the token.
@router.post("/", status_code=status.HTTP_201_CREATED, response_model=schemas.PostResponse)
def create_post(post: schemas.PostCreate, db: Session = Depends(get_db), current_user: models.User = Depends(oauth2.get_current_user)):
    new_post = models.Post(owner_id=current_user.id, **post.model_dump())
    db.add(new_post)
    db.commit()
    # Reload to get the values the database filled in (id, created_at)
    db.refresh(new_post)
    return new_post


# Get one post by id
@router.get("/{id}", response_model=schemas.PostResponse)
def get_post(id: int, db: Session = Depends(get_db)):
    post = db.get(models.Post, id)
    if post is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                            detail=f"Post with id: {id} was not found")
    return post


# Update a post. Only its owner can do this.
@router.put("/{id}", response_model=schemas.PostResponse)
def update_post(id: int, updated_post: schemas.PostCreate, db: Session = Depends(get_db),               current_user: models.User = Depends(oauth2.get_current_user)):
    post = db.get(models.Post, id)

    # Check it exists (404) before checking the owner (403), otherwise post.owner_id crashes on None
    if post is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                                detail=f"Post with id: {id} was not found")

    if post.owner_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN,
                            detail="Not authorized to perform requested action")

    post.title = updated_post.title
    post.content = updated_post.content
    post.published = updated_post.published
    db.commit()
    db.refresh(post)
    return post



# Delete a post. Only its owner can do this.
@router.delete("/{id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_post(id: int, db: Session = Depends(get_db), current_user: models.User = Depends(oauth2.get_current_user)):
    post = db.get(models.Post, id)

    if post is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                            detail=f"Post with id: {id} was not found")

    if post.owner_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN,
                            detail="Not authorized to perform requested action")
    db.delete(post)
    db.commit()
    # 204 means success with an empty body
    return Response(status_code=status.HTTP_204_NO_CONTENT)


# List posts, newest first, with pagination and optional title search.
# Example: GET /posts?limit=10&skip=10&search=fastapi
@router.get("/", response_model=list[schemas.PostResponse])
def get_posts(db: Session = Depends(get_db), limit: int = Query(10, ge=1, le=100), skip: int = Query(0, ge=0), search: str | None = Query(None, max_length=100)):
    query = db.query(models.Post)

    # Only filter when a search term was given; ilike ignores upper/lower case
    if search:
        query = query.filter(models.Post.title.ilike(f"%{search}%"))

    # Pagination needs a fixed order, otherwise pages can repeat or skip posts
    posts = (query.order_by(models.Post.created_at.desc()).offset(skip).limit(limit).all())

    return posts
