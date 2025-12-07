# Cosmic Hexad – Game Design Doc (v1)

## 1. Vision
- 8-player hex-grid auto-battler on an 8x8 odd-r board.
- Four origins (Star / Void / Machine / Nature) and five classes (Vanguard / Marksman / Assassin / Caster / Support).
- Goal: build synergies, draft items, and position units to outlast seven opponents.

## 2. Core Loop
1) **Shop / Prep**: gain income, roll a 5-unit shop, buy/sell (full refund in v1), place units on your half, move items, reroll for 2 gold.
2) **Battle**: paired boards auto-fight; combat ends when one side is empty or time cap hits.
3) **Results**: apply HP loss to loser (base 3 + 1 per surviving enemy +1 if enemy has 2+ two-star units), award gold (+5 base, +1 win).
4) **Item Round**: every 3rd round (3,6,9,12,...) offer 3 items, pick 1 to inventory, equip during that phase.
5) Repeat until one player remains (start: 50 HP, 5 gold).

## 3. Board & Positioning
- **Grid**: 8 columns (q=0-7), 8 rows (r=0-7), odd-r offset.
- **Deployment**: player rows r=4-7; opponent rows r=0-3 when rendered for a battle. Per-pair arenas are mirrored when simulating.
- **Adjacency & distance**: 6 neighbors per hex; distance uses cube-coord metric. Melee range = 1; ranged = 2-5 depending on blueprint.

## 4. Economy (v1 rules)
- Start: 50 HP, 5 gold.
- Income: +5 per round; +1 win bonus.
- Reroll: 2 gold.
- Sell: full refund of cost (simplified v1).
- 3 copies = auto-upgrade to 2-star (no 3-star in v1).

## 5. Synergies
### 5.1 Origins
**Star** (attack speed / range tempo)  
- 2: Ranged allies +10% attack speed.  
- 3: Star units +10% ability power.  
- 4: All allies +20% attack speed; Star units +1 attack range.  
- 6: When a Star unit crits or casts, fire a bonus shard at a nearby enemy for 30% of that damage.

**Void** (burst / armor shred)  
- 2: Void units +20% armor penetration.  
- 3: Void attacks deal 3% of target missing HP as bonus damage.  
- 4: Void units +40% armor pen; all attacks vs shields deal +10% damage.  
- 6: First 3s: Void units ignore 75% armor and gain +25% move speed.

**Machine** (HP / regen / shields)  
- 2: Machine units +10% max HP.  
- 3: Machine units +18% max HP and regen 1% max HP/sec.  
- 4: Machine units +25% HP, regen 2%/sec, start-of-combat shield = 15% max HP.  
- 6: On Machine death, leave a power core: allies stepping on it gain a small shield and +10% attack speed; enemies take a small explosion.

**Nature** (sustain / anti-burst)  
- 2: All allies +15% healing received.  
- 3: When an ally drops below 30% HP, heal 8% max HP (per-ally ICD ~8s).  
- 4: Every 5s, all allies heal 5% max HP.  
- 6: Verdant Ward: first drop below 20% HP → 2s 50% damage reduction, then heal 10% max HP.

### 5.2 Classes
**Vanguard** (frontline tanks)  
- 2: Vanguards +15 armor.  
- 3: Vanguards +25 armor; allies in front 2 rows +10 armor.  
- 4: Vanguards take 10% less damage from all sources.

**Marksman** (sustained ranged DPS)  
- 2: Marksmen +1 range, +10% attack speed.  
- 3: Marksmen +20% crit chance.  
- 4: Marksman crits apply a 3s bleed dealing 15% of the crit damage over time.

**Assassin** (burst / flanks)  
- 2: Start-of-fight: +30% move speed for 4s.  
- 3: First attack deals +100% damage if start hex distance >2 from target.  
- 4: On kill: +20% attack speed for 4s and untargetable by non-adjacent enemies for 1s.

**Caster** (spell damage)  
- 2: Casters +20% spell power.  
- 3: Casters +40% spell power; -15% ability cooldown.  
- 4: On cast: gain shield = 8% max HP and +10% attack speed for 3s.

