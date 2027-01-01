#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
统一架构交互工作站（零第三方依赖，Python 3.10+ 标准库即可运行）
包含 21 站：LLM Agent 五层架构 / Agent Harness / 三巨头路线 / 评测治理 / Transformer / ResNet / ViT / SegFormer / SCENet
扩展：BERT / GPT / Diffusion / CLIP / Llama / Stable Diffusion / YOLO / U-Net / Mixtral / RAG / LangChain / AutoGPT

启动：
    python -X utf8 studio/app.py
访问：
    http://127.0.0.1:5007/
"""
import argparse
import hashlib
import html
import json
import mimetypes
import queue
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from urllib.parse import unquote, urlparse

import data_agent_harness
import data_autogpt
import data_bigtech_agent
import data_bert
import data_clip
import data_diffusion
import data_eval_governance
import data_gpt
import data_langchain
import data_llama
import data_llm_agent
import data_mixtral
import data_rag
import data_resnet
import data_scenet
import data_segformer
import data_stable_diffusion
import data_transformer
import data_unet
import data_vit
import data_yolo

BASE_DIR = Path(__file__).resolve().parent
TPL_DIR = BASE_DIR / "templates"
STATIC_DIR = BASE_DIR / "static"

WORKERS = 8
KEEPALIVE_TIMEOUT = 8.0
STATIC_CACHE = "public, max-age=600"
PAGE_CACHE = "no-cache"

ARCHS = {
    "llm_agent": data_llm_agent.ARCH,
    "agent_harness": data_agent_harness.ARCH,
    "bigtech_agent": data_bigtech_agent.ARCH,
    "eval_governance": data_eval_governance.ARCH,
    "transformer": data_transformer.ARCH,
    "resnet": data_resnet.ARCH,
    "vit": data_vit.ARCH,
    "segformer": data_segformer.ARCH,
    "scenet": data_scenet.ARCH,
    # P0 核心架构
    "bert": data_bert.ARCH,
    "gpt": data_gpt.ARCH,
    "diffusion": data_diffusion.ARCH,
    "clip": data_clip.ARCH,
    # P1 重要架构
    "llama": data_llama.ARCH,
    "stable_diffusion": data_stable_diffusion.ARCH,
    "yolo": data_yolo.ARCH,
    "unet": data_unet.ARCH,
    # P2 扩展架构
    "mixtral": data_mixtral.ARCH,
    "rag": data_rag.ARCH,
    "langchain": data_langchain.ARCH,
    "autogpt": data_autogpt.ARCH,
}

_FILE_CACHE: dict = {}


def _file_bytes(path: Path) -> bytes:
    st = path.stat()
    ent = _FILE_CACHE.get(path)
    if ent and ent[0] == st.st_mtime_ns and ent[1] == st.st_size:
        return ent[2]
    data = path.read_bytes()
    _FILE_CACHE[path] = (st.st_mtime_ns, st.st_size, data)
    return data


def _etag(data: bytes) -> str:
    return '"' + hashlib.sha1(data).hexdigest()[:16] + '"'


def _text(path: Path) -> str:
    return _file_bytes(path).decode("utf-8").replace("\r\n", "\n").replace("\r", "\n")


def render_hub() -> bytes:
    return _text(TPL_DIR / "hub.html").encode("utf-8")


def render_station(arch_id: str) -> bytes:
    tpl = _text(TPL_DIR / "station.html")
    m = ARCHS[arch_id]["meta"]
    repl = {
        "{{ arch }}": html.escape(arch_id),
        "{{ meta.name }}": html.escape(m["name"]),
        "{{ meta.en }}": html.escape(m["en"]),
        "{{ meta.paper }}": html.escape(m["paper"]),
        "{{ meta.summary_pro }}": html.escape(m["summary_pro"]),
        "{{ meta.summary_teach }}": html.escape(m["summary_teach"]),
    }
    for k, v in repl.items():
        tpl = tpl.replace(k, v)
    return tpl.encode("utf-8")


class StudioServer(HTTPServer):
    """固定 worker 线程池 + 持久连接（HTTP/1.1 keep-alive），避免每连接新建线程。"""

    daemon_threads = True
    request_queue_size = 64

    def __init__(self, server_address, handler, workers: int = WORKERS):
        super().__init__(server_address, handler)
        self._jobs: "queue.Queue" = queue.Queue()
        for _ in range(max(1, workers)):
            threading.Thread(target=self._worker, daemon=True).start()

    def process_request(self, request, client_address):
        self._jobs.put((request, client_address))

    def _worker(self):
        while True:
            request, client_address = self._jobs.get()
            try:
                self.finish_request(request, client_address)
            except Exception:
                self.handle_error(request, client_address)
            finally:
                self.shutdown_request(request)


class StudioHandler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"
    disable_nagle_algorithm = True
    timeout = KEEPALIVE_TIMEOUT

    def log_message(self, fmt, *args):
        return

    def _send(self, code: int, body: bytes, ctype: str, cache: str = "no-store", etag: str = ""):
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", cache)
        if etag:
            self.send_header("ETag", etag)
        self.end_headers()
        self.wfile.write(body)

    def _send_page(self, body: bytes, ctype: str, cache: str):
        etag = _etag(body)
        if self.headers.get("If-None-Match") == etag:
            self.send_response(304)
            self.send_header("ETag", etag)
            self.send_header("Cache-Control", cache)
            self.end_headers()
            return
        self._send(200, body, ctype, cache, etag)

    def _send_json(self, code: int, obj):
        body = json.dumps(obj, ensure_ascii=False).encode("utf-8")
        self._send(code, body, "application/json; charset=utf-8")

    def do_GET(self):
        path = unquote(urlparse(self.path).path)
        if path in ("/", "/index.html"):
            self._send_page(render_hub(), "text/html; charset=utf-8", PAGE_CACHE)
            return

        if path.startswith("/static/"):
            rel = path[len("/static/"):].lstrip("/")
            target = (STATIC_DIR / rel).resolve()
            if not str(target).startswith(str(STATIC_DIR.resolve())) or not target.is_file():
                self._send(404, b"Not Found", "text/plain; charset=utf-8")
                return
            ctype, _ = mimetypes.guess_type(str(target))
            self._send_page(_file_bytes(target), f"{ctype or 'application/octet-stream'}; charset=utf-8", STATIC_CACHE)
            return

        parts = [p for p in path.split("/") if p]
        if len(parts) == 2 and parts[0] == "a" and parts[1] in ARCHS:
            self._send_page(render_station(parts[1]), "text/html; charset=utf-8", PAGE_CACHE)
            return

        if len(parts) >= 3 and parts[0] == "api" and parts[1] in ARCHS:
            arch = ARCHS[parts[1]]
            kind = parts[2]
            if kind == "graph" and len(parts) == 3:
                self._send_json(200, {"nodes": arch["nodes"], "edges": arch["edges"]})
                return
            if kind == "module" and len(parts) == 4:
                m = arch["modules"].get(parts[3])
                if m is None:
                    self._send_json(404, {"error": "not found"})
                else:
                    self._send_json(200, m)
                return
            if kind == "flow" and len(parts) == 3:
                self._send_json(200, arch["flow"])
                return
            if kind == "paper" and len(parts) == 3:
                self._send_json(200, arch["paper"])
                return

        self._send(404, b"Not Found", "text/plain; charset=utf-8")


def main():
    parser = argparse.ArgumentParser(description="LLM Agent & 经典网络架构交互工作站")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=5007)
    parser.add_argument("--workers", type=int, default=WORKERS)
    args = parser.parse_args()
    srv = StudioServer((args.host, args.port), StudioHandler, workers=args.workers)
    print(f"Architecture Workbench running at http://{args.host}:{args.port}/ (Ctrl+C to stop)")
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        srv.server_close()


if __name__ == "__main__":
    main()
