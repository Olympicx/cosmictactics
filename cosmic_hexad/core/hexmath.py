"""
Hex math utilities for an 8x8 odd-r offset grid.
"""

from typing import Iterable, Tuple

Coord = Tuple[int, int]


def neighbors(q: int, r: int) -> Iterable[Coord]:
    """
    Return up to 6 neighboring coords for an odd-r offset layout.
    """
    if r % 2 == 0:
        deltas = [(-1, -1), (0, -1), (-1, 0), (1, 0), (-1, 1), (0, 1)]
    else:
        deltas = [(0, -1), (1, -1), (-1, 0), (1, 0), (0, 1), (1, 1)]
    return ((q + dq, r + dr) for dq, dr in deltas)


def cube_coords(q: int, r: int) -> Tuple[int, int, int]:
    """
    Convert odd-r to cube coordinates for distance math.
    """
    x = q - (r - (r & 1)) // 2
    z = r
    y = -x - z
    return x, y, z


def hex_distance(aq: int, ar: int, bq: int, br: int) -> int:
    """
    Cube distance between two hexes.
    """
    ax, ay, az = cube_coords(aq, ar)
    bx, by, bz = cube_coords(bq, br)
    return max(abs(ax - bx), abs(ay - by), abs(az - bz))


def hex_to_world(q: int, r: int, size: float = 1.0) -> Tuple[float, float]:
    """
    Map hex coords to 2D world coords for rendering (x, z plane).
    """
    x = size * (3**0.5 * (q + 0.5 * (r & 1)))
    z = size * (1.5 * r)
    return x, z

