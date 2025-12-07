"""
Item definitions with base, class, and origin bonuses.
"""

from typing import Dict, Any

ITEMS: Dict[str, Dict[str, Any]] = {
    "RADIANT_PRISM": {
        "name": "Radiant Prism",
        "rarity": "core",
        "base": [{"type": "stat_mod", "stat": "attack_speed_pct", "value": 0.15}, {"type": "stat_mod", "stat": "ability_power_pct", "value": 0.10}],
        "class_bonus": {
            "MARKSMAN": [{"type": "on_every_nth_attack", "n": 3, "effect": {"type": "bonus_projectile", "damage_pct": 0.40}}],
            "CASTER": [{"type": "on_first_cast", "effect": {"type": "bonus_damage_pct", "value": 0.20}}],
        },
        "origin_bonus": {"STAR": [{"type": "stat_mod", "stat": "attack_range_bonus", "value": 1}]},
    },
    "ABYSSAL_EDGE": {
        "name": "Abyssal Edge",
        "rarity": "core",
        "base": [{"type": "stat_mod", "stat": "attack_damage_flat", "value": 20}, {"type": "stat_mod", "stat": "crit_chance_pct", "value": 0.10}],
        "class_bonus": {
            "ASSASSIN": [
                {
                    "type": "on_first_crit",
                    "effect": {"type": "bonus_damage_pct", "value": 0.25},
                },
                {"type": "on_first_crit", "effect": {"type": "armor_shred_pct", "value": 0.20, "duration": 2.0}},
            ]
        },
        "origin_bonus": {"VOID": [{"type": "on_hit", "effect": {"type": "current_hp_pct", "value": 0.03, "damage_type": "magic"}}]},
    },
    "HEXSTEP_BOOTS": {
        "name": "Hexstep Boots",
        "rarity": "core",
        "base": [{"type": "stat_mod", "stat": "move_speed_pct", "value": 0.20}],
        "class_bonus": {
            "MARKSMAN": [{"type": "conditional_evasion", "condition": "enemy_adjacent_melee", "value": 0.20}],
            "ASSASSIN": [{"type": "on_kill", "effect": {"type": "move_speed_pct", "value": 0.30, "duration": 3.0}}],
        },
        "origin_bonus": {"VOID": [{"type": "combat_start_buff", "stat": "ranged_untargetable", "duration": 1.0}]},
    },
    "AEGIS_CORE": {
        "name": "Aegis Core",
        "rarity": "core",
        "base": [{"type": "stat_mod", "stat": "armor_flat", "value": 20}, {"type": "stat_mod", "stat": "hp_flat", "value": 200}],
        "class_bonus": {"VANGUARD": [{"type": "damage_reduction_pct", "value": 0.08}]},
        "origin_bonus": {"MACHINE": [{"type": "threshold_shield", "hp_pct": 0.30, "shield_pct": 0.15, "once": True}]},
    },
    "VERDANT_SEED": {
        "name": "Verdant Seed",
        "rarity": "core",
        "base": [{"type": "stat_mod", "stat": "healing_received_pct", "value": 0.10}, {"type": "regen_pct_per_5s", "value": 0.02}],
        "class_bonus": {"SUPPORT": [{"type": "on_heal_or_shield", "effect": {"type": "attack_speed_pct", "value": 0.05, "duration": 3.0}}]},
        "origin_bonus": {"NATURE": [{"type": "combat_start_heal_aoe", "radius": 2, "heal_pct": 0.03}]},
    },
    "CHRONO_BAND": {
        "name": "Chrono Band",
        "rarity": "core",
        "base": [{"type": "cooldown_reduction", "value_pct": 0.10}],
        "class_bonus": {
            "CASTER": [{"type": "on_cast", "effect": {"type": "attack_speed_pct", "value": 0.10, "duration": 4.0, "max_stacks": 2}}],
            "SUPPORT": [{"type": "heal_shield_extension_pct", "value": 0.10}, {"type": "overheal_to_shield_pct", "value": 0.10}],
        },
        "origin_bonus": {"STAR": [{"type": "cheat_death", "duration": 1.0, "once": True}]},
    },
    "SPIRIT_BLOOM": {
        "name": "Spirit Bloom",
        "rarity": "core",
        "base": [{"type": "stat_mod", "stat": "ability_power_pct", "value": 0.05}, {"type": "stat_mod", "stat": "healing_given_pct", "value": 0.05}],
        "class_bonus": {"SUPPORT": [{"type": "on_every_nth_cast", "n": 3, "effect": {"type": "extra_heal", "value_pct": 0.50, "targets": 1}}]},
        "origin_bonus": {"NATURE": [{"type": "on_ally_death", "effect": {"type": "heal_lowest_pct", "value": 0.08, "icd": 6.0}}]},
    },
    "STAR_EMBLEM": {
        "name": "Star Emblem",
        "rarity": "emblem",
        "base": [{"type": "stat_mod", "stat": "attack_speed_pct", "value": 0.10}, {"type": "stat_mod", "stat": "ability_power_pct", "value": 0.10}],
        "adds_origin": "STAR",
    },
    "VOID_EMBLEM": {
        "name": "Void Emblem",
        "rarity": "emblem",
        "base": [{"type": "stat_mod", "stat": "armor_pen_pct", "value": 0.10}],
        "adds_origin": "VOID",
    },
}


def load_external(data: Dict[str, Dict[str, Any]]) -> None:
    ITEMS.clear()
    ITEMS.update(data)
