import base64, hashlib, hmac, json, secrets
from datetime import datetime, timedelta, timezone
from fastapi import Depends, HTTPException
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session
from .database import settings, get_db
from .models import User

bearer = HTTPBearer(auto_error=False)

def _b64(data: bytes) -> str:
    return base64.urlsafe_b64encode(data).rstrip(b"=").decode()

def hash_password(password: str) -> str:
    salt = secrets.token_bytes(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode(), salt, 310000)
    return "pbkdf2_sha256$310000$" + _b64(salt) + "$" + _b64(digest)

def verify_password(password: str, hashed: str) -> bool:
    try:
        scheme, rounds, salt_text, digest_text = hashed.split("$")
        if scheme != "pbkdf2_sha256": return False
        salt = base64.urlsafe_b64decode(salt_text + "=" * (-len(salt_text) % 4))
        expected = base64.urlsafe_b64decode(digest_text + "=" * (-len(digest_text) % 4))
        actual = hashlib.pbkdf2_hmac("sha256", password.encode(), salt, int(rounds))
        return hmac.compare_digest(actual, expected)
    except Exception:
        return False

def create_token(user: User) -> str:
    header = _b64(json.dumps({"alg":"HS256","typ":"JWT"}, separators=(",",":")).encode())
    payload = _b64(json.dumps({"sub":str(user.id),"exp":int((datetime.now(timezone.utc)+timedelta(minutes=settings.ACCESS_TOKEN_MINUTES)).timestamp())}, separators=(",",":")).encode())
    signing = f"{header}.{payload}"
    signature = _b64(hmac.new(settings.SECRET_KEY.encode(), signing.encode(), hashlib.sha256).digest())
    return signing + "." + signature

def current_user(credentials: HTTPAuthorizationCredentials = Depends(bearer), db: Session = Depends(get_db)):
    if not credentials: raise HTTPException(status_code=401, detail="Please log in.")
    try:
        header, payload, signature = credentials.credentials.split(".")
        signing = f"{header}.{payload}"
        expected = _b64(hmac.new(settings.SECRET_KEY.encode(), signing.encode(), hashlib.sha256).digest())
        if not hmac.compare_digest(signature, expected): raise ValueError("signature")
        data = json.loads(base64.urlsafe_b64decode(payload + "=" * (-len(payload) % 4)))
        if int(data["exp"]) < int(datetime.now(timezone.utc).timestamp()): raise ValueError("expired")
        uid = int(data["sub"])
    except Exception:
        raise HTTPException(status_code=401, detail="Session expired. Please log in again.")
    user = db.get(User, uid)
    if not user: raise HTTPException(status_code=401, detail="Account not found.")
    return user

def admin_user(user: User = Depends(current_user)):
    if not user.is_admin: raise HTTPException(status_code=403, detail="Administrator access required.")
    return user
