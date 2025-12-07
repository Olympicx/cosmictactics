"""
Helpers to resolve item effects for a given unit.
"""

from typing import Dict, List

from cosmic_hexad.core.data.item_data import ITEMS
from cosmic_hexad.core.data.unit_data import UNIT_BLUEPRINTS


def resolve_item_effects(blueprint_id: str, items: List[str]) -> List[Dict]:
    """
    Aggregate base + class + origin bonuses for items on a unit.
    """
    bp = UNIT_BLUEPRINTS.get(blueprint_id)
    if not bp:
        return []
    origin = bp.origin
    class_ = bp.class_
    effects: List[Dict] = []
    for item_id in items:
        data = ITEMS.get(item_id)
        if not data:
            continue
        effects.extend(data.get("base", []))
        for cls, cls_effects in data.get("class_bonus", {}).items():
            if cls == class_:
                effects.extend(cls_effects)
        for org, org_effects in data.get("origin_bonus", {}).items():
            if org == origin:
                effects.extend(org_effects)
        if "adds_origin" in data:
            # Emblems add a virtual origin tag; caller should update synergy counts accordingly.
            pass
    return effects
