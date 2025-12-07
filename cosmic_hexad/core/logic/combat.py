"""
Battle simulation loop with simplified yet feature-complete rules for v1.
"""

import random
from typing import Any, Dict, List, Optional, Tuple

from cosmic_hexad.core.data.unit_data import UNIT_BLUEPRINTS
from cosmic_hexad.core.hexmath import hex_distance, neighbors
from cosmic_hexad.core.logic.buffs import apply_passive_effects
from cosmic_hexad.core.models.board import HexBoard
from cosmic_hexad.core.models.units import UnitInstance, apply_star_scaling_to_ability

TickEvent = Dict[str, Any]
Coord = Tuple[int, int]


def _apply_damage(target: UnitInstance, dmg: float, dmg_type: str = "physical", ignore_pct: float = 0.0) -> float:
    """
    Apply damage to shield then HP. Returns actual damage dealt to HP.
    """
    # Evasion (simplified, physical only)
    evasion = target.stats.get("conditional_evasion", 0) or target.stats.get("evasion", 0)
    if dmg_type == "physical" and evasion and random.random() < evasion:
        return 0.0

    reduced = dmg
    if dmg_type == "physical":
        armor = target.stats.get("armor", 0)
        effective_armor = max(0, armor * (1 - ignore_pct))
        reduced = dmg * 100 / (100 + effective_armor)
    elif dmg_type == "magic":
        mr = target.stats.get("magic_resist", 0)
        reduced = dmg * 100 / (100 + max(0, mr))
    # true damage unchanged

    dr = target.stats.get("damage_reduction", 0)
    if dr:
        reduced *= max(0, 1 - dr)

    if target.shield > 0:
        absorbed = min(target.shield, reduced)
        target.shield -= absorbed
        reduced -= absorbed

    projected = target.hp - reduced
    if projected <= 0 and target.cheat_death and not target.cheat_death_used:
        target.cheat_death_used = True
        target.hp = 1
        return max(0, target.hp - projected)

    target.hp = projected
    return max(reduced, 0)


def _apply_temp_buff(unit: UnitInstance, stat: str, mult: float, duration: float) -> None:
    if mult == 0 or duration <= 0:
        return
    unit.stats[stat] = unit.stats.get(stat, 0) * (1 + mult)
    unit.temp_buffs.append({"stat": stat, "revert": 1 / (1 + mult), "timer": duration})


def _apply_slow(target: UnitInstance, pct: float, duration: float) -> None:
    target.slow_pct = max(target.slow_pct, pct)
    target.slow_timer = max(target.slow_timer, duration)


def _apply_root(target: UnitInstance, duration: float) -> None:
    target.root_timer = max(target.root_timer, duration)


def _apply_taunt(unit: UnitInstance, enemies: List[UnitInstance], radius: int, duration: float) -> None:
    for enemy in enemies:
        if hex_distance(unit.q, unit.r, enemy.q, enemy.r) <= radius:
            enemy.taunt_target_id = unit.id
            enemy.taunt_timer = duration


def _process_power_core(unit: UnitInstance, power_cores: List[Dict[str, Any]], events: List[TickEvent]) -> None:
    for core in list(power_cores):
        if core["q"] == unit.q and core["r"] == unit.r:
            if core["owner_id"] == unit.owner_id:
                unit.shield += unit.max_hp * core.get("ally_shield_pct", 0.08)
                _apply_temp_buff(unit, "attack_speed", core.get("ally_as_pct", 0.10), duration=99)
                events.append({"t": None, "action": "power_core_buff", "actor": unit.id})
            else:
                dmg = core.get("explosion_damage", 150)
                dealt = _apply_damage(unit, dmg, "magic")
                events.append({"t": None, "action": "power_core_explosion", "actor": f"core-{core['owner_id']}", "target": unit.id, "value": dealt})
            power_cores.remove(core)


