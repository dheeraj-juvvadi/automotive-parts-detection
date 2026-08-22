from src.app import app as flask_app


@app.get("/api/health")
def health_endpoint():
    return flask_app.view_functions["health"]()
