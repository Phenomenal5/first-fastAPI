# Routes for likes: POST /posts/{id}/vote (like) and DELETE /posts/{id}/vote (unlike).
# Shares the /posts prefix with post.py but has its own file and its own group in /docs.
from fastapi import APIRouter, Depends, HTTPException, Response, status
from sqlalchemy.orm import Session

from .. import models, oauth2
from ..database import get_db

router = APIRouter(
    prefix="/posts",
    tags=["Votes"]
)


# Like a post (once per user)
@router.post("/{id}/vote", status_code=status.HTTP_201_CREATED)
def add_vote(id: int, db: Session = Depends(get_db),
             current_user: models.User = Depends(oauth2.get_current_user)):
    post = db.get(models.Post, id)
    if post is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                            detail=f"Post with id: {id} was not found")

    # The vote table has a two-column primary key, so look it up with both values.
    # Checking first turns a duplicate into a clear 409 instead of a database error (500).
    existing_vote = db.get(models.Vote, {"user_id": current_user.id, "post_id": id})
    if existing_vote:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT,
                            detail="You have already voted on this post")

    db.add(models.Vote(user_id=current_user.id, post_id=id))
    db.commit()
    return {"message": "Vote added"}


# Remove your like. If the post doesn't exist, the vote doesn't either, so one 404 covers both.
@router.delete("/{id}/vote", status_code=status.HTTP_204_NO_CONTENT)
def remove_vote(id: int, db: Session = Depends(get_db),
                current_user: models.User = Depends(oauth2.get_current_user)):
    existing_vote = db.get(models.Vote, {"user_id": current_user.id, "post_id": id})
    if existing_vote is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                            detail="Vote does not exist")

    db.delete(existing_vote)
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)