def _pick_target(unit: UnitInstance, enemies: List[UnitInstance], enemy_board: HexBoard) -> Optional[UnitInstance]:
    if not enemies:
        return None
    if unit.taunt_timer > 0 and unit.taunt_target_id:
        for e in enemies:
            if e.id == unit.taunt_target_id:
                return e
    enemies_sorted = sorted(
        enemies,
        key=lambda e: (
            hex_distance(unit.q, unit.r, e.q, e.r),
            e.hp,
            e.r,
            e.q,
        ),
    )
    for e in enemies_sorted:
        dist = hex_distance(unit.q, unit.r, e.q, e.r)
        if e.stats.get("untargetable_non_adjacent") and dist > 1:
            continue
        if e.untargetable_ranged_timer > 0 and dist > 1:
            continue
        return e
    return None


def _step_move(unit: UnitInstance, target: UnitInstance, board: HexBoard, dt: float, power_cores: List[Dict[str, Any]], events: List[TickEvent]) -> None:
    dist = hex_distance(unit.q, unit.r, target.q, target.r)
    if dist <= unit.stats.get("attack_range", 1):
        return
    if unit.root_timer > 0:
        return
    move_speed = unit.stats.get("move_speed", 0) * (1 - unit.slow_pct)
    unit.move_progress += move_speed * dt
    if unit.move_progress < 1:
        return
    steps = int(unit.move_progress)
    unit.move_progress -= steps
    for _ in range(steps):
        best_neighbor: Optional[Coord] = None
        best_dist = hex_distance(unit.q, unit.r, target.q, target.r)
        for nq, nr in neighbors(unit.q, unit.r):
            if not board.in_bounds(nq, nr) or board.get(nq, nr):
                continue
            ndist = hex_distance(nq, nr, target.q, target.r)
            if ndist < best_dist:
                best_dist = ndist
                best_neighbor = (nq, nr)
        if best_neighbor:
            board.move(unit.q, unit.r, best_neighbor[0], best_neighbor[1])
            _process_power_core(unit, power_cores, events)
        else:
            break


def _handle_thresholds(unit: UnitInstance, dt: float) -> None:
    if unit.thresholds:
        for thresh in unit.thresholds:
            if "cooldown" in thresh:
                thresh["cooldown"] = max(0.0, thresh.get("cooldown", 0) - dt)
            if unit.hp <= unit.max_hp * thresh.get("hp_pct", 0) and thresh.get("cooldown", 0) <= 0:
                if "heal_pct" in thresh:
                    heal = unit.max_hp * thresh["heal_pct"]
                    unit.hp = min(unit.max_hp, unit.hp + heal)
                    thresh["cooldown"] = thresh.get("icd", 0)
                if "shield_pct" in thresh and not thresh.get("triggered", False):
                    unit.shield += unit.max_hp * thresh["shield_pct"]
                    if thresh.get("once"):
                        thresh["triggered"] = True

    if unit.ward and not unit.ward.get("active", False):
        if unit.hp <= unit.max_hp * unit.ward.get("trigger_hp_pct", 0.2):
            unit.ward["active"] = True
            unit.ward_timer = unit.ward.get("duration", 2.0)
            unit.stats["damage_reduction"] = unit.stats.get("damage_reduction", 0) + unit.ward.get("damage_reduction_pct", 0)
    if unit.ward and unit.ward.get("active", False):
        unit.ward_timer = max(0.0, unit.ward_timer - dt)
        if unit.ward_timer <= 0:
            unit.ward["active"] = False
            unit.stats["damage_reduction"] = max(0.0, unit.stats.get("damage_reduction", 0) - unit.ward.get("damage_reduction_pct", 0))
            heal_pct = unit.ward.get("heal_pct", 0)
            if heal_pct:
                unit.hp = min(unit.max_hp, unit.hp + unit.max_hp * heal_pct)


def _prepare_units(board: HexBoard) -> Dict[str, Dict[str, Any]]:
    cache: Dict[str, Dict[str, Any]] = {}
    for unit in board.iter_units():
        bp = UNIT_BLUEPRINTS.get(unit.blueprint_id)
        if not bp:
            continue
        cache[unit.id] = apply_star_scaling_to_ability(bp, unit.star_level)
    return cache


