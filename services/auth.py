# services/auth.py

from functools import wraps
from flask import request
from models import User

def role_required(*roles):
    def wrapper(fn):
        @wraps(fn)
        def decorated(*args, **kwargs):
            role = request.headers.get("X-Role")
            if role not in roles:
                return {"error": "unauthorized"}, 403
            return fn(*args, **kwargs)
        return decorated
    return wrapper