**Support** (heals / buffs)  
- 2: Support heals/shields +25% value.  
- 3: Each Support cast gives team +4% attack speed (stacks to 12%).  
- 4: Every third Support cast triggers a teamwide 4% max HP heal.

## 6. Items (base + class + origin bonuses)
- Equip limit: 3 per unit; items movable only during prep.
- Acquisition: every 3 rounds choose 1 of 3 offers.

### Item List (v1 brainstorm)
1) **Radiant Prism** (Star/Marksman/Caster DPS)  
   - Base: +15% attack speed; +10% ability power.  
   - Class: Marksman → every 3rd attack fires a bonus projectile for 40% dmg; Caster → first spell +20% damage.  
   - Origin: Star → +1 attack range.

2) **Abyssal Edge** (Void/Assassin burst)  
   - Base: +20 attack damage; +10% crit.  
   - Class: Assassin → first crit on a target +25% damage and 2s 20% armor shred.  
   - Origin: Void → attacks deal +3% current HP as bonus magic damage.

3) **Hexstep Boots** (mobility / kiting)  
   - Base: +20% move speed.  
   - Class: Marksman → 20% evasion vs melee when enemies adjacent; Assassin → after a kill, +30% move speed for 3s.  
   - Origin: Void → first 1s untargetable by ranged attacks.

4) **Aegis Core** (tank plate)  
   - Base: +20 armor; +200 HP.  
   - Class: Vanguard → -8% incoming damage.  
   - Origin: Machine → at 30% HP gain a shield = 15% max HP (once).

5) **Verdant Seed** (healing / regen)  
   - Base: +10% healing received; +2% max HP regen per 5s.  
   - Class: Support → heals/shields grant targets +5% attack speed for 3s.  
   - Origin: Nature → combat start AoE heal 3% max HP within radius 2.

6) **Chrono Band** (cooldown / tempo)  
   - Base: -10% ability cooldown.  
   - Class: Caster → on cast, +10% attack speed for 4s (stacks 2x); Support → heals/shields last 10% longer or over-heal into a small shield.  
   - Origin: Star → once per combat cheat death at 1 HP and become invulnerable for 1s.

7) **Spirit Bloom** (spread sustain)  
   - Base: +5% spell power; +5% healing given.  
   - Class: Support → every 3rd spell heals an extra nearby ally for 50% value.  
   - Origin: Nature → when an ally dies, instantly heal lowest-HP ally for 8% max HP (6s ICD).

8) **Star Emblem** (flex tag)  
   - Base: +10% attack speed, +10% ability power.  
   - Special: Grants Star origin tag.

9) **Void Emblem** (flex tag)  
   - Base: +10% armor penetration.  
   - Special: Grants Void origin tag.

## 7. Unit Roster (12 units, 1-3 cost)
- **Star Scout** – Star / Marksman – 1 cost – mobile ranged opener.  
- **Star Oracle** – Star / Caster – 2 cost – long-range beam caster.  
- **Star Knight** – Star / Vanguard – 3 cost – frontline bruiser with shield.  
- **Void Spawn** – Void / Assassin – 1 cost – fast dive skirmisher.  
- **Void Warden** – Void / Caster – 2 cost – single-target burst and shred.  
- **Void Reaper** – Void / Assassin – 3 cost – executes low-HP targets.  
- **Machine Golem** – Machine / Vanguard – 1 cost – HP stacker, taunt.  
- **Machine Artillerist** – Machine / Marksman – 2 cost – slow, high-damage volleys.  
- **Machine Overmind** – Machine / Support – 3 cost – shields/regen pulses.  
- **Nature Sprout** – Nature / Support – 1 cost – small heals.  
- **Nature Ranger** – Nature / Marksman – 2 cost – sustain-oriented DPS.  
- **Nature Treant** – Nature / Vanguard – 3 cost – root/knockup frontline.

