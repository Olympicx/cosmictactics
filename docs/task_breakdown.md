# Cosmic Hexad – Documentation → Build Task Breakdown

Use this as a checklist to finish documentation and translate it into runnable code. Each bullet notes where the detail should live (game_design / systems_design / tech_design) and what data files it drives.

## 1) Units & Stats (game_design → unit_data.py)
- Define base stats per blueprint (hp, attack_damage, attack_speed, range, move_speed, armor, magic_resist if used).
- Write explicit ability payloads: name, cooldown/trigger, damage/heal numbers, radius/targets, scaling with star level.
- Add star-level multipliers (HP ~1.8–1.9x, AD ~1.6–1.8x) and any ability scaling differences at 2-star.
- Note role tags (frontline/backline/melee/ranged) for positioning AI.

## 2) Synergies (game_design → synergy_data.py)
- Fill numeric values already listed for 2/3/4/6 breakpoints.
- Clarify effect types: stat_mod (AS%, AP%), on_hit (armor pen, shard projectiles), shield/heal values, durations, internal cooldowns (ICDs).
- Confirm stacking rules (multiplicative vs additive) and whether effects apply teamwide or to tagged units only.

## 3) Items (game_design → item_data.py)
- For each item, list:
  - Base stats (numeric values),
  - Class bonus (which classes, exact effect numbers, ICDs),
  - Origin bonus (which origins, exact effect numbers, ICDs),
  - Rarity/weight for item roll table, and max copies (if limited).
- Emblems: specify added tag behavior and whether tag counts for synergies immediately.

## 4) Economy & Shop (systems_design)
- Level progression per round and bench size.
- Shop odds per level for 1/2/3-cost units.
- Total unit pool counts per cost (for roll depletion later).
- Reroll cost (already 2) and whether interest exists (v1 = none).

## 5) Combat Specifics (tech_design / systems_design)
- Tick rate (dt) and time cap; tie handling (both take 2 damage?).
- Targeting priority rules (nearest; tie-breaker by HP? distance? reading order?).
- Attack resolution order inside a tick; projectile vs instant; crit formula.
- Movement speed units (hexes per second) and pathing constraints.
- On-hit / on-cast trigger order for items/synergies (shards, armor shred, shields).
- Damage types (physical/magic/true) and how armor/mr are applied.

## 6) Tournament Flow (systems_design)
- Pairing anti-repeat rule (avoid same opponent back-to-back?).
- Ghost board source (random alive opponent vs self-ghost) and its item handling.
- Damage cap per round (optional, e.g., max 12).
- Item round cadence (every 3 rounds already) and whether first item round timing is fixed (round 3).

## 7) Bots (systems_design / tech_design → bots.py)
- Template comps for each bot (e.g., Star+Marksman, Machine+Nature, Void+Assassin).
- Buying heuristics (cost ceiling, synergy preference weights).
- Placement heuristics (frontline spread, backline clump, assassin flanks).
- Item selection priorities per template.

## 8) Data Schemas (tech_design)
- JSON/YAML schema for units, items, synergies (field names, types, optional vs required).
- Validation rules and defaults (e.g., missing magic_resist defaults to armor value).
- Serialization format for BattleResult events (for replay in Ursina).

## 9) Ursina Prototype (tech_design / Ursina dirs)
- Mapping hex coords to world positions (hex_to_world usage) and tile visuals.
- Unit visuals: primitive per origin/class, color palette, HP bars.
- UI panels: shop (5 cards), items inventory, synergies display, gold/HP.
- Input affordances: drag/drop placement, right-click to sell, equip items.
- Event consumption: step-sync vs replay from combat log.

## 10) Testing Plan (tech_design)
- Unit tests for hex math, synergy activation, item application, combat edge cases.
- Simulation harness for matchup batches (win-rate sampling for balance).
- Smoke scripts in `console/` scenarios to verify end-to-end round flow.
