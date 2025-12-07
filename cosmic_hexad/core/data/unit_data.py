"""
Unit blueprint registry.

Populate UNIT_BLUEPRINTS with 12 units (see docs). Keep this file data-only.
"""

from dataclasses import dataclass
from typing import Dict, Any


@dataclass(frozen=True)
class UnitBlueprint:
    id: str
    name: str
    cost: int
    origin: str
    class_: str
    stats: Dict[str, float]
    ability: Dict[str, Any]
    role: str


UNIT_BLUEPRINTS: Dict[str, UnitBlueprint] = {
    "STAR_SCOUT": UnitBlueprint(
        id="STAR_SCOUT",
        name="Star Scout",
        cost=1,
        origin="STAR",
        class_="MARKSMAN",
        role="ranged",
        stats={
            "hp": 600,
            "attack_damage": 45,
            "attack_speed": 0.95,
            "attack_range": 4,
            "move_speed": 4.5,
            "armor": 20,
            "magic_resist": 20,
        },
        ability={
            "name": "Piercing Shot",
            "cooldown": 6.0,
            "type": "empowered_attack",
            "bonus_damage_pct": 0.5,
            "pierce_pct": 0.5,
        },
    ),
    "STAR_ORACLE": UnitBlueprint(
        id="STAR_ORACLE",
        name="Star Oracle",
        cost=2,
        origin="STAR",
        class_="CASTER",
        role="ranged",
        stats={
            "hp": 700,
            "attack_damage": 35,
            "attack_speed": 0.80,
            "attack_range": 5,
            "move_speed": 4.0,
            "armor": 20,
            "magic_resist": 25,
        },
        ability={
            "name": "Starlance",
            "cooldown": 7.0,
            "type": "beam",
            "damage": 180,
            "max_targets": 3,
            "range": 3,
            "damage_type": "magic",
        },
    ),
    "STAR_KNIGHT": UnitBlueprint(
        id="STAR_KNIGHT",
        name="Star Knight",
        cost=3,
        origin="STAR",
        class_="VANGUARD",
        role="frontline",
        stats={
            "hp": 1100,
            "attack_damage": 70,
            "attack_speed": 0.85,
            "attack_range": 1,
            "move_speed": 4.2,
            "armor": 40,
            "magic_resist": 30,
        },
        ability={
            "name": "Aegis Dash",
            "cooldown": 8.0,
            "type": "dash_and_shield",
            "damage": 120,
            "damage_type": "magic",
            "dash_range": 3,
            "shield": {"base": 250, "hp_ratio": 0.08, "duration": 4.0},
        },
    ),
    "VOID_SPAWN": UnitBlueprint(
        id="VOID_SPAWN",
        name="Void Spawn",
        cost=1,
        origin="VOID",
        class_="ASSASSIN",
        role="melee",
        stats={
            "hp": 550,
            "attack_damage": 50,
            "attack_speed": 1.0,
            "attack_range": 1,
            "move_speed": 5.5,
            "armor": 20,
            "magic_resist": 20,
        },
        ability={
            "name": "Ambush",
            "cooldown": 8.0,
            "type": "empowered_attack",
            "bonus_damage_pct": 1.2,
            "armor_shred_pct": 0.25,
            "duration": 3.0,
        },
    ),
    "VOID_WARDEN": UnitBlueprint(
        id="VOID_WARDEN",
        name="Void Warden",
        cost=2,
        origin="VOID",
        class_="CASTER",
        role="ranged",
        stats={
            "hp": 750,
            "attack_damage": 40,
            "attack_speed": 0.85,
            "attack_range": 4,
            "move_speed": 4.0,
            "armor": 25,
            "magic_resist": 25,
        },
        ability={
            "name": "Null Bolt",
            "cooldown": 7.0,
            "type": "single_target_burst",
            "damage": 220,
            "damage_type": "magic",
            "armor_shred_pct": 0.30,
            "duration": 4.0,
        },
    ),
    "VOID_REAPER": UnitBlueprint(
        id="VOID_REAPER",
        name="Void Reaper",
        cost=3,
        origin="VOID",
        class_="ASSASSIN",
        role="melee",
        stats={
            "hp": 900,
            "attack_damage": 80,
            "attack_speed": 1.05,
            "attack_range": 1,
            "move_speed": 5.8,
            "armor": 30,
            "magic_resist": 25,
        },
        ability={
            "name": "Execute",
            "cooldown": 9.0,
            "type": "execute_dash",
            "damage": 250,
            "damage_type": "true",
            "missing_hp_ratio": 0.20,
            "dash_range": 4,
            "refund_on_kill_pct": 0.5,
        },
    ),
    "MACHINE_GOLEM": UnitBlueprint(
        id="MACHINE_GOLEM",
        name="Machine Golem",
        cost=1,
        origin="MACHINE",
        class_="VANGUARD",
        role="frontline",
        stats={
            "hp": 700,
            "attack_damage": 45,
            "attack_speed": 0.80,
            "attack_range": 1,
            "move_speed": 4.0,
            "armor": 35,
            "magic_resist": 25,
        },
        ability={
            "name": "Taunt Field",
            "cooldown": 9.0,
            "type": "taunt_shield",
            "radius": 2,
            "duration": 2.0,
            "shield": {"base": 200, "hp_ratio": 0.06},
        },
    ),
    "MACHINE_ARTILLERIST": UnitBlueprint(
        id="MACHINE_ARTILLERIST",
        name="Machine Artillerist",
        cost=2,
        origin="MACHINE",
        class_="MARKSMAN",
        role="ranged",
        stats={
            "hp": 750,
            "attack_damage": 70,
            "attack_speed": 0.75,
            "attack_range": 5,
            "move_speed": 3.8,
            "armor": 25,
            "magic_resist": 20,
        },
        ability={
            "name": "Siege Volley",
            "cooldown": 6.0,
            "type": "splash_attack",
            "damage_pct": 1.5,
            "splash_radius": 2,
            "damage_type": "physical",
        },
    ),
    "MACHINE_OVERMIND": UnitBlueprint(
        id="MACHINE_OVERMIND",
        name="Machine Overmind",
        cost=3,
        origin="MACHINE",
        class_="SUPPORT",
        role="support",
        stats={
            "hp": 950,
            "attack_damage": 45,
            "attack_speed": 0.80,
            "attack_range": 4,
            "move_speed": 4.0,
            "armor": 30,
            "magic_resist": 30,
        },
        ability={
            "name": "Barrier Pulse",
            "cooldown": 8.0,
            "type": "shield_pulse",
            "targets": 3,
            "radius": 3,
            "shield": {"base": 160, "hp_ratio": 0.06, "duration": 3.0},
            "move_speed_bonus_pct": 0.15,
        },
    ),
    "NATURE_SPROUT": UnitBlueprint(
        id="NATURE_SPROUT",
        name="Nature Sprout",
        cost=1,
        origin="NATURE",
        class_="SUPPORT",
        role="support",
        stats={
            "hp": 550,
            "attack_damage": 35,
            "attack_speed": 0.90,
            "attack_range": 4,
            "move_speed": 4.2,
            "armor": 20,
            "magic_resist": 25,
        },
        ability={
            "name": "Renewal",
            "cooldown": 6.0,
            "type": "single_target_heal",
            "heal": 160,
            "attack_speed_bonus_pct": 0.10,
            "buff_duration": 3.0,
        },
    ),
    "NATURE_RANGER": UnitBlueprint(
        id="NATURE_RANGER",
        name="Nature Ranger",
        cost=2,
        origin="NATURE",
        class_="MARKSMAN",
        role="ranged",
        stats={
            "hp": 700,
            "attack_damage": 60,
            "attack_speed": 0.95,
            "attack_range": 4,
            "move_speed": 4.6,
            "armor": 25,
            "magic_resist": 20,
        },
        ability={
            "name": "Piercing Thorn",
            "cooldown": 6.0,
            "type": "empowered_attack",
            "damage_pct": 1.2,
            "slow_pct": 0.20,
            "slow_duration": 3.0,
        },
    ),
    "NATURE_TREANT": UnitBlueprint(
        id="NATURE_TREANT",
        name="Nature Treant",
        cost=3,
        origin="NATURE",
        class_="VANGUARD",
        role="frontline",
        stats={
            "hp": 1200,
            "attack_damage": 65,
            "attack_speed": 0.80,
            "attack_range": 1,
            "move_speed": 3.8,
            "armor": 45,
            "magic_resist": 35,
        },
        ability={
            "name": "Root Surge",
            "cooldown": 8.0,
            "type": "slam_root",
            "radius": 1,
            "damage": 180,
            "damage_type": "magic",
            "root_duration": 1.5,
            "shield": {"base": 150, "duration": 3.0},
        },
    ),
}

# Star level scaling (applied in models.units)
STAR_HP_MULT = 1.85
STAR_AD_MULT = 1.70
STAR_ABILITY_MULT = 1.30


def load_external(data: Dict[str, Dict[str, Any]]) -> None:
    """
    Optional hook to replace in-memory data with external JSON/YAML content.
    """
    global UNIT_BLUEPRINTS
    UNIT_BLUEPRINTS = {k: UnitBlueprint(**v) for k, v in data.items()}
