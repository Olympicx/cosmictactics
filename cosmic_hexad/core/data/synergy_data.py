"""
Origin and class synergy definitions.

Each entry includes thresholds and effects for activation.
Effects are descriptive dicts to be interpreted by combat logic.
"""

from typing import Dict, Any, List


Synergy = Dict[str, Any]

SYNERGIES: Dict[str, Synergy] = {
    # Origins
    "STAR": {
        "kind": "origin",
        "thresholds": [
            {"count": 2, "effects": [{"type": "stat_mod", "target": "ranged_allies", "stat": "attack_speed_pct", "value": 0.10}]},
            {"count": 3, "effects": [{"type": "stat_mod", "target": "STAR", "stat": "ability_power_pct", "value": 0.10}]},
            {
                "count": 4,
                "effects": [
                    {"type": "stat_mod", "target": "all_allies", "stat": "attack_speed_pct", "value": 0.20},
                    {"type": "stat_mod", "target": "STAR", "stat": "attack_range_bonus", "value": 1},
                ],
            },
            {
                "count": 6,
                "effects": [
                    {
                        "type": "on_cast_or_crit",
                        "target": "STAR",
                        "effect": {"type": "bonus_projectile", "damage_pct": 0.30, "max_targets": 1},
                    }
                ],
            },
        ],
    },
    "VOID": {
        "kind": "origin",
        "thresholds": [
            {"count": 2, "effects": [{"type": "stat_mod", "target": "VOID", "stat": "armor_pen_pct", "value": 0.20}]},
            {"count": 3, "effects": [{"type": "on_hit", "target": "VOID", "effect": {"type": "missing_hp_pct", "value": 0.03}}]},
            {
                "count": 4,
                "effects": [
                    {"type": "stat_mod", "target": "VOID", "stat": "armor_pen_pct", "value": 0.40},
                    {"type": "on_hit", "target": "all_allies", "effect": {"type": "bonus_damage_vs_shielded_pct", "value": 0.10}},
                ],
            },
            {
                "count": 6,
                "effects": [
                    {"type": "combat_start_buff", "target": "VOID", "stat": "armor_ignore_pct", "value": 0.75, "duration": 3.0},
                    {"type": "combat_start_buff", "target": "VOID", "stat": "move_speed_pct", "value": 0.25, "duration": 3.0},
                ],
            },
        ],
    },
    "MACHINE": {
        "kind": "origin",
        "thresholds": [
            {"count": 2, "effects": [{"type": "stat_mod", "target": "MACHINE", "stat": "max_hp_pct", "value": 0.10}]},
            {
                "count": 3,
                "effects": [
                    {"type": "stat_mod", "target": "MACHINE", "stat": "max_hp_pct", "value": 0.18},
                    {"type": "regen", "target": "MACHINE", "value_pct_per_sec": 0.01},
                ],
            },
            {
                "count": 4,
                "effects": [
                    {"type": "stat_mod", "target": "MACHINE", "stat": "max_hp_pct", "value": 0.25},
                    {"type": "regen", "target": "MACHINE", "value_pct_per_sec": 0.02},
                    {"type": "shield_start", "target": "MACHINE", "shield_pct": 0.15},
                ],
            },
            {
                "count": 6,
                "effects": [
                    {
                        "type": "on_death",
                        "target": "MACHINE",
                        "effect": {"type": "power_core", "ally_as_pct": 0.10, "ally_shield_pct": 0.08, "explosion_damage": 150},
                    }
                ],
            },
        ],
    },
    "NATURE": {
        "kind": "origin",
        "thresholds": [
            {"count": 2, "effects": [{"type": "stat_mod", "target": "all_allies", "stat": "healing_received_pct", "value": 0.15}]},
            {"count": 3, "effects": [{"type": "threshold_heal", "target": "all_allies", "hp_pct": 0.30, "heal_pct": 0.08, "icd": 8.0}]},
            {"count": 4, "effects": [{"type": "periodic_heal", "target": "all_allies", "heal_pct": 0.05, "interval": 5.0}]},
            {
                "count": 6,
                "effects": [
                    {
                        "type": "ward",
                        "target": "all_allies",
                        "trigger_hp_pct": 0.20,
                        "damage_reduction_pct": 0.50,
                        "duration": 2.0,
                        "heal_pct": 0.10,
                    }
                ],
            },
        ],
    },
    # Classes
    "VANGUARD": {
        "kind": "class",
        "thresholds": [
            {"count": 2, "effects": [{"type": "stat_mod", "target": "VANGUARD", "stat": "armor_flat", "value": 15}]},
            {
                "count": 3,
                "effects": [
                    {"type": "stat_mod", "target": "VANGUARD", "stat": "armor_flat", "value": 25},
                    {"type": "stat_mod", "target": "front_rows", "stat": "armor_flat", "value": 10},
                ],
            },
            {"count": 4, "effects": [{"type": "damage_reduction", "target": "VANGUARD", "value_pct": 0.10}]},
        ],
    },
    "MARKSMAN": {
        "kind": "class",
        "thresholds": [
            {"count": 2, "effects": [{"type": "stat_mod", "target": "MARKSMAN", "stat": "attack_range_bonus", "value": 1}, {"type": "stat_mod", "target": "MARKSMAN", "stat": "attack_speed_pct", "value": 0.10}]},
            {"count": 3, "effects": [{"type": "stat_mod", "target": "MARKSMAN", "stat": "crit_chance_pct", "value": 0.20}]},
            {"count": 4, "effects": [{"type": "on_crit", "target": "MARKSMAN", "effect": {"type": "bleed", "duration": 3.0, "damage_pct": 0.15}}]},
        ],
    },
    "ASSASSIN": {
        "kind": "class",
        "thresholds": [
            {"count": 2, "effects": [{"type": "combat_start_buff", "target": "ASSASSIN", "stat": "move_speed_pct", "value": 0.30, "duration": 4.0}]},
            {"count": 3, "effects": [{"type": "first_attack_bonus", "target": "ASSASSIN", "damage_pct": 1.0, "min_distance": 2}]},
            {"count": 4, "effects": [{"type": "on_kill", "target": "ASSASSIN", "effect": {"type": "attack_speed_pct", "value": 0.20, "duration": 4.0, "untargetable_non_adjacent": 1.0}}]},
        ],
    },
    "CASTER": {
        "kind": "class",
        "thresholds": [
            {"count": 2, "effects": [{"type": "stat_mod", "target": "CASTER", "stat": "ability_power_pct", "value": 0.20}]},
            {"count": 3, "effects": [{"type": "stat_mod", "target": "CASTER", "stat": "ability_power_pct", "value": 0.40}, {"type": "cooldown_reduction", "target": "CASTER", "value_pct": 0.15}]},
            {"count": 4, "effects": [{"type": "on_cast", "target": "CASTER", "effect": {"type": "shield_pct_max_hp", "value": 0.08, "duration": 3.0, "attack_speed_pct": 0.10}}]},
        ],
    },
    "SUPPORT": {
        "kind": "class",
        "thresholds": [
            {"count": 2, "effects": [{"type": "stat_mod", "target": "SUPPORT", "stat": "heal_shield_power_pct", "value": 0.25}]},
            {"count": 3, "effects": [{"type": "on_cast", "target": "SUPPORT", "effect": {"type": "team_as_pct", "value": 0.04, "max_stacks": 3}}]},
            {"count": 4, "effects": [{"type": "on_every_third_cast", "target": "SUPPORT", "effect": {"type": "team_heal_pct_max_hp", "value": 0.04}}]},
        ],
    },
}


def load_external(data: Dict[str, Dict[str, Any]]) -> None:
    SYNERGIES.clear()
    SYNERGIES.update(data)
