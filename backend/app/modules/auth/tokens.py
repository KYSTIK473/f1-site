import hashlib

COOKIE = "f1_session"


def digest_token(raw):
    return hashlib.sha256(raw.encode()).hexdigest()
