"""
Console harness to run quick battles or tournaments.
"""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from cosmic_hexad.core.logic.combat import simulate_battle
from cosmic_hexad.core.models.board import HexBoard
from cosmic_hexad.core.models.units import spawn_from_blueprint


def main() -> None:
    board_a = HexBoard()
    board_b = HexBoard()

    # Simple demo: two units per side
    board_a.place(spawn_from_blueprint("STAR_KNIGHT", owner_id=0), q=3, r=6)
    board_a.place(spawn_from_blueprint("STAR_SCOUT", owner_id=0), q=4, r=7)

    board_b.place(spawn_from_blueprint("MACHINE_GOLEM", owner_id=1), q=3, r=1)
    board_b.place(spawn_from_blueprint("NATURE_RANGER", owner_id=1), q=4, r=0)

    result = simulate_battle(board_a, board_b)
    print("Battle result:", result)


if __name__ == "__main__":
    main()
