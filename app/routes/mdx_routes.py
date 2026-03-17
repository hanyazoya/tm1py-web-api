from flask import Blueprint, request, jsonify
from app.services.mdx_service import get_mdx_data
from app.utils import requires_auth

mdx_bp = Blueprint("mdx", __name__)

@mdx_bp.route("/api/get_mdx_result", methods=["POST"])
@requires_auth
def get_mdx_result():
    data = request.get_json()
    result = get_mdx_data(data)

    if result.get("status") == "error":
        return jsonify(result), 500
    
    return jsonify(result)