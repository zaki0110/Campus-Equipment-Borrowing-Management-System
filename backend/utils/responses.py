from flask import jsonify


def fail(message, status=400):
    return jsonify({"error": message}), status


def ok(message=None, status=200, **extra):
    body = {}
    if message is not None:
        body["message"] = message
    body.update(extra)
    return jsonify(body), status
