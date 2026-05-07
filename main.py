from fastapi import FastAPI,Depends,HTTPException,status
from database import engine,get_db
from sqlalchemy.orm import Session
from database import Base
import models,utils,schemas
from fastapi.security import OAuth2PasswordRequestForm,OAuth2PasswordBearer
import auth

app = FastAPI()

Base.metadata.create_all(bind=engine)

@app.post("/signup")
def register_user(user : schemas.UserCreate,db:Session=Depends(get_db)):
    existing_user = db.query(models.User).filter(models.User.username==user.username).first()
    if existing_user :
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,detail="User already exist")
    
    hashed_pass = utils.hash_password(user.password)

    new_user = models.User(username=user.username,hashed_password=hashed_pass,role=user.role)
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return {"id":new_user.id,"username":new_user.username,"role":new_user.role}

@app.post("/login")
def login_user(form_data:OAuth2PasswordRequestForm=Depends(),db:Session=Depends(get_db)):
    user = db.query(models.User).filter(form_data.username==models.User.username).first()
    if not user :
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail="no user found")
    if not utils.verify_password(form_data.password,user.hashed_password) :
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED,detail="unathorized user")
    
    token_data = {"sub":user.username,"role":user.role}
    token = auth.create_access_token(token_data)
    return {"access_token":token,"token_type":"bearer"}



@app.get("/profile")
def profile(current_user : dict = Depends(auth.require_roles(["admin","user"]))):
    return {"message":f"Profile of {current_user['username']} ({current_user['role']})"}


@app.post("/task")
def create_task(task:schemas.taskCreate,current_user:dict=Depends(auth.require_roles(["user"])),db:Session=Depends(get_db)):
    db_user = db.query(models.User).filter(models.User.username==current_user["username"]).first()
    new_task = models.Task(
        title = task.title,
        description = task.description,
        owner_id = db_user.id
    )
    db.add(new_task)
    db.commit()
    db.refresh(new_task)
    return {
        "id": new_task.id,
        "title": new_task.title,
        "description": new_task.description,
        "completed": new_task.completed,
        "owner_id": new_task.owner_id
    }

@app.get("/tasks")
def get_task(db:Session=Depends(get_db),current_user : dict = Depends(auth.require_roles(["user"]))):
    return db.query(models.Task).all()

@app.get("/tasks/{id}")
def get_taskById(id : int,db : Session=Depends(get_db),current_user : dict = Depends(auth.require_roles(["user"]))):
    db_user = db.query(models.User).filter(models.User.username==current_user["username"]).first()
    task_by_id = db.query(models.Task).filter(models.Task.id==id).first()
    return task_by_id

@app.put("/tasks/{id}")
def updateById(id:int,updated_task:schemas.taskUpdate,db : Session=Depends(get_db),current_user : dict=Depends(auth.require_roles(["user"]))):
    db_user = db.query(models.User).filter(models.User.username==current_user["username"]).first()
    task_by_id = db.query(models.Task).filter(models.Task.id==id).first()
    task_by_id.completed = True
    db.commit()
    db.refresh(task_by_id)
    return {"message":"updated the task successfully"}
    
@app.delete("/tasks/{id}")
def deleteById(id:int,db:Session=Depends(get_db),current_user : dict=Depends(auth.require_roles(["user"]))):
    db_user = db.query(models.User).filter(models.User.username==current_user["username"]).first()
    task_by_id = db.query(models.Task).filter(models.Task.id==id).first()
    db.delete(task_by_id)
    db.commit()
    return {"message":"deleted succesfully"}


@app.get("/admin/user")
def get_user(db:Session=Depends(get_db),current_user : dict=Depends(auth.require_roles(["admin"]))):
    return db.query(models.User).all()

@app.get("/admin/tasks")
def get_task(db:Session=Depends(get_db),current_user : dict=Depends(auth.require_roles(["admin"]))):
    return db.query(models.Task).all()