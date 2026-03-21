import logging
from flask import Flask, jsonify

from .database import ensure_database_ready, check_db_health

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def create_app():
    """Create and configure Flask application with database integration."""
    app = Flask(__name__)

    try:
        ensure_database_ready(app)
        logger.info("Database ready for use")
    except Exception as e:
        logger.error(f"Failed to prepare database: {e}")

    # Register API blueprints
    from .v1 import api_v1_bp

    app.register_blueprint(api_v1_bp, url_prefix="/api/v1")

    @app.route("/")
    def hello():
        """Root endpoint with basic API information."""
        return jsonify(
            {
                "message": "Welcome to the Code Editor API!",
                "version": "v1",
                "endpoints": {
                    "status": "/api/v1/status",
                    "health": "/health",
                    "rooms": "/api/v1/rooms",
                },
            }
        )

    @app.route("/health")
    def health_check():
        """Health check endpoint including database status."""
        db_health = check_db_health()

        overall_status = "healthy" if db_health["connected"] else "unhealthy"
        status_code = 200 if db_health["connected"] else 503

        return jsonify(
            {
                "status": overall_status,
                "database": db_health,
                "api": {"status": "healthy", "message": "API is running"},
            }
        ), status_code

    return app
