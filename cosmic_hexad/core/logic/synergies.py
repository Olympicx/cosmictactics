"""
Helpers to evaluate active synergies given a set of units.
"""

from collections import Counter
from typing import Dict, List, Tuple

from cosmic_hexad.core.data.unit_data import UNIT_BLUEPRINTS
from cosmic_hexad.core.data.item_data import ITEMS
from cosmic_hexad.core.data.synergy_data import SYNERGIES
from cosmic_hexad.core.models.board import HexBoard
from cosmic_hexad.core.models.units import UnitInstance


def count_synergies(units: List[UnitInstance]) -> Dict[str, int]:
    counts: Counter[str] = Counter()
    for unit in units:
        bp = UNIT_BLUEPRINTS.get(unit.blueprint_id)
        if not bp:
            continue
        counts[bp.origin] += 1
        counts[bp.class_] += 1
        for item_id in unit.items:
            item = ITEMS.get(item_id)
            if item and "adds_origin" in item:
                counts[item["adds_origin"]] += 1
    return dict(counts)


def active_effects(counts: Dict[str, int]) -> List[Dict]:
    effects: List[Dict] = []
    for tag, count in counts.items():
        data = SYNERGIES.get(tag)
        if not data:
            continue
        for threshold in data["thresholds"]:
            if count >= threshold["count"]:
                effects.extend(threshold["effects"])
    return effects


def board_synergy_effects(board: HexBoard) -> List[Dict]:
    units = list(board.iter_units())
    counts = count_synergies(units)
    return active_effects(counts)
