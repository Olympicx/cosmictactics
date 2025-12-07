# Cosmic Hexad – Technical Design (v1)

## 1. Architecture
- **Core (pure Python)**: all game logic, data, simulation, AI, tournament flow. No graphics dependencies.
- **Presentation (Ursina/Panda3D)**: 3D hex board, UI (shop, items, placement), optional replay. Calls into core functions; never contains core rules.
- Separation allows: unit testing, headless simulations, future front-end swap (e.g., web).

## 2. Package Layout (proposed)
```
cosmic_hexad/
  core/
    __init__.py
    hexmath.py
    unit_data.py
    synergy_data.py
    item_data.py
    units.py
    board.py
    combat.py
    player.py
    tournament.py
    bots.py
    utils/ (optional helpers)
  console/
    main_console.py      # quick harness: run battles/tournaments, print logs
  ursina_app/
    main.py              # visual prototype; imports core
data/
  units.json (optional external data)
  synergies.json
  items.json
docs/
  game_design.md
  systems_design.md
  tech_design.md
```

## 3. Core Modules
- **hexmath.py**: odd-r neighbors, cube conversion, hex_distance, hex_to_world(q,r) for rendering.
- **unit_data.py**: blueprint registry for 12 units; loader from JSON if present.
- **synergy_data.py**: origin/class definitions and thresholds; query helpers (e.g., active_effects(counts)).
- **item_data.py**: item definitions (base/class/origin bonuses, rarity).
- **units.py**: `UnitInstance` dataclass, spawn_from_blueprint, apply_star_level scaling, damage helpers, status flags (idle/moving/casting).
- **board.py**: `HexBoard` with width=8, height=8; map (q,r)->UnitInstance; place/move/remove/clone; validation of legal tiles.
- **combat.py**: `simulate_battle(board_a, board_b, config)`; step loop applying targeting, movement, attacks, casts, synergies, and item hooks; returns `BattleResult`.
- **player.py**: `PlayerState` model: hp, gold, level, board, bench, inventory, shop; methods buy/sell/reroll/place/remove/equip.
- **tournament.py**: `Tournament` managing 8 players, round flow, pairings, ghost logic, item rounds, HP application.
- **bots.py**: simple AI policies for shop/placement and item selection.

## 4. Data Models (Python-first, JSON-friendly)
- **UnitBlueprint**  
  `id: str, name: str, cost: int, origin: str, class_: str, stats: {hp, ad, as, range, move_speed, armor, magic_resist}, ability: {name, cooldown, effect: dict}}`
- **UnitInstance**  
  `id: uuid, owner_id: int, blueprint_id: str, star_level: int, hp: float, stats: dict, state: str, q: int, r: int, items: list[str]]`
- **SynergyDefinition**  
  `{tag: str, kind: "origin"|"class", thresholds: [{count: int, effects: list[Effect]}]}`
- **ItemDefinition**  
  `{id, name, base_effects: list[Effect], class_bonus: {class: list[Effect]}, origin_bonus: {origin: list[Effect]}, rarity: str}`
- **Effect** (suggested generic shape)  
  `{type: "stat_mod"|"shield"|"heal"|"on_hit"|"on_cast"|"special", value: number|dict, duration?: number, conditions?: dict}`
- **BattleResult**  
  `{winner_id, loser_id, surviving_units: int, damage_to_loser: int, log: list[Event]}`
- **Event** (for replay/visualization)  
  `{t: float, actor_id: str, action: "move"|"attack"|"cast"|"kill"|"status", payload: dict}`

## 5. Combat Loop (headless)
1) Pre-battle: deep-clone boards; apply star-level scaling; compute active synergies; apply item passive mods.  
2) Initialize tick = 0; while tick < max_time:  
   - For each living unit (ordered by initiative or simple list):  
     - Select target (nearest, threat rules).  
     - Move toward target if out of range.  
     - Attack if in range and cooldown ready; apply on-hit effects.  
     - Cast if cooldown ready and conditions met; apply ability + item/synergy hooks.  
   - Resolve deaths, power cores (Machine 6), shard procs (Star 6), etc.  
   - tick += dt (e.g., 0.1s).  
3) Termination: if one side empty → winner; if time cap → compare remaining units (or treat tie).  
4) Compute damage: base 3 + survivors + upgraded bonus; return BattleResult with log for replay.

### Combat specifics (v1 defaults)
- Tick `dt`: 0.1s; time cap: 40s; tie at cap → both take 2 damage.
- Targeting: nearest by hex distance; tie-breaker lowest current HP, then lowest r, then lowest q.
- Damage types: physical (scaled by armor: dmg * 100/(100+armor)), magic (scaled by MR with same curve), true (no reduction).
- Crit: base 0% unless granted; crit multiplier 175%; armor penetration applies before reduction.
- Movement: move_speed in hexes/sec; per tick movement = move_speed * dt toward path to target (shortest path on hex grid).
- Attack resolution order: apply attack windup (implicit), roll crit, apply armor pen, apply on-hit effects (items/synergies), then damage reduction/mitigation (Vanguard 4, etc.).
- On-cast order: pay cooldown, apply ability payload, then on-cast bonuses (e.g., Caster 4 shield) and item hooks (Chrono Band).
- Projectile vs instant: marksmen/casters can be instant for v1; later add travel time. Siege Volley and Piercing Shot treat as instant splash.

## 6. Ursina Integration (prototype)
- Use `hexmath.hex_to_world(q,r)` to place hex tiles (flat cylinders). Color tiles by territory.
- Spawn simple models per UnitInstance; tint by origin/class; attach billboard HP bars.
- Drive a render loop that consumes combat events (or step simulation in lockstep).
- UI panels: shop (5 cards), gold, synergies, item inventory; placement via mouse on player half.

## 7. Testing & Tooling
- **Unit tests**: hex math, synergy activation, item application, combat edge cases (no target, tie, kill ordering).
- **Simulation scripts**: run batches of matchups (e.g., Star/Marksman vs Machine/Nature) to gather win rates for balance.
- **Lint/format**: black/ruff or similar; keep core pure-Python with no graphics imports.
- **Data validation**: schema checks for units/items/synergies when loading JSON.

## 8. Performance Considerations (v1)
- Board size and roster are small; naive O(n^2) targeting is fine.
- Use deep copies for battle instances to keep meta state clean.
- Event log should be bounded (compact structs) to replay in Ursina without bloating memory.

## 9. Future Hooks
- Network layer: authoritative server could run core; clients render via Ursina or web.
- Items and synergies as external JSON/YAML for designer-driven tuning.
- Replay export: serialize BattleResult events for later viewing.
