"""One independently runnable server per Ethos Aegis cell.

    python -m services.cells.cell_server --cell VanguardProbe --port 8711
    AEGIS_BUS_URL=http://127.0.0.1:8710 python -m services.cells VanguardProbe

Environment: AEGIS_CELL_TOKEN (optional bearer), AEGIS_CORS_ORIGINS,
AEGIS_BUS_URL (self-register with the monitor bus), AEGIS_ADVERTISE_URL.
"""
from __future__ import annotations

import argparse
import os
import threading
import time

from .cell_logic import CellRuntime
from .framework import CELL_PORTS, VERSION, ApiError, Service, http_json


def make_cell_service(name: str) -> tuple[Service, CellRuntime]:
    runtime = CellRuntime(name)
    service = Service(name, "AEGIS_CELL_TOKEN")
    service.trace = runtime.trace

    def health(body, query):
        return 200, {"status": "ok", "cell": name, "version": VERSION,
                     "uptime_s": round(time.time() - service.started, 1)}

    def inspect(body, query):
        return 200, runtime.inspect()

    def run(body, query):
        payload = body.get("payload")
        if not isinstance(payload, str):
            raise ApiError(400, "bad_payload", "payload must be a string")
        context = body.get("context") or {}
        if not isinstance(context, dict):
            raise ApiError(400, "bad_context", "context must be an object")
        return 200, runtime.run(payload, context)

    def trace(body, query):
        since = int(query.get("since", 0))
        return 200, {"cell": name, "events": runtime.trace.since(since),
                     "latest": runtime.trace.latest}

    def state(body, query):
        return 200, runtime.state()

    def connect(body, query):
        bus_url = str(body.get("bus_url") or os.environ.get("AEGIS_BUS_URL", ""))
        # Never guess a canonical port: this service may be bound to any
        # host/port. Only an explicitly supplied, env-configured, or
        # bind-populated advertise URL is registered with the bus.
        advertise = str(
            body.get("advertise_url")
            or os.environ.get("AEGIS_ADVERTISE_URL", "")
            or runtime.default_advertise_url
            or ""
        )
        if not bus_url or not advertise:
            raise ApiError(400, "bad_connect",
                           "bus_url and advertise_url are required "
                           "(advertise_url may come from AEGIS_ADVERTISE_URL "
                           "or the actual bind address)")
        status, result = http_json(
            "POST", bus_url.rstrip("/") + "/register",
            {"cell": name, "url": advertise},
            token=os.environ.get("AEGIS_BUS_TOKEN", ""))
        if status != 200:
            raise ApiError(502, "bus_refused", f"bus returned {status}")
        runtime.connected_bus = bus_url
        runtime.trace.emit("connect", "registered with monitor bus")
        return 200, {"cell": name, "connected_bus": bus_url, "bus": result}

    def disconnect(body, query):
        bus_url = runtime.connected_bus or str(body.get("bus_url", ""))
        if bus_url:
            http_json("POST", bus_url.rstrip("/") + "/deregister",
                      {"cell": name}, token=os.environ.get("AEGIS_BUS_TOKEN", ""))
        runtime.connected_bus = None
        runtime.trace.emit("disconnect", "deregistered from monitor bus")
        return 200, {"cell": name, "connected_bus": None}

    def inscribe(body, query):
        findings = body.get("findings")
        if not isinstance(findings, list):
            raise ApiError(400, "bad_findings", "findings must be a list")
        return 200, runtime.inscribe(findings)

    service.route("GET", "/health", health, public=True)
    service.route("GET", "/inspect", inspect, public=True)
    service.route("POST", "/run", run)
    service.route("GET", "/trace", trace)
    service.route("GET", "/state", state)
    service.route("POST", "/connect", connect)
    service.route("POST", "/disconnect", disconnect)
    service.route("POST", "/inscribe", inscribe)
    if name == "CytokineCommand":
        def quarantine(body, query):
            try:
                return 200, runtime.quarantine(str(body.get("cell", "")),
                                               str(body.get("reason", "")))
            except ValueError as err:
                raise ApiError(400, "bad_cell", str(err))

        def release(body, query):
            try:
                return 200, runtime.release(str(body.get("cell", "")))
            except (ValueError, KeyError) as err:
                raise ApiError(400, "bad_cell", str(err))

        service.route("POST", "/quarantine", quarantine)
        service.route("POST", "/release", release)
    return service, runtime


def _self_register(runtime: CellRuntime, advertise: str) -> None:
    bus_url = os.environ.get("AEGIS_BUS_URL", "")
    if not bus_url:
        return
    for _ in range(30):
        status, _ = http_json("POST", bus_url.rstrip("/") + "/register",
                              {"cell": runtime.name, "url": advertise},
                              token=os.environ.get("AEGIS_BUS_TOKEN", ""))
        if status == 200:
            runtime.connected_bus = bus_url
            runtime.trace.emit("connect", "self-registered with monitor bus")
            return
        time.sleep(2)


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description="Ethos Aegis cell server")
    parser.add_argument("--cell", required=True, choices=sorted(CELL_PORTS))
    parser.add_argument("--host", default=os.environ.get("AEGIS_HOST", "127.0.0.1"))
    parser.add_argument("--port", type=int, default=0)
    args = parser.parse_args(argv)
    port = args.port or CELL_PORTS[args.cell]
    service, runtime = make_cell_service(args.cell)
    advertise = os.environ.get("AEGIS_ADVERTISE_URL",
                               f"http://127.0.0.1:{port}")
    runtime.default_advertise_url = advertise
    threading.Thread(target=_self_register, args=(runtime, advertise),
                     daemon=True).start()
    print(f"{args.cell} listening on http://{args.host}:{port}", flush=True)
    service.serve(args.host, port).serve_forever()


if __name__ == "__main__":
    main()
