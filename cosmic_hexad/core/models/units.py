"""
UnitInstance and helpers.
"""

from dataclasses import dataclass, field
from typing import Dict, List, Optional

from cosmic_hexad.core.data.unit_data import UNIT_BLUEPRINTS, STAR_HP_MULT, STAR_AD_MULT, STAR_ABILITY_MULT, UnitBlueprint


@dataclass
class UnitInstance:
    id: str
    owner_id: int
    blueprint_id: str
    star_level: int = 1
    q: int = 0
    r: int = 0
    max_hp: float = 0.0
    hp: float = 0.0
    shield: float = 0.0
    stats: Dict[str, float] = field(default_factory=dict)
    state: str = "idle"  # idle, moving, attacking, casting
    items: List[str] = field(default_factory=list)
    attack_cooldown: float = 0.0
    ability_cooldown: float = 0.0
    move_progress: float = 0.0
    regen_pct_per_sec: float = 0.0
    periodic_effects: List[Dict[str, float]] = field(default_factory=list)
    thresholds: List[Dict[str, float]] = field(default_factory=list)
    ward: Optional[Dict[str, float]] = None
    ward_timer: float = 0.0
    cheat_death: Optional[Dict[str, float]] = None
    cheat_death_used: bool = False
    attack_count: int = 0
    cast_count: int = 0
    first_cast_done: bool = False
    first_crit_done: bool = False
    effects: Dict[str, List[Dict[str, float]]] = field(default_factory=lambda: {"on_hit": [], "on_crit": [], "on_cast": [], "on_kill": [], "on_attack_n": [], "combat_start": []})
    temp_buffs: List[Dict[str, float]] = field(default_factory=list)
    pending_on_hit: List[Dict[str, float]] = field(default_factory=list)
    slow_pct: float = 0.0
    slow_timer: float = 0.0
    root_timer: float = 0.0
    taunt_timer: float = 0.0
    taunt_target_id: Optional[str] = None
    untargetable_ranged_timer: float = 0.0


def spawn_from_blueprint(blueprint_id: str, owner_id: int, *, instance_id: Optional[str] = None, star_level: int = 1) -> UnitInstance:
    """
    Create a UnitInstance from a blueprint id, applying star scaling to stats.
    """
    blueprint = UNIT_BLUEPRINTS.get(blueprint_id)
    if blueprint is None:
        raise KeyError(f"Unknown blueprint_id: {blueprint_id}")
    uid = instance_id or f"{blueprint_id}-{owner_id}"
    stats = blueprint.stats.copy()
    stats.setdefault("ability_power", 1.0)
    stats.setdefault("crit_chance", 0.0)
    max_hp, ad = stats["hp"], stats["attack_damage"]

    if star_level == 2:
        max_hp *= STAR_HP_MULT
        ad *= STAR_AD_MULT
        stats["hp"] = max_hp
        stats["attack_damage"] = ad

    instance = UnitInstance(
        id=uid,
        owner_id=owner_id,
        blueprint_id=blueprint_id,
        star_level=star_level,
        q=0,
        r=0,
        max_hp=max_hp,
        hp=max_hp,
        stats=stats,
    )
    return instance


def apply_star_scaling_to_ability(blueprint: UnitBlueprint, star_level: int) -> Dict[str, float]:
    """
    Return a scaled ability payload (deep-ish copy) depending on star level.
    """
    ability = dict(blueprint.ability)
    if star_level == 2:
        for key in ("damage", "heal"):
            if key in ability:
                ability[key] = ability[key] * STAR_ABILITY_MULT
        for key in ("bonus_damage_pct", "damage_pct"):
            if key in ability:
                ability[key] = ability[key] * STAR_ABILITY_MULT
        if "shield" in ability and isinstance(ability["shield"], dict):
            ability["shield"] = ability["shield"].copy()
            if "base" in ability["shield"]:
                ability["shield"]["base"] = ability["shield"]["base"] * STAR_ABILITY_MULT
    return ability
