from jose import jwt,JWTError
from datetime import datetime,timedelta
import utils
from fastapi import Depends,HTTPException,status
from fastapi.security import OAuth2PasswordBearer

SECRET_KEY = "GH3e3cyn5Gk473SaieHhqPALzYYEnADAZNnxiW2ggAc"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="login")


def create_access_token(data:dict) :
    to_encode = data.copy()
    expire = datetime.utcnow()+timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp":expire})
    encode_jwt = jwt.encode(to_encode,SECRET_KEY,algorithm=ALGORITHM)
    return encode_jwt

def get_current_user(token : str=Depends(oauth2_scheme)):
    credential_exception = HTTPException(status_code=status.HTTP_401_UgNAUTHORIZED,detail="not authorized")

    try :
        payload = jwt.decode(token,SECRET_KEY,algorithms=ALGORITHM)
        username:str = payload.get("sub")
        role:str = payload.get("role")
        if username is None or role is None :
            raise credential_exception
    except JWTError:
        raise credential_exception
    
    return {"username":username,"role":role}

def require_roles(allowed_roles:list[str]):
    def role_checker(current_user:dict=Depends(get_current_user)):
        user_role = current_user.get("role")
        if user_role not in allowed_roles :
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN,detail="not enough permission")
        return current_user
    return role_checker