def _apply_combat_start_effects(board: HexBoard) -> None:
    for unit in board.iter_units():
        for eff in unit.effects.get("combat_start", []):
            if eff.get("type") == "combat_start_heal_aoe":
                radius = eff.get("radius", 1)
                heal_pct = eff.get("heal_pct", 0)
                for ally in board.iter_units():
                    if hex_distance(unit.q, unit.r, ally.q, ally.r) <= radius:
                        ally.hp = min(ally.max_hp, ally.hp + ally.max_hp * heal_pct)
            else:
                stat = eff.get("stat")
                if stat == "ranged_untargetable":
                    unit.untargetable_ranged_timer = eff.get("duration", 1.0)
                elif stat == "move_speed_pct":
                    unit.stats["move_speed"] = unit.stats.get("move_speed", 0) * (1 + eff.get("value", eff.get("value_pct", 0)))
                elif stat == "armor_ignore_pct":
                    unit.stats["armor_ignore_pct"] = eff.get("value", eff.get("value_pct", 0))
                elif stat:
                    unit.stats[stat] = unit.stats.get(stat, 0) + eff.get("value", eff.get("value_pct", 0))


def _tick_regen_and_periodic(board: HexBoard, dt: float) -> None:
    for unit in board.iter_units():
        if unit.regen_pct_per_sec:
            unit.hp = min(unit.max_hp, unit.hp + unit.max_hp * unit.regen_pct_per_sec * dt)
        remaining = []
        for effect in unit.periodic_effects:
            effect["timer"] = effect.get("timer", 0) - dt
            if effect["timer"] <= 0:
                heal = unit.max_hp * effect.get("heal_pct", 0)
                if heal:
                    unit.hp = min(unit.max_hp, unit.hp + heal)
                dmg = effect.get("damage", 0)
                if dmg:
                    _apply_damage(unit, dmg, "true")
                    effect["duration"] = effect.get("duration", 0) - effect.get("interval", 1.0)
                    if effect.get("duration", 0) <= 0:
                        continue
                effect["timer"] = effect.get("interval", 1.0)
            remaining.append(effect)
        unit.periodic_effects = remaining

        still = []
        for buff in unit.temp_buffs:
            buff["timer"] -= dt
            if buff["timer"] <= 0:
                if buff.get("stat") and "revert" in buff:
                    unit.stats[buff["stat"]] = unit.stats.get(buff["stat"], 0) * buff["revert"]
                if buff.get("flag"):
                    unit.stats.pop(buff["flag"], None)
                continue
            still.append(buff)
        unit.temp_buffs = still


def _bonus_projectile(unit: UnitInstance, enemies_board: HexBoard, eff: Dict[str, Any], events: List[TickEvent]) -> None:
    enemies = [u for u in enemies_board.iter_units() if u.hp > 0]
    if not enemies:
        return
    target = _pick_target(unit, enemies, enemies_board)
    if not target:
        return
    dmg = unit.stats.get("attack_damage", 0) * eff.get("damage_pct", 0.3)
    dealt = _apply_damage(target, dmg, "magic")
    events.append({"t": None, "action": "bonus_projectile", "actor": unit.id, "target": target.id, "value": dealt})


