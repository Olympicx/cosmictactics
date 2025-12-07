"""
Apply passive effects from synergies and items to unit stats prior to combat.
"""

from typing import Dict, List

from cosmic_hexad.core.data.unit_data import UNIT_BLUEPRINTS
from cosmic_hexad.core.logic.items import resolve_item_effects
from cosmic_hexad.core.logic.synergies import board_synergy_effects
from cosmic_hexad.core.models.board import HexBoard
from cosmic_hexad.core.models.units import UnitInstance


def _target_matches(unit: UnitInstance, effect_target: str) -> bool:
    bp = UNIT_BLUEPRINTS.get(unit.blueprint_id)
    if not bp:
        return False
    if effect_target in ("all_allies", "all"):
        return True
    if effect_target == "ranged_allies":
        return bp.stats.get("attack_range", 1) > 1
    if effect_target == "front_rows":
        return unit.r >= 6  # assume player front is rows 6-7
    if effect_target == bp.origin or effect_target == bp.class_:
        return True
    return False


def _apply_stat_mod(unit: UnitInstance, stat: str, value: float) -> None:
    stats = unit.stats
    if stat in ("attack_speed_pct", "move_speed_pct", "ability_power_pct", "healing_received_pct", "healing_given_pct"):
        key = stat.replace("_pct", "")
        stats[key] = stats.get(key, 0) * (1 + value)
    elif stat == "heal_shield_power_pct":
        stats["heal_power"] = stats.get("heal_power", 0) + value
    elif stat == "attack_range_bonus":
        stats["attack_range"] = stats.get("attack_range", 1) + value
    elif stat == "armor_pen_pct":
        stats["armor_pen_pct"] = stats.get("armor_pen_pct", 0) + value
    elif stat == "crit_chance_pct":
        stats["crit_chance"] = stats.get("crit_chance", 0) + value
    elif stat == "armor_flat":
        stats["armor"] = stats.get("armor", 0) + value
    elif stat == "hp_flat":
        unit.max_hp += value
        unit.hp += value
        stats["hp"] = unit.max_hp
    elif stat == "max_hp_pct":
        unit.max_hp *= 1 + value
        unit.hp = unit.max_hp
        stats["hp"] = unit.max_hp
    elif stat == "attack_damage_flat":
        stats["attack_damage"] = stats.get("attack_damage", 0) + value
    else:
        stats[stat] = stats.get(stat, 0) + value


