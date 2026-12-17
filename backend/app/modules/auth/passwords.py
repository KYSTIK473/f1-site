import hashlib
import os
from base64 import b64encode

COST = 600_000


def password_hash(password, salt=None):
    salt = salt or os.urandom(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode(), salt, COST)
    return b64encode(salt + digest).decode()