def _handle_on_hit(unit: UnitInstance, target: UnitInstance, effects: List[Dict[str, Any]], events: List[TickEvent]) -> None:
    ignore_pct = unit.stats.get("armor_pen_pct", 0) + unit.stats.get("armor_ignore_pct", 0)
    for eff in effects:
        if eff.get("type") == "missing_hp_pct":
            bonus = max(0, target.max_hp - target.hp) * eff.get("value", 0)
            dealt = _apply_damage(target, bonus, eff.get("damage_type", "physical"), ignore_pct=ignore_pct)
            events.append({"t": None, "action": "on_hit", "actor": unit.id, "target": target.id, "value": dealt})
        elif eff.get("type") == "current_hp_pct":
            bonus = target.hp * eff.get("value", 0)
            dealt = _apply_damage(target, bonus, eff.get("damage_type", "physical"), ignore_pct=ignore_pct)
            events.append({"t": None, "action": "on_hit", "actor": unit.id, "target": target.id, "value": dealt})
        elif eff.get("type") == "bonus_damage_vs_shielded_pct" and target.shield > 0:
            bonus = unit.stats.get("attack_damage", 0) * eff.get("value", 0)
            dealt = _apply_damage(target, bonus, "physical", ignore_pct=ignore_pct)
            events.append({"t": None, "action": "on_hit", "actor": unit.id, "target": target.id, "value": dealt})
        elif eff.get("type") == "armor_shred_pct":
            shred = eff.get("value", 0)
            duration = eff.get("duration", 2.0)
            target.stats["armor"] = target.stats.get("armor", 0) * (1 - shred)
            target.temp_buffs.append({"stat": "armor", "revert": 1 / max(0.01, 1 - shred), "timer": duration})


def _handle_on_crit(unit: UnitInstance, target: UnitInstance, enemies_board: HexBoard, effects: List[Dict[str, Any]], last_damage: float, events: List[TickEvent]) -> None:
    for eff in effects:
        if eff.get("type") == "bleed":
            dmg_pct = eff.get("damage_pct", 0.0)
            duration = eff.get("duration", 0)
            tick = (last_damage * dmg_pct) / max(1, int(duration / 1.0))
            target.periodic_effects.append({"interval": 1.0, "heal_pct": 0.0, "damage": tick, "duration": duration, "timer": 1.0})
        elif eff.get("type") == "bonus_projectile":
            _bonus_projectile(unit, enemies_board, eff=eff, events=events)
        elif eff.get("type") == "armor_shred_pct":
            shred = eff.get("value", 0)
            duration = eff.get("duration", 2.0)
            target.stats["armor"] = target.stats.get("armor", 0) * (1 - shred)
            target.temp_buffs.append({"stat": "armor", "revert": 1 / max(0.01, 1 - shred), "timer": duration})


def _handle_on_kill(unit: UnitInstance, effects: List[Dict[str, Any]]) -> None:
    for eff in effects:
        if eff.get("type") == "attack_speed_pct":
            _apply_temp_buff(unit, "attack_speed", eff.get("value", 0), eff.get("duration", 0))
        elif eff.get("type") == "move_speed_pct":
            _apply_temp_buff(unit, "move_speed", eff.get("value", 0), eff.get("duration", 0))
        elif eff.get("type") == "untargetable_non_adjacent":
            unit.stats["untargetable_non_adjacent"] = True
            unit.temp_buffs.append({"flag": "untargetable_non_adjacent", "timer": eff.get("duration", 1.0)})


def _attack(unit: UnitInstance, target: UnitInstance, enemies_board: HexBoard, events: List[TickEvent]) -> Tuple[float, bool]:
    dmg = unit.stats.get("attack_damage", 0)
    bonus = unit.stats.pop("empowered_bonus_pct", 0)
    if bonus:
        dmg *= 1 + bonus
    crit_chance = unit.stats.get("crit_chance", 0)
    crit_mult = 1.75
    is_crit = False
    if random.random() < crit_chance:
        dmg *= crit_mult
        is_crit = True
        events.append({"t": None, "action": "crit", "actor": unit.id, "target": target.id})
    ignore_pct = unit.stats.get("armor_pen_pct", 0) + unit.stats.get("armor_ignore_pct", 0)
    dealt = _apply_damage(target, dmg, "physical", ignore_pct=ignore_pct)
    events.append({"t": None, "action": "attack", "actor": unit.id, "target": target.id, "value": dealt})
    for eff in unit.pending_on_hit:
        if eff.get("type") == "slow":
            _apply_slow(target, eff.get("value", 0), eff.get("duration", 0))
        elif eff.get("type") == "armor_shred":
            pct = eff.get("value", 0)
            duration = eff.get("duration", 0)
            target.stats["armor"] = target.stats.get("armor", 0) * (1 - pct)
            target.temp_buffs.append({"stat": "armor", "revert": 1 / max(0.01, 1 - pct), "timer": duration})
        elif eff.get("type") == "pierce":
            others = [e for e in enemies_board.iter_units() if e.id != target.id and e.hp > 0]
            if others:
                extra_target = sorted(others, key=lambda e: hex_distance(target.q, target.r, e.q, e.r))[0]
                extra = dealt * eff.get("pct", 0.5)
                _apply_damage(extra_target, extra, "physical", ignore_pct=ignore_pct)
                events.append({"t": None, "action": "pierce", "actor": unit.id, "target": extra_target.id, "value": extra})
    unit.pending_on_hit = []
    return dealt, is_crit


