from passlib.context import CryptContext
from typing import Optional, Dict

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# in-memory db
users_db: Dict[str, str] = {}

def verify_password(plain_password: str, hashed_password: str) -> bool:
    return pwd_context.verify(plain_password, hashed_password)

def get_password_hash(password: str) -> str:
    return pwd_context.hash(password)

def create_user(username: str, password: str) -> bool:
    if username in users_db:
        return False
    
    users_db[username] = get_password_hash(password)
    return True

def authenticate_user(username:str, password:str) -> Optional[str]:
    if username not in users_db:
        return None

    if not verify_password(password, users_db[username]):
        return None
    return username