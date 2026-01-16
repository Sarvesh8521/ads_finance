from itsdangerous import URLSafeTimedSerializer, BadSignature, SignatureExpired
from server.settings import RESET_TOKEN_SECRET_KEY

# You can optionally keep this salt in settings or hardcode it here
PASSWORD_RESET_SALT = "password-reset-salt"

def generate_reset_token(email: str) -> str:
    serializer = URLSafeTimedSerializer(RESET_TOKEN_SECRET_KEY)
    return serializer.dumps(email, salt=PASSWORD_RESET_SALT)

def verify_reset_token(token: str, max_age: int = 3600) -> str | None:
    serializer = URLSafeTimedSerializer(RESET_TOKEN_SECRET_KEY)
    try:
        email = serializer.loads(token, salt=PASSWORD_RESET_SALT, max_age=max_age)
        return email
    except (BadSignature, SignatureExpired):
        return None