def _execute_ability(unit: UnitInstance, target: Optional[UnitInstance], board_enemies: List[UnitInstance], ally_board: HexBoard, enemy_board: HexBoard, events: List[TickEvent], ability_cache: Dict[str, Dict[str, Any]]) -> bool:
    ability = ability_cache.get(unit.id)
    if not ability:
        return False
    ab_type = ability.get("type")
    ap = unit.stats.get("ability_power", 1.0)
    bonus_mult = 1.0
    if not unit.first_cast_done:
        for eff in unit.effects.get("on_cast", []):
            if eff.get("type") == "on_first_cast_bonus_damage_pct":
                bonus_mult += eff.get("value", 0)
        unit.first_cast_done = True
    if ab_type == "empowered_attack":
        unit.stats["empowered_bonus_pct"] = ability.get("bonus_damage_pct", ability.get("damage_pct", 0))
        unit.pending_on_hit = []
        if "armor_shred_pct" in ability:
            unit.pending_on_hit.append({"type": "armor_shred", "value": ability.get("armor_shred_pct", 0), "duration": ability.get("duration", 3.0)})
        if "slow_pct" in ability:
            unit.pending_on_hit.append({"type": "slow", "value": ability.get("slow_pct", 0), "duration": ability.get("slow_duration", ability.get("duration", 3.0))})
        if "pierce_pct" in ability:
            unit.pending_on_hit.append({"type": "pierce", "pct": ability.get("pierce_pct", 0.5)})
        return True
    elif ab_type == "single_target_burst" and target:
        dmg = ability.get("damage", 0) * ap * bonus_mult
        dealt = _apply_damage(target, dmg, ability.get("damage_type", "magic"))
        events.append({"t": None, "action": "cast", "actor": unit.id, "target": target.id, "value": dealt, "ability": ability.get("name")})
        if target.hp <= 0 and unit.effects.get("on_kill"):
            _handle_on_kill(unit, unit.effects["on_kill"])
        return True
    elif ab_type == "beam" and target:
        dmg = ability.get("damage", 0) * ap * bonus_mult
        dealt = _apply_damage(target, dmg, ability.get("damage_type", "magic"))
        events.append({"t": None, "action": "cast", "actor": unit.id, "target": target.id, "value": dealt, "ability": ability.get("name")})
        if target.hp <= 0 and unit.effects.get("on_kill"):
            _handle_on_kill(unit, unit.effects["on_kill"])
        # splash to other nearest enemies up to max_targets-1
        max_targets = ability.get("max_targets", 1)
        if max_targets > 1:
            others = [e for e in enemy_board.iter_units() if e.id != target.id and e.hp > 0]
            for extra in others[: max_targets - 1]:
                extra_dealt = _apply_damage(extra, dmg, ability.get("damage_type", "magic"))
                events.append({"t": None, "action": "cast", "actor": unit.id, "target": extra.id, "value": extra_dealt, "ability": ability.get("name")})
        return True
    elif ab_type == "execute_dash" and target:
        dash_range = ability.get("dash_range", 1)
        if hex_distance(unit.q, unit.r, target.q, target.r) <= dash_range:
            dmg = ability.get("damage", 0) + ability.get("missing_hp_ratio", 0) * max(0, target.max_hp - target.hp)
            dealt = _apply_damage(target, dmg, ability.get("damage_type", "true"))
            events.append({"t": None, "action": "cast", "actor": unit.id, "target": target.id, "value": dealt, "ability": ability.get("name")})
            if target.hp <= 0 and unit.effects.get("on_kill"):
                _handle_on_kill(unit, unit.effects["on_kill"])
            return True
    elif ab_type == "shield_pulse":
        radius = ability.get("radius", 0)
        shield_base = ability.get("shield", {}).get("base", 0) * ap
        shield_ratio = ability.get("shield", {}).get("hp_ratio", 0)
        heal_power = 1 + unit.stats.get("heal_power", 0)
        targets: List[UnitInstance] = sorted(
            [u for u in ally_board.iter_units() if hex_distance(unit.q, unit.r, u.q, u.r) <= radius],
            key=lambda u: u.hp,
        )[: ability.get("targets", 1)]
        for ally in targets:
            shield_amount = (shield_base + shield_ratio * ally.max_hp) * heal_power
            ally.shield += shield_amount
            events.append({"t": None, "action": "shield", "actor": unit.id, "target": ally.id, "value": shield_amount})
        return True
    elif ab_type == "taunt_shield":
        radius = ability.get("radius", 0)
        shield_base = ability.get("shield", {}).get("base", 0) * ap
        shield_ratio = ability.get("shield", {}).get("hp_ratio", 0)
        shield_amount = shield_base + shield_ratio * unit.max_hp
        unit.shield += shield_amount
        _apply_taunt(unit, list(enemy_board.iter_units()), radius, ability.get("duration", 2.0))
        events.append({"t": None, "action": "shield", "actor": unit.id, "target": unit.id, "value": shield_amount})
        return True
    elif ab_type == "splash_attack" and target:
        dmg = unit.stats.get("attack_damage", 0) * ability.get("damage_pct", 1.0)
        radius = ability.get("splash_radius", 0)
        victims = [e for e in enemy_board.iter_units() if hex_distance(target.q, target.r, e.q, e.r) <= radius]
        for v in victims:
            dealt = _apply_damage(v, dmg, ability.get("damage_type", "physical"))
            events.append({"t": None, "action": "cast", "actor": unit.id, "target": v.id, "value": dealt, "ability": ability.get("name")})
            if v.hp <= 0 and unit.effects.get("on_kill"):
                _handle_on_kill(unit, unit.effects["on_kill"])
        return True
    elif ab_type == "slam_root":
        radius = ability.get("radius", 1)
        dmg = ability.get("damage", 0) * ap
        for enemy in enemy_board.iter_units():
            if hex_distance(unit.q, unit.r, enemy.q, enemy.r) <= radius:
                dealt = _apply_damage(enemy, dmg, ability.get("damage_type", "magic"))
                _apply_root(enemy, ability.get("root_duration", 1.5))
                events.append({"t": None, "action": "cast", "actor": unit.id, "target": enemy.id, "value": dealt, "ability": ability.get("name")})
                if enemy.hp <= 0 and unit.effects.get("on_kill"):
                    _handle_on_kill(unit, unit.effects["on_kill"])
        return True
    elif ab_type == "single_target_heal":
        allies = sorted(ally_board.iter_units(), key=lambda u: u.hp / max(1, u.max_hp))
        if allies:
            heal_target = allies[0]
            heal = ability.get("heal", 0) * (1 + unit.stats.get("heal_power", 0))
            heal_target.hp = min(heal_target.max_hp, heal_target.hp + heal)
            events.append({"t": None, "action": "heal", "actor": unit.id, "target": heal_target.id, "value": heal})
            return True
    return False


