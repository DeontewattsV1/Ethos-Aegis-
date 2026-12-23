"""Per-cell servers: one independently runnable API per Ethos Aegis cell."""
from .framework import BUS_PORT, CELL_ORDER, CELL_PORTS, DEFENSE_CELLS, VERSION

__all__ = ["BUS_PORT", "CELL_ORDER", "CELL_PORTS", "DEFENSE_CELLS", "VERSION"]
