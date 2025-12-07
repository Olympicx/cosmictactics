"""
HexBoard holds unit placements on the 8x8 grid.
"""

from typing import Dict, Optional, Tuple
import copy

from cosmic_hexad.core.hexmath import neighbors
from cosmic_hexad.core.models.units import UnitInstance

Coord = Tuple[int, int]


class HexBoard:
    width: int = 8
    height: int = 8

    def __init__(self) -> None:
        self._grid: Dict[Coord, UnitInstance] = {}

    def in_bounds(self, q: int, r: int) -> bool:
        return 0 <= q < self.width and 0 <= r < self.height

    def get(self, q: int, r: int) -> Optional[UnitInstance]:
        return self._grid.get((q, r))

    def place(self, unit: UnitInstance, q: int, r: int) -> bool:
        if not self.in_bounds(q, r) or (q, r) in self._grid:
            return False
        unit.q, unit.r = q, r
        self._grid[(q, r)] = unit
        return True

    def move(self, q_from: int, r_from: int, q_to: int, r_to: int) -> bool:
        if not self.in_bounds(q_to, r_to) or (q_to, r_to) in self._grid:
            return False
        unit = self._grid.pop((q_from, r_from), None)
        if unit is None:
            return False
        unit.q, unit.r = q_to, r_to
        self._grid[(q_to, r_to)] = unit
        return True

    def remove(self, q: int, r: int) -> Optional[UnitInstance]:
        return self._grid.pop((q, r), None)

    def neighbors(self, q: int, r: int):
        return neighbors(q, r)

    def iter_units(self):
        return self._grid.values()

    def clone(self) -> "HexBoard":
        new_board = HexBoard()
        for (q, r), unit in self._grid.items():
            copied = copy.deepcopy(unit)
            new_board.place(copied, q, r)
        return new_board
