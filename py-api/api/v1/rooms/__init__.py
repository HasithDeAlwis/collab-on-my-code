from flask import Blueprint

rooms_bp = Blueprint(
    "rooms",
    __name__,
    url_prefix="",
    template_folder="templates",
    static_folder="static",
)