## 8. Unit Stats & Abilities (v1 numbers)
Base stats are for 1-star; 2-star uses multipliers below. Move speed is hexes/sec.
- **Star Scout** (Star/Marksman, 1c): HP 600, AD 45, AS 0.95, Range 4, Move 4.5, Armor 20, MR 20. Ability “Piercing Shot” (cd 6s): next attack deals +50% damage and pierces, hitting a second target behind for 50% of that damage.  
- **Star Oracle** (Star/Caster, 2c): HP 700, AD 35, AS 0.80, Range 5, Move 4.0, Armor 20, MR 25. Ability “Starlance” (cd 7s): 1s channel beam through up to 3 hexes, dealing 180 magic damage to all hit.  
- **Star Knight** (Star/Vanguard, 3c): HP 1100, AD 70, AS 0.85, Range 1, Move 4.2, Armor 40, MR 30. Ability “Aegis Dash” (cd 8s): dash to nearest enemy within 3 hex, deal 120 magic and gain shield = 250 + 8% max HP for 4s.  
- **Void Spawn** (Void/Assassin, 1c): HP 550, AD 50, AS 1.00, Range 1, Move 5.5, Armor 20, MR 20. Ability “Ambush” (cd 8s): next attack after leap deals +120% damage and applies 25% armor shred for 3s.  
- **Void Warden** (Void/Caster, 2c): HP 750, AD 40, AS 0.85, Range 4, Move 4.0, Armor 25, MR 25. Ability “Null Bolt” (cd 7s): fire at lowest-armor enemy for 220 magic and shred 30% armor for 4s.  
- **Void Reaper** (Void/Assassin, 3c): HP 900, AD 80, AS 1.05, Range 1, Move 5.8, Armor 30, MR 25. Ability “Execute” (cd 9s): dash to lowest HP enemy within 4 hex, deal 250 + 20% missing HP as true damage; on kill, refund 50% cooldown.  
- **Machine Golem** (Machine/Vanguard, 1c): HP 700, AD 45, AS 0.80, Range 1, Move 4.0, Armor 35, MR 25. Ability “Taunt Field” (cd 9s): taunt enemies in 2-hex radius for 2s and gain shield = 200 + 6% max HP.  
- **Machine Artillerist** (Machine/Marksman, 2c): HP 750, AD 70, AS 0.75, Range 5, Move 3.8, Armor 25, MR 20. Ability “Siege Volley” (cd 6s): next attack deals 150% AD in a 2-hex splash around target.  
- **Machine Overmind** (Machine/Support, 3c): HP 950, AD 45, AS 0.80, Range 4, Move 4.0, Armor 30, MR 30. Ability “Barrier Pulse” (cd 8s): shield 3 lowest-HP allies within 3 hex for 160 + 6% max HP and grant +15% move speed for 3s.  
- **Nature Sprout** (Nature/Support, 1c): HP 550, AD 35, AS 0.90, Range 4, Move 4.2, Armor 20, MR 25. Ability “Renewal” (cd 6s): heal lowest-HP ally for 160 and grant +10% attack speed for 3s.  
- **Nature Ranger** (Nature/Marksman, 2c): HP 700, AD 60, AS 0.95, Range 4, Move 4.6, Armor 25, MR 20. Ability “Piercing Thorn” (cd 6s): shot deals 120% AD and applies 20% slow for 3s.  
- **Nature Treant** (Nature/Vanguard, 3c): HP 1200, AD 65, AS 0.80, Range 1, Move 3.8, Armor 45, MR 35. Ability “Root Surge” (cd 8s): slam 1-hex radius, rooting for 1.5s and dealing 180 magic; gains 150 shield for 3s.

### Star-Level Scaling
- 2-star: HP x1.85, AD x1.7, ability numbers +30%. Items and synergies remain unchanged by star level.

## 8. Combat Heuristics (AI)
- Targeting: prefer nearest enemy; marksmen prefer nearest within range; casters may target clusters for AoE.
- Movement: path toward target until in attack range; assassins get opening speed to reach backline.
- Ability timing: cast when off cooldown and conditions met (mana or time-based).
- End conditions: win when opponent has zero living units or time cap reached (tie = both take small damage).

## 9. UX Notes (v1)
- Synergy panel: show current counts and next breakpoint numbers.
- Item tooltips: list Base / Class bonus / Origin bonus separately for clarity.
- Prep affordances: drag to move units/items; right-click to sell; clear cost and gold display.
