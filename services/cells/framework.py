"""Shared framework for Ethos Aegis per-cell servers and the monitor bus.

Stdlib only. Every cell runs as its own HTTP server process with the same
bus protocol; the monitor bus fans evaluations out to whichever cells are
connected. Synthetic simulation / anatomical metaphor: a cleared verdict
is evidence about a payload, never permission to call a tool.
"""
from __future__ import annotations

import hmac
import json
import os
import re
import threading
import time
import urllib.error
import urllib.request
from collections import deque
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from typing import Any, Callable, Optional
from urllib.parse import parse_qs, urlparse

VERSION = "1.0.0"
MAX_BODY = int(os.environ.get("AEGIS_MAX_BODY_BYTES", "262144"))
RATE_LIMIT = int(os.environ.get("AEGIS_RATE_LIMIT_PER_MIN", "240"))

CELL_ORDER = [
    "VanguardProbe", "SanitasSwarm", "LogosScythe", "MnemosyneCache",
    "EntropicWatch", "TaintBeacon", "FinalityForge", "CytokineCommand",
    "DendriticPresenter", "PlasmaForgeCell", "MemoryBCell", "MemoryTCell",
    "RegulatoryAttenuator", "HematopoieticProgenitor",
]
DEFENSE_CELLS = CELL_ORDER[:8]
BUS_PORT = 8710
CELL_PORTS = {name: 8711 + i for i, name in enumerate(CELL_ORDER)}


class TraceLog:
    """Bounded, sequenced trace. Details never carry payload text."""

    def __init__(self, source: str, capacity: int = 1000):
        self.source = source
        self._events: deque[dict] = deque(maxlen=capacity)
        self._seq = 0
        self._lock = threading.Lock()

    def emit(self, kind: str, detail: str = "", **fields: Any) -> dict:
        with self._lock:
            self._seq += 1
            event = {"seq": self._seq, "ts": time.time(), "source": self.source,
                     "kind": kind, "detail": detail[:200], **fields}
            self._events.append(event)
            return event

    def since(self, seq: int = 0) -> list[dict]:
        with self._lock:
            return [e for e in self._events if e["seq"] > seq]

    @property
    def latest(self) -> int:
        return self._seq


class ApiError(Exception):
    def __init__(self, status: int, code: str, message: str):
        super().__init__(message)
        self.status, self.code, self.message = status, code, message


_ORIGIN_RE = re.compile(r"^https?://[A-Za-z0-9.-]+(?::[0-9]+)?$")


def _cors_allowed(origin: str) -> bool:
    if not _ORIGIN_RE.match(origin):
        return False
    configured = os.environ.get(
        "AEGIS_CORS_ORIGINS", "http://localhost:*,http://127.0.0.1:*")
    for pattern in (p.strip() for p in configured.split(",") if p.strip()):
        if pattern == "*":
            return True
        if pattern.endswith(":*") and origin.startswith(pattern[:-1]):
            return True
        if origin == pattern:
            return True
    return False


class _RateLimiter:
    def __init__(self, per_minute: int):
        self.per_minute = per_minute
        self._hits: dict[str, deque[float]] = {}
        self._lock = threading.Lock()

    def allow(self, key: str) -> bool:
        now = time.monotonic()
        with self._lock:
            hits = self._hits.setdefault(key, deque())
            while hits and hits[0] < now - 60:
                hits.popleft()
            if len(hits) >= self.per_minute:
                return False
            hits.append(now)
            return True


Route = Callable[[dict, dict], tuple[int, Any]]


