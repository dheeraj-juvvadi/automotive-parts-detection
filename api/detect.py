from src.app import app as flask_app


@app.post("/api/detect")
def detect_endpoint():
    return flask_app.view_functions["detect"]()
