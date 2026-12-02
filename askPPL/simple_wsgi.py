from urllib.parse import parse_qs

def application(environ, start_response):
    get_params = parse_qs(environ.get("QUERY_STRING", ""))
    post_params = {}
    if environ.get("REQUEST_METHOD") == "POST":
        length = int(environ.get("CONTENT_LENGTH") or 0)
        body = environ["wsgi.input"].read(length).decode("utf-8")
        post_params = parse_qs(body)
    text = (
        f"Method: {environ.get('REQUEST_METHOD')}\n"
        f"GET: {get_params}\n"
        f"POST: {post_params}\n"
    )
    start_response("200 OK", [("Content-Type", "text/plain; charset=utf-8")])
    return [text.encode("utf-8")]
