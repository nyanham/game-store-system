from passlib.context import CryptContext
from ..db import SessionLocal, User

# Use PBKDF2 (sha256) to avoid bcrypt native backend issues and 72-byte limit.
pwd_context = CryptContext(schemes=["pbkdf2_sha256"], deprecated="auto")


def hash_password(password: str) -> str:
    if password is None:
        raise ValueError("password required")
    return pwd_context.hash(password)


def verify_password(plain: str, hashed: str) -> bool:
    return pwd_context.verify(plain, hashed)


def create_user(username: str, password: str, email: str = None, phone: str = None, is_creator: bool = False):
    db = SessionLocal()
    try:
        user = User(username=username, email=email, phone=phone, password_hash=hash_password(password), is_creator=is_creator)
        db.add(user)
        db.commit()
        db.refresh(user)
        return user
    finally:
        db.close()


def authenticate(identifier: str, password: str):
    db = SessionLocal()
    try:
        q = db.query(User).filter((User.username == identifier) | (User.email == identifier) | (User.phone == identifier))
        user = q.first()
        if not user:
            return None
        if verify_password(password, user.password_hash):
            return user
        return None
    finally:
        db.close()
