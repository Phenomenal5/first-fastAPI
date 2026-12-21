from datetime import datetime
from pydantic import BaseModel, ConfigDict, EmailStr, Field





# User schema
class UserBase(BaseModel):
    email: EmailStr
    phone_number: str | None = None
    
class UserCreate(UserBase):
    password: str = Field(min_length=8)
    
class UserResponse(UserBase):
    id: int
    created_at: datetime
    
    model_config = ConfigDict(from_attributes=True)
    
    
# Token schema
class Token(BaseModel):
    access_token: str
    token_type: str

# Post schema
class PostBase(BaseModel):
    title: str
    content: str
    published: bool = True
    
    
class PostCreate(PostBase):
    pass


class PostResponse(PostBase):
    id: int
    created_at: datetime
    owner_id: int
    owner: UserResponse
    model_config = ConfigDict(from_attributes=True)
    
