"""Launch the bus + all 14 cell servers on localhost (no Docker needed).

    python -m services.cells.run_all            # bus :8710, cells :8711-:8724
    python -m services.cells.run_all --check    # boot, verify, exit

Each cell still serves its own port/API and registers with the bus;
--processes runs every server as its own OS process instead of threads.
"""
from __future__ import annotations

import argparse
import os
import subprocess
import sys
import threading
import time

from .bus import make_bus_service
from .cell_server import make_cell_service
from .framework import BUS_PORT, CELL_ORDER, CELL_PORTS, http_json


def _serve(service, host: str, port: int) -> threading.Thread:
    server = service.serve(host, port)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    return thread


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Run bus + all cell servers")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--bus-port", type=int, default=BUS_PORT)
    parser.add_argument("--processes", action="store_true",
                        help="one OS process per server")
    parser.add_argument("--check", action="store_true",
                        help="boot everything, verify registration, exit")
    args = parser.parse_args(argv)
    bus_url = f"http://{args.host}:{args.bus_port}"
    os.environ.setdefault("AEGIS_BUS_URL", bus_url)
    children: list[subprocess.Popen] = []

    if args.processes:
        env = dict(os.environ, AEGIS_BUS_URL=bus_url)
        children.append(subprocess.Popen(
            [sys.executable, "-m", "services.cells.bus",
             "--host", args.host, "--port", str(args.bus_port)], env=env))
        for name in CELL_ORDER:
            children.append(subprocess.Popen(
                [sys.executable, "-m", "services.cells.cell_server",
                 "--cell", name, "--host", args.host,
                 "--port", str(CELL_PORTS[name])],
                env=dict(env, AEGIS_ADVERTISE_URL=
                         f"http://{args.host}:{CELL_PORTS[name]}")))
    else:
        bus_service, _ = make_bus_service()
        _serve(bus_service, args.host, args.bus_port)
        for name in CELL_ORDER:
            service, runtime = make_cell_service(name)
            cell_url = f"http://{args.host}:{CELL_PORTS[name]}"
            runtime.default_advertise_url = cell_url
            _serve(service, args.host, CELL_PORTS[name])
            status, _ = http_json("POST", bus_url + "/register",
                                  {"cell": name, "url": cell_url},
                                  token=os.environ.get("AEGIS_BUS_TOKEN", ""))
            if status == 200:
                runtime.connected_bus = bus_url

    deadline = time.time() + 30
    connected = 0
    while time.time() < deadline:
        status, result = http_json("GET", bus_url + "/cells",
                                   token=os.environ.get("AEGIS_BUS_TOKEN", ""))
        if status == 200:
            connected = sum(1 for c in result["cells"] if c["connected"])
            if connected == len(CELL_ORDER):
                break
        time.sleep(0.5)
    print(f"MonitorBus {bus_url} — {connected}/{len(CELL_ORDER)} cells connected")
    for name in CELL_ORDER:
        print(f"  {name:<26} http://{args.host}:{CELL_PORTS[name]}")
    if args.check:
        for child in children:
            child.terminate()
        return 0 if connected == len(CELL_ORDER) else 1
    try:
        while True:
            time.sleep(3600)
    except KeyboardInterrupt:
        for child in children:
            child.terminate()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
