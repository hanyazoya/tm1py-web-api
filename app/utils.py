from flask import request, jsonify, current_app
from functools import wraps

def check_auth(username, password):
    return (
        username == current_app.config["AUTH_USERNAME"]
        and password == current_app.config["AUTH_PASSWORD"]
    )

def authenticate():
    return jsonify({"message": "Unauthorized"}), 401, {
        "WWW-Authenticate": 'Basic realm="Login Required"'
    }

def requires_auth(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        auth = request.authorization
        if not auth or not check_auth(auth.username, auth.password):
            return authenticate()
        return f(*args, **kwargs)
    return decorated