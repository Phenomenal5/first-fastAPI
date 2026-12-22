from fastapi import APIRouter, Depends, HTTPException, Response, status
from sqlalchemy.orm import Session

from .. import models, oauth2
from ..database import get_db

router = APIRouter(
    prefix="/posts",
    tags=["Votes"]
)


@router.post("/{id}/vote", status_code=status.HTTP_201_CREATED)
def add_vote(id: int, db: Session = Depends(get_db),
             current_user: models.User = Depends(oauth2.get_current_user)):
    post = db.get(models.Post, id)
    if post is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                            detail=f"Post with id: {id} was not found")

    existing_vote = db.get(models.Vote, {"user_id": current_user.id, "post_id": id})
    if existing_vote:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT,
                            detail="You have already voted on this post")

    db.add(models.Vote(user_id=current_user.id, post_id=id))
    db.commit()
    return {"message": "Vote added"}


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