class Service:
    """One HTTP service: routes, auth, CORS, limits, structured errors."""

    def __init__(self, name: str, token_env: str):
        self.name = name
        self.token = os.environ.get(token_env, "")
        self.trace = TraceLog(name)
        self.started = time.time()
        self.routes: dict[tuple[str, str], Route] = {}
        self.public: set[tuple[str, str]] = set()
        self._limiter = _RateLimiter(RATE_LIMIT)

    def route(self, method: str, path: str, fn: Route, public: bool = False):
        self.routes[(method, path)] = fn
        if public:
            self.public.add((method, path))

    def handler_class(self):
        service = self

        class Handler(BaseHTTPRequestHandler):
            protocol_version = "HTTP/1.1"

            def log_message(self, *args):  # never log payloads or headers
                pass

            def _send(self, status: int, body: Any, content_type="application/json"):
                raw = body if isinstance(body, bytes) else json.dumps(body).encode()
                self.send_response(status)
                self.send_header("Content-Type", content_type)
                self.send_header("Content-Length", str(len(raw)))
                origin = self.headers.get("Origin", "")
                if origin and _cors_allowed(origin):
                    self.send_header("Access-Control-Allow-Origin", origin)
                    self.send_header("Vary", "Origin")
                self.end_headers()
                self.wfile.write(raw)

            def _error(self, err: ApiError):
                self._send(err.status, {"error": {"code": err.code,
                                                   "message": err.message}})

            def do_OPTIONS(self):
                origin = self.headers.get("Origin", "")
                if origin and not _cors_allowed(origin):
                    return self._error(ApiError(403, "cors", "origin not allowed"))
                self.send_response(204)
                if origin:
                    self.send_header("Access-Control-Allow-Origin", origin)
                    self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
                    self.send_header("Access-Control-Allow-Headers",
                                     "Content-Type, Authorization")
                self.send_header("Content-Length", "0")
                self.end_headers()

            def _dispatch(self, method: str):
                parsed = urlparse(self.path)
                path = parsed.path.rstrip("/") or "/"
                query = {k: v[0] for k, v in parse_qs(parsed.query).items()}
                try:
                    if not service._limiter.allow(self.client_address[0]):
                        raise ApiError(429, "rate_limited", "too many requests")
                    fn = service.routes.get((method, path))
                    if fn is None:
                        raise ApiError(404, "not_found", f"no route {method} {path}")
                    if service.token and (method, path) not in service.public:
                        auth = self.headers.get("Authorization", "")
                        if not hmac.compare_digest(auth, f"Bearer {service.token}"):
                            raise ApiError(401, "unauthorized", "bearer token required")
                    body: dict = {}
                    if method == "POST":
                        length = int(self.headers.get("Content-Length") or 0)
                        if length > MAX_BODY:
                            self.close_connection = True
                            raise ApiError(413, "too_large",
                                           f"body exceeds {MAX_BODY} bytes")
                        raw = self.rfile.read(length) if length else b"{}"
                        try:
                            body = json.loads(raw or b"{}")
                        except json.JSONDecodeError:
                            raise ApiError(400, "bad_json", "body must be JSON")
                        if not isinstance(body, dict):
                            raise ApiError(400, "bad_body", "body must be a JSON object")
                    status, result = fn(body, query)
                    if isinstance(result, _SseStream):
                        return self._stream(result)
                    self._send(status, result)
                except ApiError as err:
                    self._error(err)
                except Exception:  # structured, no internals leaked
                    service.trace.emit("error", f"{method} {path}")
                    self._error(ApiError(500, "internal", "internal error"))

            def _stream(self, stream: "_SseStream"):
                self.send_response(200)
                self.send_header("Content-Type", "text/event-stream")
                self.send_header("Cache-Control", "no-cache")
                origin = self.headers.get("Origin", "")
                if origin and _cors_allowed(origin):
                    self.send_header("Access-Control-Allow-Origin", origin)
                self.end_headers()
                try:
                    for chunk in stream.chunks():
                        self.wfile.write(chunk)
                        self.wfile.flush()
                except (BrokenPipeError, ConnectionResetError):
                    pass

            def do_GET(self):
                self._dispatch("GET")

            def do_POST(self):
                self._dispatch("POST")

        return Handler

    def serve(self, host: str, port: int) -> ThreadingHTTPServer:
        server = ThreadingHTTPServer((host, port), self.handler_class())
        server.daemon_threads = True
        return server


class _SseStream:
    def __init__(self, trace: TraceLog, since: int = 0, max_seconds: float = 55):
        self.trace, self.since, self.max_seconds = trace, since, max_seconds

    def chunks(self):
        deadline = time.monotonic() + self.max_seconds
        cursor = self.since
        while time.monotonic() < deadline:
            events = self.trace.since(cursor)
            for event in events:
                cursor = event["seq"]
                yield f"data: {json.dumps(event)}\n\n".encode()
            if not events:
                yield b": heartbeat\n\n"
                time.sleep(1)


def http_json(method: str, url: str, body: Optional[dict] = None,
              token: str = "", timeout: float = 10) -> tuple[int, dict]:
    """Small JSON client used by the bus and by cell self-registration."""
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(url, data=data, method=method)
    req.add_header("Content-Type", "application/json")
    if token:
        req.add_header("Authorization", f"Bearer {token}")
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return resp.status, json.loads(resp.read() or b"{}")
    except urllib.error.HTTPError as err:
        try:
            return err.code, json.loads(err.read() or b"{}")
        except Exception:
            return err.code, {}