def _handle_on_cast(unit: UnitInstance, allies_board: HexBoard, enemies_board: HexBoard, events: List[TickEvent]) -> None:
    unit.cast_count += 1
    for eff in unit.effects.get("on_cast", []):
        if eff.get("type") == "shield_pct_max_hp":
            shield_amount = unit.max_hp * eff.get("value", 0)
            unit.shield += shield_amount
            if eff.get("attack_speed_pct"):
                unit.stats["attack_speed"] = unit.stats.get("attack_speed", 0) * (1 + eff.get("attack_speed_pct", 0))
            events.append({"t": None, "action": "shield", "actor": unit.id, "target": unit.id, "value": shield_amount})
        elif eff.get("type") == "team_as_pct":
            for ally in allies_board.iter_units():
                ally.stats["attack_speed"] = ally.stats.get("attack_speed", 0) * (1 + eff.get("value", 0))
        elif eff.get("type") == "team_heal":
            for ally in allies_board.iter_units():
                heal = ally.max_hp * eff.get("value", 0)
                ally.hp = min(ally.max_hp, ally.hp + heal)
        elif eff.get("type") == "every_third_cast_team_heal":
            if unit.cast_count % 3 == 0:
                for ally in allies_board.iter_units():
                    heal = ally.max_hp * (eff.get("value", 0) or 0.04)
                    ally.hp = min(ally.max_hp, ally.hp + heal)
        elif eff.get("type") == "every_nth_cast_extra_heal":
            n = eff.get("n", 3)
            if unit.cast_count % n == 0:
                targets = sorted(allies_board.iter_units(), key=lambda u: u.hp)[: eff.get("targets", 1)]
                for ally in targets:
                    heal = ally.max_hp * eff.get("value_pct", 0)
                    ally.hp = min(ally.max_hp, ally.hp + heal)
        elif eff.get("type") == "bonus_projectile":
            _bonus_projectile(unit, enemies_board, eff, events)


