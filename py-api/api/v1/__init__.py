from flask import Blueprint
from .rooms import rooms_bp

api_v1_bp = Blueprint(
    "api_v1",
    __name__,
    url_prefix="",
    template_folder="templates",
    static_folder="static",
)

# Register the rooms blueprint as a nested blueprint
api_v1_bp.register_blueprint(rooms_bp, url_prefix="/rooms")


@api_v1_bp.route("/status")
def api_status():
    """
    API v1 status endpoint for monitoring.

    Different from the main /health endpoint, this provides
    v1-specific status information.

    Returns:
        dict: API v1 status information
    """
    return {"status": "operational", "version": "1.0", "features": ["rooms"]}
