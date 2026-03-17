from flask import Blueprint, jsonify, request, current_app
from functools import wraps
from app.utils import requires_auth, check_auth, authenticate

auth_bp = Blueprint("auth", __name__)

@auth_bp.route("/api/data", methods=["GET"])
@requires_auth
def get_data():
    return jsonify({
        "status": "success",
        "message": "Authorized access"
    })