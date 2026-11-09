from flask import Blueprint, jsonify

bp = Blueprint('categories', __name__, url_prefix='/api/categories')

@bp.route('', methods=['GET'])
def get_categories():
    """Get job categories"""
    categories = ["Technical", "Non-Technical"]
    return jsonify(categories)