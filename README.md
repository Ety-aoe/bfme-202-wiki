# BFME 2 RotWK Wiki — Patch 2.02 v9.9.4

Interactive bilingual community wiki for **The Battle for Middle-earth II: The Rise of the Witch-king**, Patch **2.02 v9.9.4**.

The public site is designed to expose gameplay data reconstructed from the game's INI files: units, heroes, buildings, powers, summons, debuffs, damage types, armor profiles, technical weapons/scalars, unit comparison and damage calculation.

## Production site

GitHub Pages serves the repository root. The public build is the root `index.html`.

## Updating safely

1. Keep the current `main` branch as the public/stable version.
2. Prepare and test changes before replacing `index.html`.
3. Commit the tested build to `main` only when validated.
4. Git history provides an immediate rollback path if a release introduces a regression.

Gameplay target: **Patch 2.02 v9.9.4**.

## 3.19.4 · Multiple received effects

Profiles, comparison, damage calculation and combat simulation show active and overridden sources. DreadWrathModifier suppresses DEBUFF through AntiCategory. Ordinary DEBUFF entries use ReplaceInCategoryIfLongest. This snapshot assumes simultaneous application and compares configured durations, with stronger damage penalties breaking ties. It does not simulate refreshes or elapsed time. The latest conflicting weather wins. Shared modifiers count once, including FrozenLandSpeedModifier and UnbearableLightDarkness.

Checked against 9.9.4 attributemodifier.ini, the aura definitions and the patch tooltips. In neutralunits.ini, Crebain's AntiCategory line is commented out and WildCaveBats inherits Crebain. Both preserve Leadership despite older patch notes.

## 3.19.3 · Received effects and scouting

Profiles and combat tools share the same calculation. Enemy Darkness reduces ShroudClearingRange by 50%. Allied Darkness grants its troop bonuses. Farsight and its Elrond version share FarSeeing (+15% vision, +100% shroud clearing and +15% ranged reach). Percentages for the same scouting stat are additive. Vision uses the member value, while shroud clearing uses the group value when defined and otherwise the member value. The display models active effects without timers, positional checks or exact fog geometry. The attack period estimate divides by the rate multiplier. XP gain reflects the selected external modifiers, independently of XP awarded on death.

## 3.19.2 · Unit statistics and Ring Hero icons

All 120 profiles show cost, active armor, out-of-combat healing, vision, bounty and command points. Group bounties assume a full group of identical members. Healing covers baseline AutoHealBehavior entries and level unlocks, excluding external auras and optional upgrades. The nine supplied icons are embedded. Nature’s Wrath uses the existing whirlwind artwork and automatic weather uses spellbook icons.

## 3.19.1 · Ring Hero unit profiles

The two supplied portraits now appear in the unit cards, profiles and armor index. Ring Heroes use the unit level, stance, comparison and damage controls. The original hero links redirect to the corresponding unit profiles. The reset button now clears the same state that the controls use.

## 3.19.0 · Ring Heroes

Open `#ring-heroes` to compare health, armor, effective health and incoming hits. Direct links `#ring-heroes/sauron` and `#ring-heroes/galadriel` cover multiplayer attacks and abilities. The armor index now links both heroes to `SauronArmor`. Violent Tempest lists both tooltip and weapon data pending in-game verification.

## 3.18.1 · Patch of 7 December 2026

Recruitment time appears in the stat grid and the detailed section. The stacking guide starts collapsed at every screen size.

Open `index.html#patch-994` for the searchable bilingual gameplay digest from 9.8.5 through 9.9.4. The 9.8.0 archive remains at `#patch-980`. French additions use the existing wiki terminology and are editorial translations. No game archive is required at runtime.

The data update runs after the 3.17 additions. Its paths refer to that exact database order. When rebasing onto a different database, check the entity and power IDs before reusing array indices. The DOM database is refreshed after the update. The original source JSON is the historical starting point.

### Evidence and limits

- Supplied sources include the 7 December notes, English lotr.str and extracted data/ini. The update covers gameplay changes represented in the wiki. The digest omits many unrelated map and engine fixes.
- The stacking example uses SpellBookRallyingCallModifier, SpellBookWarChant, GenericHeroLeadership and DainMightyRageBuff in attributemodifier.ini. The raw ARMOR terms are 25, 20 and 20 for Rallying Call, leadership and Mighty Rage. The configurator combines eligible effects and deduplicates spell IDs. It does not simulate aura refresh timing or every targeting condition.
- TheodenGloriousCharge uses WEAPON even though the tooltip calls it a spell. It remains selectable in the existing spell controls with its engine category identified.
- In weapon.ini, HillTrollHammerSummoned has a structure-only radius of 60. The 9.9.0 notes specify 10. The INI is retained with a warning pending an in-game check.
- Sorcerer staff and spell values are listed separately. The horde member calculator still models an acolyte. Banner carrier records retain the original August baseline. Angmar’s Lumber Mill uses faction artwork.
- Browser checks cover rendering and selected mechanics. They do not establish parity with the game engine.

### Browser regression checks

With Python and Playwright installed, run the following from the repository root. Set CHROMIUM to a custom executable if needed.

```sh
python -m playwright install chromium
python tests/check_994.py
```
