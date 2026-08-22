from src.app import app as flask_app


@app.post("/api/text")
def text_endpoint():
    return flask_app.view_functions["text_lookup"]()
