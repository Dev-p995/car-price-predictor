from flask import jsonify

def success_response(data=None, message=None):
    """Returns a standardized success response."""
    response = {"status": "success"}
    if data is not None:
        response["data"] = data
    if message is not None:
        response["message"] = message
    return jsonify(response), 200

def error_response(message, code=400, errors=None):
    """Returns a standardized error response."""
    response = {
        "status": "error",
        "message": message
    }
    if errors:
        response["errors"] = errors
    return jsonify(response), code
