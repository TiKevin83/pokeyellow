# Yellow bugfix coverage audit

This audit covers the local sources with `BUGFIX=1`. The changes were rebased onto `upstream/master` at `30b5c7d3` and the regression suites rerun. The follow-up patches address the 22 open, 12 partial and three previously unverified TCRF headings. The table distinguishes code coverage from gameplay verification.

| Status | Bugs and Glitches | TCRF | Meaning |
| --- | ---: | ---: | --- |
| Patched | 0 | 37 | Changed in this follow-up. See the evidence and verification limits below. |
| Fixed | 3 | 14 | Covered by earlier changes, by inspection or test. |
| Base | 0 | 15 | Already addressed in Yellow or outside this version. |
| Total | 3 | 66 | Counts are source headings. |

The lists overlap on scripted battle transitions and Pikawalk. Some headings group several issues, while others describe consequences of the same bug. Source links use line numbers from the reviewed files. For build instructions and CWE conventions see [Bugfix hardening](bugfix-hardening.md).

## Bugs and Glitches

| Report | Status | Evidence |
| --- | --- | --- |
| [Options menu input](bugs_and_glitches.md#L23) | Fixed | [Menu entry](../engine/menus/options.asm) samples input and clears `hJoy5`. Injecting a held direction left zero at initialization. |
| [Scripted battle transition](bugs_and_glitches.md#L38) | Fixed | The [party scan](../engine/battle/battle_transitions.asm) falls back to the stronger-enemy transition when there is no conscious lead. Tests include empty, fainted and malformed parties. |
| [Pikachu follow buffer](bugs_and_glitches.md#L56) | Fixed | The original note still says TBD. [Writes](../engine/pikachu/pikachu_follow.asm) stop at 16 entries. [Shifts](../engine/pikachu/pikachu_follow.asm) and [reads](../engine/pikachu/pikachu_follow.asm) check indices. Tests include 600 attempted appends and every invalid index. |

## TCRF

### Overworld and Pikachu

| Report and source line | Status | Evidence and remaining behavior |
| --- | --- | --- |
| [1 · Vermilion Gym Trash Can bug](tcrf-bugs.md#L1) | Fixed | The [three-neighbor picker](../engine/events/hidden_events/vermilion_gym_trash2.asm) returns the chosen index in A. Tests cover all 256 inputs for each of eight rows, with counts 85, 85 and 86. |
| [6 · Battle Transition Bug](tcrf-bugs.md#L6) | Fixed | The party scan stops at the party count. See the scripted battle entry above. |
| [27 · Boulder Switch Bug](tcrf-bugs.md#L27) | Base | The report concerns early Japanese revisions. [Victory Road 2F](../scripts/VictoryRoad2F.asm) and [3F](../scripts/VictoryRoad3F.asm) exclude Pikachu from switch checks. |
| [33 · Design Flaw for Bulbasaur Gift Happiness](tcrf-bugs.md#L33) | Patched | [Melanie](../scripts/CeruleanMelaniesHouse.asm) requires a conscious starter in the party and happiness of at least 147. |
| [39 · Design Flaws For Multiple Walking Pikachu](tcrf-bugs.md#L39) | Patched | [Oak's Lab](../scripts/OaksLab.asm) records the starter's DVs in three bytes of save padding, including a presence flag. [Party checks](../engine/pikachu/pikachu_status.asm) use the first match by species, trainer name, ID and recorded DVs. Older saves without the record skip the DV comparison. Identical clones remain indistinguishable. |
| [51 · Design Flaw For Disappearing Sleeping Pikachu At Pewter Pokémon Center](tcrf-bugs.md#L51) | Patched | The [Pewter script](../scripts/PewterPokecenter.asm) clears stale follower and spawn flags if the sleeping starter disappears. Tested with an empty party. |
| [59 · Freezing Pikachu's Sprite Bug](tcrf-bugs.md#L59) | Patched | The [walking animation](../engine/pikachu/pikachu_follow.asm) advances even if an interrupted turn overshoots the frame timer. Tested the timer in isolation. The ledge sequence needs a visual check. |
| [65 · Happiness Oversight](tcrf-bugs.md#L65) | Patched | [Medicine and vitamins](../engine/items/item_effects.asm) award happiness only after successful use on the starter. The routine preserves the menu selection. |
| [68 · Initial Rival Battle Starter Pikachu Oversight](tcrf-bugs.md#L68) | Patched | [SendOutMon](../engine/battle/core.asm) uses the Poké Ball entrance in Oak's Lab. |
| [72 · Pikachu Link Battle Animation Oversight](tcrf-bugs.md#L72) | Patched | [Link battles](../engine/battle/core.asm) use the standard Poké Ball entrance on both sides. No new data is sent over the cable. |
| [76 · Pikachu Off-Screen Bug](tcrf-bugs.md#L76) | Fixed | The bounded follower queue prevents the reported off-screen overflow. See the buffer entry above. |
| [92 · Arbitrary Code Execution Potential](tcrf-bugs.md#L92) | Fixed | The same queue fix blocks the reported corruption path. [Text dispatch](../home/text.asm) and [map script dispatch](../home/overworld.asm) also restrict execution to ROM. This finding covers only the chain described here. |
| [109 · Pikachu Brightening Rock Tunnel Oversight](tcrf-bugs.md#L109) | Patched | The [Thunderbolt sequence](../engine/pikachu/pikachu_pic_animation.asm) keeps its timing and skips palette writes in darkness. Tested that the background palette register stays unchanged. |
| [112 · Pikachu Rock Tunnel Orange Box Oversight](tcrf-bugs.md#L112) | Patched | The [portrait loader](../engine/pikachu/pikachu_pic_animation.asm) preserves the dark map's palette. Color rendering still needs visual confirmation. |
| [116 · Pikachu Water Tile VRAM Corruption Bug](tcrf-bugs.md#L116) | Base | The local source credits the localization with the water tile correction. VRAM timing was not stress-tested. |
| [119 · Vaporeon Learnset Bug](tcrf-bugs.md#L119) | Patched | The [level-up learner](../engine/pokemon/evos_moves.asm) continues scanning after each same-level match. Vaporeon learned both Haze and Mist at level 42. |
| [124 · Safari Zone Glitch](tcrf-bugs.md#L124) | Fixed | The [gate](../scripts/SafariZoneGate.asm) derives its script from the saved Safari event and [clears both step bytes](../scripts/SafariZoneGate.asm). Tests cover the gate state. Secondary outcomes were not replayed individually. |
| [154 · Trainer-Fly glitch](tcrf-bugs.md#L154) | Fixed | [Map entry](../engine/overworld/clear_variables.asm) requests cancellation and [trainer handling](../home/trainers.asm) abandons stale encounters. This covers the documented interrupted encounter by inspection. Timing variants were not replayed. |
| [176 · Unwinnable Game](tcrf-bugs.md#L176) | Base | Yellow's [gate payment logic](../scripts/SafariZoneGate_2.asm) handles insufficient funds. |
| [186 · Man on the Roof Glitch](tcrf-bugs.md#L186) | Base | The local source records a Yellow fix for the roof placement. |
| [196 · Escape Rope bug](tcrf-bugs.md#L196) | Base | The local source records a Yellow fix for Escape Rope in the Fan Club. |
| [200 · Invisible PC bug](tcrf-bugs.md#L200) | Base | The local source records a Yellow fix for the invisible PC. |
| [206 · Vermilion Gym Trash Can bug](tcrf-bugs.md#L206) | Base | This entry describes the earlier Red/Blue can algorithm. Yellow's separate neighbor selection problem is the first row. |
| [228 · Cable Club Escape glitch](tcrf-bugs.md#L228) | Base | The [poison step routine](../engine/events/poison.asm) excludes the Cable Club. |
| [235 · Vending Machine bug](tcrf-bugs.md#L235) | Patched | The [machine](../engine/events/vending_machine.asm) checks the selected price before a sale. Tested each drink at its price and one yen below. |
| [239 · Statue bug](tcrf-bugs.md#L239) | Base | [Water checks](../engine/items/item_effects.asm) exclude the relevant Gym and Dojo tiles. |
| [243 · Game Corner bugs](tcrf-bugs.md#L243) | Patched | All 256 input bytes to the [picker](../scripts/GameCorner.asm) select one of 25 playable seats. The [second reel](../engine/slots/slot_machine.asm) checks for matching sevens or BARs during the bonus. |
| [248 · Cycling Road save bug](tcrf-bugs.md#L248) | Patched | [PrepareOakSpeech](../engine/movie/oak_speech/oak_speech.asm) keeps only the debug bit when starting a new game. |
| [251 · Lift Key bug](tcrf-bugs.md#L251) | Patched | Yellow already handles the Grunt's key. The [Silph Scope](../data/maps/objects/RocketHideoutB4F.asm) now drops on Giovanni's vacated tile. |
| [258 · Silph Co. 11F bug](tcrf-bugs.md#L258) | Base | The local source credits Yellow with the elevator exit fix. |
| [267 · Surf glitch](tcrf-bugs.md#L267) | Patched | [Surf](../engine/items/item_effects.asm) takes its first step using the same sprite facing as the water check. Tested all four directions with stale movement state. |
| [272 · Trapped glitches](tcrf-bugs.md#L272) | Patched | The [Mansion Burglar](../data/maps/objects/PokemonMansion3F.asm) stays clear of the narrow exit. The [Cerulean officer](../scripts/CeruleanCity.asm) moves even if TM28 cannot fit. The Rocket remains available to give the TM later. |
| [279 · Fainted party walk glitch](tcrf-bugs.md#L279) | Base | [Party checks](../engine/events/poison.asm) run on ordinary steps in Yellow. |

### Battle engine

| Report and source line | Status | Evidence and remaining behavior |
| --- | --- | --- |
| [287 · 1/256 Miss Bug](tcrf-bugs.md#L287) | Fixed | [Maximum accuracy](../engine/battle/core.asm) succeeds even on a roll of 255 on either side. [Critical thresholds](../engine/battle/core.asm) that reach 256 also succeed unconditionally. |
| [294 · Lorelei Softlock](tcrf-bugs.md#L294) | Base | Yellow has a [Dewgong exception](../engine/battle/core.asm) to break the AI loop. |
| [308 · Evolution Stone bug](tcrf-bugs.md#L308) | Base | [Evolution checks](../engine/pokemon/evos_moves.asm) skip stone evolution in battle. |
| [319 · Ghost type](tcrf-bugs.md#L319) | Patched | The [type chart](../data/types/type_matchups.asm) makes Ghost super effective against Psychic. This changes battle balance. |
| [324 · Ghost bugs](tcrf-bugs.md#L324) | Fixed | Unidentified ghosts [skip Pokédex registration](../engine/battle/core.asm) and [retain the disguise on redraw](../engine/battle/core.asm). [Poké Doll](../engine/items/item_effects.asm) returns a result that [Tower 6F](../scripts/PokemonTower6F.asm) treats as a non-victory. |
| [334 · Psywave bug](tcrf-bugs.md#L334) | Patched | Both [Psywave paths](../engine/battle/core.asm) reroll zero and handle level 1. With draws of 0 then 1, each side dealt 1 damage and consumed two draws. |
| [337 · Fly/Dig Invulnerability bug](tcrf-bugs.md#L337) | Patched | [Full paralysis](../engine/battle/core.asm) now clears the enemy's invulnerability as it does for the player. |
| [340 · Healing Moves bug](tcrf-bugs.md#L340) | Fixed | [Healing](../engine/battle/move_effects/heal.asm) compares full HP values. Tests include 255 and 511 missing HP for Recover, Rest and Softboiled. |
| [343 · Focus Energy bug](tcrf-bugs.md#L343) | Fixed | [Dire Hit](../engine/items/item_effects.asm) sets the same flag as Focus Energy. [Critical chance](../engine/battle/core.asm) increases with it. The [documented balance choice](bugfix-hardening.md) also changes the unboosted high-critical multiplier from 8× to 4×. |
| [350 · Hyper Beam bugs](tcrf-bugs.md#L350) | Patched | [Hyper Beam](../data/battle/always_happen_effects.asm) sets recharge before the knockout check. [Sleep, flinching and binding](../engine/battle/effects.asm) preserve recharge. Freezing releases forced moves. |
| [358 · Mirror Move bug](tcrf-bugs.md#L358) | Patched | After a trapped switch the [link turn handler](../engine/battle/core.asm) restarts Mirror Move from its original slot, as it does for Metronome. |
| [361 · Transform bugs](tcrf-bugs.md#L361) | Patched | [Transform](../engine/battle/move_effects/transform.asm) rejects an already transformed user or target. [Critical hits and PP refunds](../engine/battle/core.asm) use copied battle data. [Learning](../engine/pokemon/learn_move.asm) preserves copied moves. [Redraws](../engine/gfx/palettes.asm) use the current species. SGB colors need a visual check. |
| [373 · Substitute bugs](tcrf-bugs.md#L373) | Patched | [Self-damage](../engine/battle/core.asm) bypasses both substitutes. An intact substitute blocks sleep, direct paralysis and secondary confusion. Breaking it preserves recoil, self-KO, recharge, Pay Day, confusion and remaining hits. [Drains](../tests/substitute.py) still fail against a substitute by design. |
| [389 · Toxic bugs](tcrf-bugs.md#L389) | Patched | [Leech Seed](../engine/battle/core.asm) uses a base tick without advancing Toxic. [Rest](../engine/battle/move_effects/heal.asm) and [status cures](../engine/items/item_effects.asm) clear the flag and counter. |
| [394 · Blaine AI bug](tcrf-bugs.md#L394) | Base | Yellow's [Blaine AI](../engine/battle/trainer_ai.asm) checks HP before healing. |
| [399 · Cooltrainer AI bug](tcrf-bugs.md#L399) | Fixed | The [CooltrainerF handler](../engine/battle/trainer_ai.asm) returns when the condition fails. |
| [402 · Counter bugs](tcrf-bugs.md#L402) | Patched | [Counter](../engine/battle/core.asm) doubles recorded Normal or Fighting damage from this turn, including actual substitute HP lost. It ignores cursor changes, self-damage, Counter and typeless Struggle. It works via Metronome and cannot score a critical hit. |
| [410 · Dual-type effectiveness bug](tcrf-bugs.md#L410) | Fixed | The [message calculation](../engine/battle/core.asm) combines both types. Fire against Grass/Water produced neutral effectiveness and unchanged damage. |
| [413 · Bide bugs](tcrf-bugs.md#L413) | Patched | [Bide](../engine/battle/core.asm) clears both accumulated bytes on fainting and respects Fly and Dig on both sides. |
| [418 · Victory music bug](tcrf-bugs.md#L418) | Patched | The [wild victory theme](../engine/battle/core.asm) waits for the surviving-party check. |
| [421 · Jump Kick bug](tcrf-bugs.md#L421) | Patched | [Jump Kick](../engine/battle/core.asm) retains potential damage on a miss for the one-eighth crash penalty. |
| [424 · Reflect/Light Screen bug](tcrf-bugs.md#L424) | Patched | [Confusion damage](../engine/battle/core.asm) ignores opposing Reflect on both sides. The existing cap still applies to screen boosts. |
| [429 · Division by zero bug](tcrf-bugs.md#L429) | Fixed | The [damage routine](../engine/battle/core.asm) guards the scaled divisor against zero. Covered by regression tests. |
| [438 · Exp. All bug](tcrf-bugs.md#L438) | Patched | [Exp. All](../engine/battle/experience.asm) restores the original reward for the second distribution and excludes fainted members from the divisor. |
| [441 · Stat modification bugs](tcrf-bugs.md#L441) | Patched | [Stat changes](../engine/battle/effects.asm) and [cures](../engine/items/item_effects.asm) rebuild the affected side from unmodified stats, applying stages, status and badges once. Floor and cap checks precede stage changes, including two-stage moves. |
| [461 · Levelup learnset glitch](tcrf-bugs.md#L461) | Patched | [Experience gain](../engine/battle/experience.asm) checks each gained level in order. Tested level 7 to 9 with a level 8 move. |
| [464 · Mimic bugs](tcrf-bugs.md#L464) | Patched | [Mimic's PP display](../engine/battle/core.asm) uses the permanent slot outside Transform. [Learning](../engine/pokemon/learn_move.asm) updates only the learned slot in battle. |
| [469 · Binding move PP overflow bug](tcrf-bugs.md#L469) | Fixed | [PP decrement](../engine/battle/decrement_pp.asm) stops at zero. Regression tests cover the wraparound case. |
| [472 · Freeze desync bug](tcrf-bugs.md#L472) | Patched | The [turn handler](../engine/battle/core.asm) marks both frozen selections as unable to move. Thawing mid-turn cannot execute a stale selection. |
| [479 · Minimize/Substitute bug](tcrf-bugs.md#L479) | Base | The local source credits Yellow with fixing the stats-screen redraw. |
| [484 · Battle Transition bug](tcrf-bugs.md#L484) | Patched | The [dungeon check](../engine/battle/battle_transitions.asm) scans past unordered ranges. All 16 listed maps passed, including the eight previously missed. |
| [500 · Endless Battle Bugs](tcrf-bugs.md#L500) | Patched | [Transform](../engine/battle/move_effects/transform.asm) cannot repeatedly refill PP. [Struggle](../engine/battle/core.asm) ignores type matchups so it can hit Ghosts. |
| [505 · Multi-Turn Move Accuracy Bug](tcrf-bugs.md#L505) | Patched | [CalcHitChance](../engine/battle/core.asm) leaves both base accuracies intact. Three consecutive calls returned 168 on each side with base accuracy 255 and stages 7 and 8. |

## Verification

All 64 tests passed on each patched build (release, debug and Virtual Console). The [review](../tests/review.py), [integrity](../tests/integrity.py), [hardening](../tests/hardening.py), [Substitute](../tests/substitute.py) and [xorshift](../tests/xorshift.py) suites run assembled routines in PyBoy with controlled inputs. Some tests stub presentation, randomness or adjacent routines. These tests cover a subset of the gameplay paths in the table.

A separate intro replay reached the player's room on frame 3696 on each build. All 124 sampled screens per build matched the corresponding pre-review patched build. With `BUGFIX=0`, `make compare` verified the release and debug ROMs and the VC patch against their reference hashes.

Paired-console battles, full routes through the two progression traps, the interrupted ledge sequence and SGB/GBC palette rendering still need in-game checks. Use matching patched versions for link tests because the battle rules and random draws have changed.
