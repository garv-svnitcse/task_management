from sqlalchemy import Column,Integer,String,Boolean
from database import Base
from sqlalchemy.orm import relationship

class User(Base) :
    __tablename__ = "user"

    id = Column(Integer,primary_key=True,index=True)
    username = Column(String(255),unique=True)
    hashed_password = Column(String(255))
    role = Column(String(50),default="user")
    tasks = relationship("Task",back_populates="owner")

class Task(Base) :
    __tablename__ = "task management"
    
    id = Column(Integer,primary_key=True,index=True)
    title = Column(String(255))
    description = Column(String(500))
    completed = Column(Boolean,default="False")
    owner_id = Column(Integer,foreign_key="user.id")

    owner = relationship("User",back_populates="tasks")