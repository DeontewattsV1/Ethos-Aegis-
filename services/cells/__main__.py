"""python -m services.cells <CellName|bus|all> [--port N] [--host H]"""
from __future__ import annotations

import sys

from .framework import CELL_ORDER


def main() -> None:
    args = sys.argv[1:]
    if not args or args[0] in ("-h", "--help"):
        print(__doc__)
        print("cells:", ", ".join(CELL_ORDER))
        return
    target, rest = args[0], args[1:]
    if target == "all":
        from .run_all import main as run_all
        raise SystemExit(run_all(rest))
    if target == "bus":
        from .bus import main as bus_main
        bus_main(rest)
        return
    if target in CELL_ORDER:
        from .cell_server import main as cell_main
        cell_main(["--cell", target, *rest])
        return
    raise SystemExit(f"unknown target {target!r}; expected a cell name, bus, or all")


if __name__ == "__main__":
    main()
