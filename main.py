from fastapi import FastAPI, Request
from starlette.responses import JSONResponse

app = FastAPI()

@app.get("/")
async def root():
    return {"ok": True, "message": "Hello from FastAPI behind Hypercorn (HTTP/3 capable)"}

@app.get("/_proto")
async def proto(request: Request):
    """
    Hypercorn が HTTP/3 で終端できているかを確認するためのエンドポイント。
    request.scope["http_version"] が "3" になっていれば HTTP/3 で到達しています。
    """
    # headers は bytes のリストなので見やすく整形
    headers = {}
    for k, v in request.scope.get("headers", []):
        try:
            headers[k.decode("latin1").lower()] = v.decode("latin1")
        except Exception:
            pass

    return {
        "http_version_in_asgi_scope": request.scope.get("http_version"),
        "scheme": request.scope.get("scheme"),
        "client": request.scope.get("client"),   # (ip, port)
        "server": request.scope.get("server"),   # (ip, port)
        "path": request.scope.get("path"),
        "headers_subset": {
            "host": headers.get("host"),
            "user-agent": headers.get("user-agent"),
        },
    }

@app.get("/_h3_required")
async def h3_required(request: Request):
    """
    「HTTP/3 で来た場合だけ 200 を返す」確認用。
    HTTP/1.1/2 で来た場合は 426 を返して弾きます。
    """
    hv = request.scope.get("http_version")
    if hv != "3":
        return JSONResponse(
            status_code=426,
            content={
                "ok": False,
                "error": "This endpoint requires HTTP/3 (QUIC).",
                "observed_http_version": hv,
                "hint": "Try: curl --http3 -k https://HOST:PORT/_h3_required",
            },
        )
    return {"ok": True, "message": "You are using HTTP/3!"}
