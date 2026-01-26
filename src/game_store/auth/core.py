from passlib.context import CryptContext
from ..db import SessionLocal, User
from ..logging import get_logger

logger = get_logger(__name__)

# Use PBKDF2 (sha256) to avoid bcrypt native backend issues and 72-byte limit.
pwd_context = CryptContext(schemes=["pbkdf2_sha256"], deprecated="auto")


def hash_password(password: str) -> str:
    if password is None:
        raise ValueError("password required")
    return pwd_context.hash(password)


def verify_password(plain: str, hashed: str) -> bool:
    return pwd_context.verify(plain, hashed)


def create_user(
    username: str,
    password: str,
    email: str = None,
    phone: str = None,
    is_creator: bool = False,
):
    logger.debug(f"Creating user: {username} (creator={is_creator})")
    db = SessionLocal()
    try:
        user = User(
            username=username,
            email=email,
            phone=phone,
            password_hash=hash_password(password),
            is_creator=is_creator,
        )
        db.add(user)
        db.commit()
        db.refresh(user)
        logger.info(f"User created: {username} (id={user.id})")
        return user
    except Exception as e:
        logger.error(f"Failed to create user {username}: {e}")
        raise
    finally:
        db.close()


def authenticate(identifier: str, password: str):
    logger.debug(f"Authentication attempt for: {identifier}")
    db = SessionLocal()
    try:
        q = db.query(User).filter(
            (User.username == identifier)
            | (User.email == identifier)
            | (User.phone == identifier)
        )
        user = q.first()
        if not user:
            logger.warning(f"Authentication failed: user not found ({identifier})")
            return None
        if verify_password(password, user.password_hash):
            logger.info(f"User authenticated: {user.username} (id={user.id})")
            return user
        logger.warning(f"Authentication failed: invalid password ({identifier})")
        return None
    finally:
        db.close()