def apply_passive_effects(board: HexBoard) -> None:
    """
    Apply synergy stat_mods and item base/class/origin stat_mods to units on a board.
    Non-stat effects are left for combat-time handling.
    """
    syneffects = board_synergy_effects(board)
    for unit in board.iter_units():
        # reset dynamic fields
        unit.effects = {"on_hit": [], "on_crit": [], "on_cast": [], "on_kill": [], "on_attack_n": [], "combat_start": []}
        unit.periodic_effects = []
        unit.thresholds = []
        unit.ward = None
        unit.ward_timer = 0.0
        unit.regen_pct_per_sec = 0.0
        unit.cheat_death = None
        unit.cheat_death_used = False
        unit.temp_buffs = []
        # Apply synergy stat mods
        for eff in syneffects:
            if not _target_matches(unit, eff.get("target", "")):
                continue
            if eff.get("type") == "stat_mod":
                _apply_stat_mod(unit, eff["stat"], eff["value"])
            elif eff.get("type") == "cooldown_reduction":
                unit.stats["cooldown_reduction"] = unit.stats.get("cooldown_reduction", 0) + eff.get("value_pct", 0)
            elif eff.get("type") == "damage_reduction":
                unit.stats["damage_reduction"] = unit.stats.get("damage_reduction", 0) + eff.get("value_pct", 0)
            elif eff.get("type") == "shield_start":
                shield_pct = eff.get("shield_pct", 0)
                unit.shield += shield_pct * unit.max_hp
            elif eff.get("type") == "regen":
                unit.regen_pct_per_sec += eff.get("value_pct_per_sec", 0)
            elif eff.get("type") == "periodic_heal":
                unit.periodic_effects.append({"interval": eff.get("interval", 0), "heal_pct": eff.get("heal_pct", 0), "timer": eff.get("interval", 0)})
            elif eff.get("type") == "threshold_heal":
                unit.thresholds.append({"hp_pct": eff.get("hp_pct", 0.3), "heal_pct": eff.get("heal_pct", 0.08), "icd": eff.get("icd", 8.0), "cooldown": 0.0})
            elif eff.get("type") == "ward":
                unit.ward = {
                    "trigger_hp_pct": eff.get("trigger_hp_pct", 0.2),
                    "damage_reduction_pct": eff.get("damage_reduction_pct", 0.5),
                    "duration": eff.get("duration", 2.0),
                    "heal_pct": eff.get("heal_pct", 0.10),
                    "active": False,
                    "timer": 0.0,
                }
            elif eff.get("type") == "combat_start_buff":
                unit.effects["combat_start"].append(eff)
            elif eff.get("type") == "on_hit":
                unit.effects["on_hit"].append(eff.get("effect", {}))
            elif eff.get("type") == "on_crit":
                unit.effects["on_crit"].append(eff.get("effect", {}))
            elif eff.get("type") == "on_cast":
                unit.effects["on_cast"].append(eff.get("effect", {}))
            elif eff.get("type") == "on_kill":
                unit.effects["on_kill"].append(eff.get("effect", {}))
            elif eff.get("type") == "on_every_third_cast":
                unit.effects["on_cast"].append({"type": "every_third_cast_team_heal", "value": eff.get("effect", {}).get("value")})
            elif eff.get("type") == "first_attack_bonus":
                unit.effects["on_attack_n"].append({"type": "first_attack_bonus", "damage_pct": eff.get("damage_pct", 0), "min_distance": eff.get("min_distance", 0), "used": False})
            elif eff.get("type") == "on_cast_or_crit":
                # Star shards: treat as both on_cast and on_crit
                shard_eff = eff.get("effect", {})
                unit.effects["on_cast"].append(shard_eff)
                unit.effects["on_crit"].append(shard_eff)
            elif eff.get("type") == "on_death":
                unit.effects.setdefault("on_death", []).append(eff.get("effect", {}))

        # Apply item stat mods
        item_effects = resolve_item_effects(unit.blueprint_id, unit.items)
        for eff in item_effects:
            if eff.get("type") != "stat_mod":
                if eff.get("type") == "cooldown_reduction":
                    unit.stats["cooldown_reduction"] = unit.stats.get("cooldown_reduction", 0) + eff.get("value_pct", eff.get("value", 0))
                elif eff.get("type") == "regen_pct_per_5s":
                    unit.regen_pct_per_sec += eff.get("value", 0) / 5.0
                elif eff.get("type") == "threshold_shield":
                    unit.thresholds.append({"hp_pct": eff.get("hp_pct", 0.3), "shield_pct": eff.get("shield_pct", 0.15), "once": eff.get("once", True), "triggered": False})
                elif eff.get("type") == "on_heal_or_shield":
                    unit.effects["on_cast"].append({"type": "ally_buff_on_heal", "value": eff.get("effect", {}).get("value", eff.get("value", 0)), "duration": eff.get("effect", {}).get("duration", eff.get("duration", 0))})
                elif eff.get("type") == "on_every_nth_attack":
                    unit.effects["on_attack_n"].append({"type": "every_nth_attack", "n": eff.get("n", 3), "effect": eff.get("effect", {})})
                elif eff.get("type") == "on_first_cast":
                    unit.effects["on_cast"].append({"type": "on_first_cast_bonus_damage_pct", "value": eff.get("effect", {}).get("value", eff.get("value", 0))})
                elif eff.get("type") == "on_first_crit":
                    unit.effects["on_crit"].append(eff.get("effect", {}))
                elif eff.get("type") == "on_every_nth_cast":
                    unit.effects["on_cast"].append({"type": "every_nth_cast_extra_heal", "n": eff.get("n", 3), "value_pct": eff.get("effect", {}).get("value_pct", eff.get("value_pct", 0)), "targets": eff.get("effect", {}).get("targets", 1)})
                elif eff.get("type") == "combat_start_heal_aoe":
                    unit.effects["combat_start"].append(eff)
                elif eff.get("type") == "cheat_death":
                    unit.cheat_death = eff
                elif eff.get("type") == "damage_reduction_pct":
                    unit.stats["damage_reduction"] = unit.stats.get("damage_reduction", 0) + eff.get("value", 0)
                elif eff.get("type") == "conditional_evasion":
                    unit.stats["conditional_evasion"] = eff.get("value", 0)
                elif eff.get("type") == "on_kill":
                    unit.effects["on_kill"].append(eff.get("effect", {}))
                continue
            _apply_stat_mod(unit, eff["stat"], eff["value"])
