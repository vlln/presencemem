"""OpenAI-compatible /v1/embeddings shim backed by fastembed (local onnx).

letta server requires an embedding endpoint for archival memory; the Magpie
gateway does not serve /embeddings. This stdlib-only server (plus fastembed,
already in the project venv) fills that gap with the project's standard
embedding model so vectors are consistent with the rest of the pipeline.

Usage: ./.venv/bin/python scripts/embedding_shim.py [--port 3741]
"""

import argparse
import json
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

MODEL = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"
DIMS = 384

_model = None


def get_model():
    global _model
    if _model is None:
        from fastembed import TextEmbedding
        _model = TextEmbedding(model_name=MODEL)
    return _model


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def do_POST(self):
        if self.path.rstrip("/") not in ("/v1/embeddings", "/embeddings"):
            self.send_response(404)
            self.end_headers()
            return
        n = int(self.headers.get("Content-Length", 0))
        body = json.loads(self.rfile.read(n) or b"{}")
        inp = body.get("input", "")
        if isinstance(inp, str):
            inp = [inp]
        embs = list(get_model().embed([str(x)[:8192] for x in inp]))
        data = [
            {"object": "embedding", "index": i, "embedding": [float(x) for x in e]}
            for i, e in enumerate(embs)
        ]
        out = {
            "object": "list",
            "data": data,
            "model": body.get("model", MODEL),
            "usage": {"prompt_tokens": sum(len(x.split()) for x in inp), "total_tokens": 0},
        }
        payload = json.dumps(out).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(payload)))
        self.end_headers()
        self.wfile.write(payload)

    def do_GET(self):
        if self.path.rstrip("/") in ("/health", "/"):
            payload = json.dumps({"status": "ok", "model": MODEL}).encode()
        elif self.path.rstrip("/") == "/v1/models":
            payload = json.dumps({"object": "list", "data": [
                {"id": MODEL, "object": "model", "created": 0, "owned_by": "fastembed"}
            ]}).encode()
        else:
            self.send_response(404)
            self.end_headers()
            return
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(payload)))
        self.end_headers()
        self.wfile.write(payload)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--port", type=int, default=3741)
    args = ap.parse_args()
    get_model()  # warm up before serving
    print(f"embedding shim ready on 127.0.0.1:{args.port} model={MODEL}", flush=True)
    ThreadingHTTPServer(("127.0.0.1", args.port), Handler).serve_forever()


if __name__ == "__main__":
    main()
