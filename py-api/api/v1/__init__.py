from flask import Blueprint
from .rooms import rooms_bp

api_v1_bp = Blueprint(
    "api_v1",
    __name__,
    url_prefix="",
    template_folder="templates",
    static_folder="static",
)

api_v1_bp.register_blueprint(rooms_bp, url_prefix="/rooms")
