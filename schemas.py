from pydantic import BaseModel
from typing import Optional

class UserCreate(BaseModel) : 
    username : str
    password : str
    role : str

class UserResponse(BaseModel) :
    username : str
    role : str 

class token(BaseModel) : 
    access_token : str
    token_type : str

class taskCreate(BaseModel) :
    title : str
    description : Optional[str] = None

class taskUpdate(BaseModel) :
    title : Optional[str] = None
    description : Optional[str] = None
    completed : Optional[str] = None

class taskResponse(BaseModel) :
    title : str
    description : Optional[str] = None
    completed : bool