def simulate_battle(board_a: HexBoard, board_b: HexBoard, config: Dict[str, Any] | None = None) -> Dict[str, Any]:
    cfg = {
        "dt": 0.1,
        "time_cap": 40.0,
    }
    if config:
        cfg.update(config)

    a = board_a.clone()
    b = board_b.clone()
    apply_passive_effects(a)
    apply_passive_effects(b)
    _apply_combat_start_effects(a)
    _apply_combat_start_effects(b)

    ability_cache_a = _prepare_units(a)
    ability_cache_b = _prepare_units(b)

    power_cores: List[Dict[str, Any]] = []
    events: List[TickEvent] = []
    time_elapsed = 0.0

    def living(side_board: HexBoard) -> List[UnitInstance]:
        return [u for u in side_board.iter_units() if u.hp > 0]

    while time_elapsed < cfg["time_cap"] and living(a) and living(b):
        a_units = list(a.iter_units())
        b_units = list(b.iter_units())

        _tick_regen_and_periodic(a, cfg["dt"])
        _tick_regen_and_periodic(b, cfg["dt"])

        for unit in a_units + b_units:
            unit.attack_cooldown = max(0.0, unit.attack_cooldown - cfg["dt"])
            unit.ability_cooldown = max(0.0, unit.ability_cooldown - cfg["dt"])
            unit.taunt_timer = max(0.0, unit.taunt_timer - cfg["dt"])
            unit.untargetable_ranged_timer = max(0.0, unit.untargetable_ranged_timer - cfg["dt"])
            unit.root_timer = max(0.0, unit.root_timer - cfg["dt"])
            if unit.slow_timer > 0:
                unit.slow_timer = max(0.0, unit.slow_timer - cfg["dt"])
                if unit.slow_timer == 0:
                    unit.slow_pct = 0.0
            _handle_thresholds(unit, cfg["dt"])

        combined = [(u, a, b, ability_cache_a) for u in a_units] + [
            (u, b, a, ability_cache_b) for u in b_units
        ]

        for unit, allies_board, enemies_board, ability_cache in combined:
            if unit.hp <= 0:
                continue
            enemies = living(enemies_board)
            if not enemies:
                break
            tgt = _pick_target(unit, enemies, enemies_board)
            if tgt is None:
                continue
            dist = hex_distance(unit.q, unit.r, tgt.q, tgt.r)

            if unit.ability_cooldown <= 0:
                cast = _execute_ability(unit, tgt, enemies, allies_board, enemies_board, events, ability_cache)
                if cast:
                    _handle_on_cast(unit, allies_board, enemies_board, events)
                    bp = UNIT_BLUEPRINTS.get(unit.blueprint_id)
                    if bp:
                        ability_cd = ability_cache.get(unit.id, {}).get("cooldown", bp.ability.get("cooldown", 0))
                        unit.ability_cooldown = ability_cd / max(0.01, (1 - unit.stats.get("cooldown_reduction", 0)))

            if dist <= unit.stats.get("attack_range", 1):
                if unit.attack_cooldown <= 0:
                    for eff in unit.effects.get("on_attack_n", []):
                        if eff.get("type") == "first_attack_bonus" and not eff.get("used"):
                            min_dist = eff.get("min_distance", 0)
                            if dist > min_dist:
                                unit.stats["empowered_bonus_pct"] = eff.get("damage_pct", 0)
                            eff["used"] = True
                    damage, was_crit = _attack(unit, tgt, enemies_board, events)
                    unit.attack_count += 1
                    if unit.effects.get("on_hit"):
                        _handle_on_hit(unit, tgt, unit.effects["on_hit"], events)
                    if was_crit and unit.effects.get("on_crit"):
                        _handle_on_crit(unit, tgt, enemies_board, unit.effects["on_crit"], damage, events)
                    for eff in unit.effects.get("on_attack_n", []):
                        if eff.get("type") == "every_nth_attack":
                            n = eff.get("n", 3)
                            if n > 0 and unit.attack_count % n == 0:
                                bonus_eff = eff.get("effect", {})
                                if bonus_eff.get("type") == "bonus_projectile":
                                    bonus = unit.stats.get("attack_damage", 0) * bonus_eff.get("damage_pct", 0)
                                    _apply_damage(tgt, bonus, "physical")
                    atk_interval = 1.0 / max(0.01, unit.stats.get("attack_speed", 0.5))
                    unit.attack_cooldown = atk_interval
                    if tgt.hp <= 0 and unit.effects.get("on_kill"):
                        _handle_on_kill(unit, unit.effects["on_kill"])
            else:
                _step_move(unit, tgt, allies_board, cfg["dt"], power_cores, events)

        for board in (a, b):
            to_remove: List[Coord] = []
            for (q, r), unit in list(board._grid.items()):
                if unit.hp <= 0:
                    for eff in unit.effects.get("on_death", []):
                        if eff.get("type") == "power_core":
                            power_cores.append(
                                {
                                    "q": q,
                                    "r": r,
                                    "owner_id": unit.owner_id,
                                    "ally_as_pct": eff.get("ally_as_pct", 0.10),
                                    "ally_shield_pct": eff.get("ally_shield_pct", 0.08),
                                    "explosion_damage": eff.get("explosion_damage", 150),
                                }
                            )
                    to_remove.append((q, r))
            for q, r in to_remove:
                board.remove(q, r)

        time_elapsed += cfg["dt"]

    a_alive = living(a)
    b_alive = living(b)
    winner = None
    loser = None
    damage = 0
    if a_alive and not b_alive:
        winner, loser = "A", "B"
        damage = 3 + len(a_alive) + (_upgraded_bonus(a_alive))
    elif b_alive and not a_alive:
        winner, loser = "B", "A"
        damage = 3 + len(b_alive) + (_upgraded_bonus(b_alive))
    else:
        winner = "tie"
        loser = "tie"
        damage = 2

    return {
        "winner_id": winner,
        "loser_id": loser,
        "surviving_units": len(a_alive) if winner == "A" else len(b_alive),
        "damage_to_loser": damage,
        "log": events,
    }


def _upgraded_bonus(units: List[UnitInstance]) -> int:
    upgraded = sum(1 for u in units if u.star_level >= 2)
    return 1 if upgraded >= 2 else 0

