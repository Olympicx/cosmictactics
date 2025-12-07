# Cosmic Hexad – Systems Design (v1)

## 1. Player State
- `hp`: starts 50; eliminated at <= 0.
- `gold`: starts 5; income +5/round, +1 win.
- `level`: caps board size; increases by round milestones (tune later).
- `board`: placed units on 8x8 grid, own half rows r=4-7.
- `bench`: unplaced units (capacity tune later).
- `inventory`: unequipped items (from item rounds).
- `shop`: 5 units rolled each prep phase; reroll cost 2.

## 2. Round Flow (8 Players)
1) **Upkeep**: adjust level if scaling by round; add income (+5/+1 win).  
2) **Shop Phase**: roll shop; player/bots act (buy, sell, place, move items, reroll).  
3) **Item Round** (if round %3==0): offer 3 items, pick 1 to inventory.  
4) **Pairing**: shuffle alive players, pair sequentially. Odd player fights a ghost board (snapshot of random opponent or own last board).  
5) **Combat**: clone paired boards, apply start-of-fight effects (synergies, items), run simulation to resolution/time cap.  
6) **Resolution**: mark winner/loser; apply HP loss to loser (base 3 +1 per surviving enemy +1 if enemy has 2+ two-stars).  
7) **Elimination**: players with hp <=0 are out. Repeat next round until 1 remains.

## 3. Item Distribution
- Every 3rd round: 3 random items from global pool (rarity weights optional later).
- Player picks 1; goes to inventory; can equip during current prep.
- Emblems are rare; consider weight = 0.5x of normal items.
- No item drops during combat in v1 (add later if needed).

## 4. Shop Odds (placeholder v1)
- Level-based odds: level 3 → 70%/25%/5% (1/2/3-cost), level 4 → 55/35/10, level 5 → 40/40/20, level 6 → 30/45/25, level 7 → 25/45/30. (Cap at level 7 in v1.)
- Reroll always 2 gold; buyback always full refund (v1).
- 3 copies auto-upgrade to 2-star; upgraded unit inherits items; extra copies after 2-star refund full cost.
- Unit pool counts (for depletion later): 1-cost units 35 copies each; 2-cost units 25 each; 3-cost units 20 each.
- Bench size: 9 slots. Board cap = player level (starts at 3 units).

## 5. Bot Behavior (v1)
- **Comp templates**: assign each bot a target pair (e.g., Star+Marksman, Machine+Nature, Void+Assassin).  
- **Buying**: prefers template origins/classes; buys cheap frontlines if none available.  
- **Economy**: spends to ~5-10 gold; limited rerolls when shop is off-plan.  
- **Positioning**: Vanguards/Machines front rows; Marksmen/Casters/Supports back rows; Assassins side/back for flanks.  
- **Items**: prioritize items that fit template bonuses (e.g., Radiant Prism for Star/Marksman).

## 6. Pairing & Ghost Logic
- Pairing: shuffle alive players each round to avoid repeats; optional rule to avoid same pair twice in a row.
- Ghost: if odd alive, create a ghost board:
  - Option A: copy a random living player’s last placed board and items.
  - Option B: copy the current player’s own last board (so they “self-ghost”).
- Ghost damage: if player loses to ghost, still takes damage. If they win, treat as normal win.
- Anti-repeat: try not to pair the same opponents in consecutive rounds; reroll pairing once if collision.

## 7. Damage Formula
- Baseline: 3 damage for losing.
- +1 per surviving enemy unit.
- +1 if enemy field contains 2 or more two-star units (capstone for upgraded boards).
- Optional cap: max 12 damage per round (tune after simulation).

## 8. Combat Timing
- Simulation tick: 0.1s step.
- Attack cadence via attack_speed; movement via move_speed per tick toward target.
- Ability cooldowns measured in seconds; apply reductions from synergies/items.
- Time cap: 40s. If exceeded, compare remaining units; winner = more units; tie → both take 2 damage.

## 9. Level Progression (by round)
- Round 1-2: Level 3 (3 board slots)
- Round 3-4: Level 4
- Round 5-6: Level 5
- Round 7-8: Level 6
- Round 9+: Level 7 (cap)

## 10. Item Rounds
- Occur on rounds 3, 6, 9, 12...
- Offer 3 items; player picks 1; item goes to inventory immediately for that prep.

## 9. Data Structures (systems layer)
- **UnitBlueprint**: id, name, cost, origin, class, base stats, ability payload.  
- **UnitInstance**: blueprint_id, owner_id, star_level, current stats (hp, etc.), items.  
- **SynergyDefinition**: {tag, type: origin/class, thresholds: [{count, effects[]}]}  
- **ItemDefinition**: {id, base_effects, class_bonus, origin_bonus, rarity}.  
- **PlayerState**: {hp, gold, level, board, bench, inventory, shop}.  
- **BattleResult**: {winner_id, loser_id, surviving_units, damage_dealt, log}.

## 10. UX/Feedback Targets
- Clear prep indicators: gold, shop odds, active synergies with next breakpoint callouts.
- Item tooltips split into Base / Class Bonus / Origin Bonus.
- Post-round summary: who fought whom, damage taken, item gained (if item round), HP remaining.
