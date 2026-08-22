from src.app import app as flask_app


@app.get("/")
def root_endpoint():
    return flask_app.view_functions["index"]()
