from flask import Flask


def create_app():
    app = Flask(__name__)

    from .v1 import api_v1_bp

    app.register_blueprint(api_v1_bp, url_prefix="/api/v1")

    @app.route("/")
    def hello():
        return "Welcome to the API! Visit /api/v1/status for API status."

    return app
