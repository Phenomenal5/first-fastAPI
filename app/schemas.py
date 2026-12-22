# Pydantic schemas: the shape of data coming into and going out of the API.
# Request bodies that don't match get a 422 before the route function runs.
from datetime import datetime
from pydantic import BaseModel, ConfigDict, EmailStr, Field



# User schemas are defined first because PostResponse uses UserResponse.

# User schema
# Fields shared by every user schema
class UserBase(BaseModel):
    email: EmailStr
    phone_number: str | None = None

# Request body for sign-up and update
class UserCreate(UserBase):
    password: str = Field(min_length=8)

# What the API sends back. No password field, so it never leaks in a response.
class UserResponse(UserBase):
    id: int
    created_at: datetime

    # Lets Pydantic read SQLAlchemy objects (user.email), not only dicts
    model_config = ConfigDict(from_attributes=True)


# Token schema
# Response of POST /login
class Token(BaseModel):
    access_token: str
    token_type: str

# Post schema
# Fields shared by every post schema
class PostBase(BaseModel):
    title: str
    content: str
    published: bool = True


# Request body for creating/updating a post.
# owner_id is not here on purpose: it comes from the logged-in user, not the client.
class PostCreate(PostBase):
    pass


# What the API sends back for a post, including its owner (without the password)
class PostResponse(PostBase):
    id: int
    created_at: datetime
    owner_id: int
    owner: UserResponse
    model_config = ConfigDict(from_attributes=True)


# A post together with its like count (GET /posts and GET /posts/{id}).
# Field names must match the query row: the model part is named after its class (row.Post),
# the count after its label (row.votes).
class PostOut(BaseModel):
    Post: PostResponse
    votes: int

    model_config = ConfigDict(from_attributes=True)
