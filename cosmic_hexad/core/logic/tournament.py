"""
8-player tournament flow.
"""

from dataclasses import dataclass, field
from typing import List

from cosmic_hexad.core.logic.combat import simulate_battle
from cosmic_hexad.core.logic.player import PlayerState


@dataclass
class Tournament:
    players: List[PlayerState] = field(default_factory=list)
    round_number: int = 1

    def alive_players(self) -> List[PlayerState]:
        return [p for p in self.players if p.hp > 0]

    def run_round(self) -> None:
        """
        Run one full round: shop phase (bots/human elsewhere), pairings, combats, HP application.
        """
        # TODO: implement pairing, ghost logic, damage calculation.
        return

