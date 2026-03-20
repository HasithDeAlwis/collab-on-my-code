from flask import jsonify
from . import rooms_bp


# Sample data
ROOMS_DATA = [
    {"id": 1, "name": "Conference Room A", "capacity": 10, "available": True},
    {"id": 2, "name": "Meeting Room B", "capacity": 6, "available": False},
    {"id": 3, "name": "Boardroom", "capacity": 20, "available": True},
]


@rooms_bp.route("/", methods=["GET"])
def get_rooms():
    return jsonify({"status": "success", "data": ROOMS_DATA, "count": len(ROOMS_DATA)})


@rooms_bp.route("/<int:room_id>", methods=["GET"])
def get_room(room_id):
    room = next((room for room in ROOMS_DATA if room["id"] == room_id), None)

    if not room:
        return jsonify(
            {"status": "error", "message": f"Room with ID {room_id} not found"}
        ), 404

    return jsonify({"status": "success", "data": room})


# Blueprint-specific error handlers
@rooms_bp.errorhandler(404)
def room_not_found(_error):
    """Handle 404 errors specifically for room routes."""
    return jsonify(
        {
            "status": "error",
            "message": "Room endpoint not found",
            "available_endpoints": [
                "GET /api/v1/rooms/",
                "POST /api/v1/rooms/",
                "GET /api/v1/rooms/{id}",
                "PUT /api/v1/rooms/{id}",
                "DELETE /api/v1/rooms/{id}",
            ],
        }
    ), 404


@rooms_bp.errorhandler(405)
def method_not_allowed(_error):
    """Handle method not allowed errors for room routes."""
    return jsonify(
        {"status": "error", "message": "HTTP method not allowed for this room endpoint"}
    ), 405
