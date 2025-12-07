"""
PlayerState: shop, bench, board, inventory.
"""

from dataclasses import dataclass, field
from typing import List, Dict, Any

from cosmic_hexad.core.models.board import HexBoard
from cosmic_hexad.core.models.units import spawn_from_blueprint


@dataclass
class PlayerState:
    id: int
    hp: int = 50
    gold: int = 5
    level: int = 1
    board: HexBoard = field(default_factory=HexBoard)
    bench: List[str] = field(default_factory=list)
    inventory: List[str] = field(default_factory=list)
    shop: List[str] = field(default_factory=list)

    def generate_shop(self) -> None:
        # TODO: pull from unit pool/odds
        self.shop = []

    def buy_unit(self, unit_id: str, cost: int) -> bool:
        if self.gold < cost:
            return False
        self.gold -= cost
        self.bench.append(unit_id)
        return True

    def sell_unit(self, unit_id: str, refund: int) -> bool:
        if unit_id not in self.bench:
            return False
        self.bench.remove(unit_id)
        self.gold += refund
        return True

    def reroll_shop(self, cost: int = 2) -> bool:
        if self.gold < cost:
            return False
        self.gold -= cost
        self.generate_shop()
        return True

    def place_unit(self, unit_id: str, q: int, r: int) -> bool:
        """
        Spawn a UnitInstance from the bench and place it on the board.
        """
        if unit_id not in self.bench:
            return False
        unit = spawn_from_blueprint(unit_id, owner_id=self.id)
        placed = self.board.place(unit=unit, q=q, r=r)
        if placed:
            self.bench.remove(unit_id)
        return placed
