# Crystal glitches in Pokémon Yellow

The [pokecrystal guide at `cd787f94`](https://github.com/pret/pokecrystal/blob/cd787f948bdf0d9b3ecf63912e98511fe5c96d66/docs/bugs_and_glitches.md) has 95 reports. C01–C95 in the [report index](#report-index) follow its headings in order and link to the original descriptions and diffs. The baseline is [international Yellow and Fort Knox at `eceffe9c`](https://github.com/TiKevin83/pokeyellow/tree/eceffe9c2e27a2710a7bbfb0d7150ed15bcabc78). Three-digit numbers refer to the [Yellow audit](bugfix-compilation.md).

**This review led to ten changes.** Seven fix runtime issues, one catches oversized maps at assembly time and two [adapt Crystal battle rules](#battle-rule-changes) for Fort Knox. Together with the nine earlier matches, 16 Crystal reports correspond to 17 Yellow entries. The patch covers 16 of these entries and original Yellow handles the PP check. The interrupted-save report covers two entries.

## Additional findings

The [PyBoy routine harness](../tests/substitute.py#L25) gave the same results on the release, debug and Virtual Console builds with `BUGFIX=1`. The checks called assembled routines with controlled memory, skipping selected display calls and waits. Full gameplay sequences and the origin of malformed data remain unverified. The [new tests](../tests/review.py#L1616) cover all nine runtime changes. Separate assembly checks covered map capacity.

### C32 Trainer switches

[SwitchEnemyMon](../engine/battle/trainer_ai.asm#L611) saves HP and status. When that Pokémon returns, [LoadEnemyMonData](../engine/battle/core.asm#L6811) calculates fresh stats, [copies status](../engine/battle/core.asm#L6864) and [resets stages](../engine/battle/core.asm#L6971). Previously only the [link loader](../engine/battle/core.asm#L1874) applied the penalties on enemy entry. The ordinary trainer loader now uses [the same rebuild as stat changes](../engine/battle/core.asm#L6982).

To reproduce, load [Juggler 1](../data/trainers/parties.asm#L423) with `ReadTrainer` and send out the level-29 Kadabra. Set burn or paralysis and call `RebuildEnemyBattleStats`. Call [JugglerAI](../engine/battle/trainer_ai.asm#L337) twice with A set to zero to force a switch to Mr. Mime and back. Before the fix Kadabra returned with its status intact and both stats at their unmodified values. Loading the same roster slot through the link path gave the expected reductions.

| Roster status | Previous trainer load | Link load | Patched trainer load |
| --- | ---: | ---: | ---: |
| Burn | 30 Attack | 15 Attack | 15 Attack |
| Paralysis | 70 Speed | 17 Speed | 17 Speed |

The loader saves unmodified stats and initializes neutral stages before [reapplying the penalty](../engine/battle/effects.asm#L628). A subsequent call to `AICureStatus` restores the original stat. Link and wild loading retain their own paths.

### C82 Starter ownership

[The party and box check](../engine/pikachu/pikachu_status.asm#L149) previously loaded `NAME_LENGTH_JP` and decremented before comparing. That checked five bytes of a [seven-character player name](../constants/text_constants.asm#L1). With matching trainer IDs and DVs, changing character five rejected a party Pikachu. Changing character six or seven still accepted it, both with and without a recorded starter. [039](bugfix-compilation.md#039--several-pikachu-qualify-as-the-starter) narrowed the candidates but retained this comparison.

The [revised check](../engine/pikachu/pikachu_status.asm#L189) requires a matching terminator within `PLAYER_NAME_LENGTH` and ignores padding after it. Party and box tests cover mismatches at characters six and seven, short prefixes, missing terminators and unequal padding. The ID, DV and first-match rules still apply.

### C20 Switch messages

[Send-out](../engine/battle/common_text.asm#L113) and [recall](../engine/battle/common_text.asm#L195) previously divided by `floor(enemy max HP / 4)`. With current HP set to 1, previous HP set to maximum and a maximum of 1, 2 or 3, both remained in [the division loop](../engine/math/multiply_divide.asm#L71) with a zero divisor. Both returned at 4. These tiny maxima require abnormal data. The same approximation affects ordinary percentages. At 6/11 HP the send-out routine calculated 75% instead of 54%, crossing the 70% message threshold.

[SwitchHPPercent](../engine/battle/common_text.asm#L268) computes the percentage with a 24-bit product and the full 16-bit maximum. It stops at 100 and selects neutral text for zero maximum HP. Recall uses HP lost and retains [138](bugfix-compilation.md#138--recall-praise-after-healing)’s net-healing check. The [damage divisor guard](bugfix-compilation.md#121--damage-calculation-freezes) covers a different calculation.

### Other candidates and rule differences

| Report | Yellow evidence | Result |
| --- | --- | --- |
| C53 · Fishing | The [Cerulean Gym swimmer](../data/maps/objects/CeruleanGym.asm#L19) occupies water at (8, 7). From (9, 7) facing left, the original rod check accepted the occupied tile. | [All three rods](../engine/items/item_effects.asm#L2367) now share [Surf’s occupancy test](../engine/items/item_effects.asm#L827). The bag action rejects the swimmer even when the menu hides the sprite. Moving the swimmer away allows casting on foot. |
| C64 · Trainer levels | [ReadTrainer](../engine/battle/read_trainer_party.asm#L65) leaves the last level in `wCurEnemyLevel` for prize money. With a level-17 lead, [Misty’s team](../data/trainers/parties.asm#L657) set the stronger-opponent flag using Starmie’s 21. | [The comparison](../engine/battle/battle_transitions.asm#L138) now uses Staryu’s 18 and clears that flag. The prize still uses 21. The wild path is unchanged. |
| C67 · Payout sounds | [The payout loop](../engine/slots/slot_machine.asm#L731) requests a sound every four or eight frames. [Replaying the same ID](../audio/engine_3.asm#L71) restarted the active channel. | The loop skips the request while the reward is playing. Both test payouts transferred 12 coins, taking 48 and 96 simulated frames respectively. The test tracks channel activity and does not evaluate sound quality. |
| C89 · Encounter IDs | [Slot selection](../engine/battle/wild_encounters.asm#L71) accepted injected species `$00`, `$1F` (unused) and `$FF`. All 630 slots reached through the 249 compiled [grass and water map pointers](../data/wild/grass_water.asm) had valid Pokédex entries. | [The roster validator](../engine/integrity.asm#L401) now checks wild slots before the encounter fields change. Testing all 256 bytes on each terrain accepted exactly the 151 used indices. This does not demonstrate [203](bugfix-compilation.md#203--encounter-changes-a-bag-quantity) or [204](bugfix-compilation.md#204--unexpected-rhydon). |
| C92 · Map capacity | [InitSprites](../home/overworld.asm#L2189) starts at slot 1 and [Pikachu owns slot 15](../ram/wram.asm#L111). The largest current object lists contain 14 entries. | [The map macro](../macros/scripts/maps.asm#L81) accepted a 14-object test map and rejected 15 and 16 under `BUGFIX=1`. All three assembled with fixes off. The memory layout is unchanged. |

### Battle rule changes

These two changes apply only in `BUGFIX=1`. They are separate from the count of original Yellow defects. The three regression tests failed in 15 cases on the preceding patched build and passed on all three updated builds.

**C09 · Acid and Substitute.** [Entry 100](bugfix-compilation.md#100--breaking-a-substitute-cancels-move-effects) preserved move effects on a breaking hit. That let Acid lower Defense because [the stat routine](../engine/battle/effects.asm#L713) checked the decoy after damage. Crystal removes a duplicate roll. Yellow has only one roll, so [the break handler](../engine/battle/core.asm#L5550) now cancels only Acid’s Defense drop. Recoil, recharge, self-KO, Pay Day, multi-hit and confusion effects still resolve.

[The test](../tests/review.py#L1631) forces a successful secondary roll for each attacker. Against a 10 HP Substitute, hits for 9, 10 and 11 damage leave Defense at stage 7. A direct hit lowers it to stage 6.

**C43 · Confusion and medicine.** Fort Knox extends [Generation I Full Heal](https://bulbapedia.bulbagarden.net/wiki/Full_Heal#Generation_I) to cure confusion. [Player medicine](../engine/items/item_effects.asm#L1583) and [trainer medicine](../engine/battle/trainer_ai.asm#L652) clear both the flag and counter for Full Heal and Full Restore. [Brock](../engine/battle/trainer_ai.asm#L371) can use Full Heal for confusion alone. On the player side, [the status check](../engine/items/item_effects.asm#L1079) also accepts confusion alone at full HP.

[Trainer tests](../tests/review.py#L1670) check item use and the selected roster slot. [Player tests](../tests/review.py#L1698) check consumption, HP, major status and confusion. Using Antidote, treating a benched Pokémon or using medicine outside battle leaves the active confusion state alone.

## Report index

Each source ID appears once below. **Patch** and **Base** identify the 17 matches counted in the audit. **Adapted** marks the two additional battle rules. Other rows explain why the Crystal change does not transfer directly.

### Multiplayer battle engine

| Crystal | Topic | Yellow comparison |
| --- | --- | --- |
| [C01] | Simultaneous fainting | Neither Perish Song nor Spikes exists. Yellow’s residual damage order is a separate issue. |
| [C02], [C03] | Item multipliers and stat overflow | Thick Club, Light Ball and Metal Powder require held items. The shared screen multiplier is covered separately below. |
| [C04] | Screen overflow | **Patch** · [119](bugfix-compilation.md#119--reflect-or-light-screen-wraps-defense) [caps doubled Defense and Special](../engine/battle/core.asm#L4755) before narrowing. Crystal kept the older arithmetic in link play. Use matching patched Yellow peers. |
| [C05] | Guaranteed secondary effects | Yellow’s [effect routines](../engine/battle/effects.asm#L223) use individual thresholds. The perfect-accuracy fix in [071](bugfix-compilation.md#071--perfect-accuracy-still-misses) concerns the hit roll. |
| [C06], [C07] | Belly Drum and Berserk Gene | Neither effect exists. |
| [C08] | Confusion and explosive moves | [Player](../engine/battle/core.asm#L4082) and [enemy](../engine/battle/core.asm#L6576) self-hits clear the move effect before calculating damage. There are no held type boosts. |
| [C09] | Acid through Substitute | **Adapted** · [Acid cannot lower Defense on a breaking hit](#battle-rule-changes). |
| [C10] | Counter after item use | **Patch** · [110](bugfix-compilation.md#110--counter-reuses-old-damage) [resets damage each turn](../engine/battle/core.asm#L293) and [records eligible hits](../engine/battle/core.asm#L5061). An item supplies no hit. Mirror Coat is absent. |
| [C11] | Disable and boosted PP | **Base** · [095](bugfix-compilation.md#095--pp-up-bits-hide-exhaustion) [masks PP Up bits](../engine/battle/core.asm#L3071) after excluding the disabled slot. |
| [C12], [C13] | Pursuit and targeting hidden opponents | No Pursuit, Lock-On or Mind Reader. |
| [C14], [C15], [C16] | Beat Up synchronization, party size and flinching | No Beat Up or King’s Rock. |
| [C17], [C18], [C19] | Present, friendship power and Dragon items | Yellow lacks these moves and held-item effects, even though Pikachu has friendship. |
| [C20] | HP ratios | **Patch** · [273](bugfix-compilation.md#273--switch-messages-divide-by-zero) [Both message paths use exact ratios](#c20-switch-messages). |
| [C21] | Self-boost after a KO | No damaging move with this Generation II self-boost effect. |

### Single-player battle engine

| Crystal | Topic | Yellow comparison |
| --- | --- | --- |
| [C22] | Learning through Transform | No Sketch. Yellow’s move-slot problems involve other paths. |
| [C23] | Transformed captures | **Patch** · [087](bugfix-compilation.md#087--every-transformed-capture-becomes-ditto) [keeps the original species](../engine/items/item_effects.asm#L502) even if a wild Pokémon copied Transform. |
| [C24] | Medium Slow at level one | **Patch** · [007](bugfix-compilation.md#007--a-level-one-pokémon-jumps-to-level-100) [starts at zero](../engine/pokemon/experience.asm#L37) before the negative result can wrap. |
| [C25] | Tutorial with full storage | [The old man and opening Pikachu encounters](../engine/items/item_effects.asm#L128) bypass the capacity gate. |
| [C26] | Catch bonuses | [Burn, poison and paralysis](../engine/items/item_effects.asm#L244) subtract 12 from the first roll. Sleep and freeze subtract 25. |
| [C27], [C28], [C29], [C30] | Moon, Love, Fast and Heavy Balls | These balls and their eligibility tests are absent. |
| [C31] | High-HP captures | [Yellow multiplies maximum HP by 255](../engine/items/item_effects.asm#L267) in a wide field and quarters current HP with a minimum divisor of one. Crystal’s 341 boundary does not apply. |
| [C32] | Status on return | **Patch** · [271](bugfix-compilation.md#271--trainer-switches-erase-status-penalties) [Trainer switches reapply penalties](#c32-trainer-switches). |
| [C33] | Special Defense badge | Yellow has one Special stat. There is no second Special field to skip. |
| [C34], [C35], [C36] | Mean Look, Conversion2 and sun scoring | The AI lacks these moves and weather rules. |
| [C37] | Residual move scoring | [Yellow’s move scoring passes](../engine/battle/trainer_ai.asm#L106) lack the cautious AI’s random early return. |
| [C38], [C39] | Nightmare and Future Sight | No corresponding scoring paths. |
| [C40] | Offensive type passed to the AI | [The caller](../engine/battle/trainer_ai.asm#L203) loads move data and [the evaluator](../engine/battle/core.asm#L5927) reads `wEnemyMoveType` directly. |
| [C41] | Quarter-HP decision | [Yellow divides maximum HP](../engine/battle/trainer_ai.asm#L703) and compares the two-byte current HP with the quotient. |
| [C42] | Nightmare after medicine | No Nightmare status to clear. |
| [C43] | Confusion after medicine | **Adapted** · [Both sides can cure confusion](#battle-rule-changes). |
| [C44] | Penalties after trainer cures | **Patch** · [125](bugfix-compilation.md#125--cures-erase-stage-changes) [rebuilds stats](../engine/battle/trainer_ai.asm#L652) after Full Heal or Full Restore. |
| [C45] | Prize money read as an item | [Trainer routines](../engine/battle/trainer_ai.asm#L371) select items directly. No adjacent item-slot scan. |
| [C46] | Wild Teleport | [A low roll falls through to failure](../engine/battle/effects.asm#L1062) when the wild user is lower level. |
| [C47], [C48] | Rival DVs and held catch modifier | [Trainer DVs are fixed](../engine/battle/core.asm#L6825). There is no held-item catch modifier. |
| [C49] | Credits and input repeat | Yellow has no shared `hInMenu` flag controlling this behavior. |

### Overworld

| Crystal | Topic | Yellow comparison |
| --- | --- | --- |
| [C50] | Block IDs above 127 | [DrawTileBlock](../home/overworld.asm#L1565) forms a 16-bit offset from both nibbles. Block `$80` maps to `$0800`. |
| [C51] | Surf across a boundary | [Surf queues a direction](../engine/items/item_effects.asm#L786) through [ordinary step completion](../home/overworld.asm#L251) and [connection checks](../home/overworld.asm#L526). No separate slow-step script. |
| [C52] | Swimming NPC radius | [Route swimmers](../data/maps/objects/Route21.asm#L22) use stationary events. Yellow lacks Crystal’s swimming wander mode. |
| [C53] | Casting onto an NPC | **Patch** · [274](bugfix-compilation.md#274--fishing-on-an-occupied-water-tile) [Rods check the target square](#other-candidates-and-rule-differences). |
| [C54] | Day Care experience | [Yellow only rewrites experience at the level cap](../scripts/Daycare.asm#L85). Below it, partial progress survives. |

### Graphics

| Crystal | Topic | Yellow comparison |
| --- | --- | --- |
| [C55], [C56], [C57], [C58] | Ellipsis, port carpet, roof and stone tiles | Crystal-specific graphics, palettes and block data. No shared routine change. |
| [C59], [C60] | Unown hatching and Beat Up | The animations depend on absent features. |
| [C61], [C62] | HP bar timing and rounding | [One loop](../engine/gfx/hp_bar.asm#L82) handles both ranges. Yellow checks the pixel difference and [waits for numerical HP updates](../engine/gfx/hp_bar.asm#L204) on the player side. Neither Crystal instruction sequence is present. |
| [C63] | Park Ball animation | The Safari Zone uses a different ball and script. |
| [C64] | Entry animation | **Patch** · [275](bugfix-compilation.md#275--battle-transition-uses-the-last-trainer-level) [Trainer transitions use the lead](#other-candidates-and-rule-differences). |
| [C65] | Trainer appearance | The listed trainer placements and palette assignments belong to Crystal’s maps. |
| [C66] | Tackle | [Yellow moves the picture on the tilemap](../engine/battle/animations.asm#L1531). Crystal changes the number of sprite rows copied. |

### Audio

| Crystal | Topic | Yellow comparison |
| --- | --- | --- |
| [C67] | Slot machine payout | **Patch** · [276](bugfix-compilation.md#276--slot-payouts-interrupt-the-coin-sound) [Active reward sounds finish](#other-candidates-and-rule-differences). |
| [C68] | Rocket theme | No dedicated Rocket battle track for these trainer classes. |
| [C69] | Silent collisions | [Land](../home/overworld.asm#L1273) and [water](../home/overworld.asm#L1704) check the playing sound directly. No standing-direction index into an edge table. |
| [C70] | Roaming beast cries | The three species and their cries are absent. |
| [C71] | Flee sound | [Yellow already waits for the current sound](../engine/battle/core.asm#L275) before playing the escape effect. |

### Text

| Crystal | Topic | Yellow comparison |
| --- | --- | --- |
| [C72] | Five-digit awards | [Four digits](../data/text/text_2.asm#L1277) suffice. Even a base yield of 255 at level 100 gives at most 3,642 after [division by seven](../engine/battle/experience.asm#L80), then 5,463 and 8,194 after [both boosts](../engine/battle/experience.asm#L408). |
| [C73], [C74] | Evolution stone display | [The buffer](../ram/wram.asm#L1086) fits Eevee’s three four-byte records plus the terminator. [The scanner](../engine/menus/party_menu.asm#L140) handles Yellow’s record formats. There is no stat-based evolution. |
| [C75], [C76] | Hall of Fame title and radio | No matching 200-win title or radio sign-off. |

### Scripted events

| Crystal | Topic | Yellow comparison |
| --- | --- | --- |
| [C77], [C78] | Clair’s reward and Daisy’s grooming | Neither script exists in Yellow. Pikachu friendship has separate triggers. |
| [C79], [C80], [C81] | Magikarp measurement | No length calculation, conversion or Lake of Rage bonus. |
| [C82] | Trainer name length | **Patch** · [272](bugfix-compilation.md#272--starter-check-ignores-the-end-of-the-trainer-name) [Full trainer name checked](#c82-starter-ownership). |
| [C83] | Day Care ownership search | No equivalent legendary beast gate. A check for an active companion intentionally searches the party. |
| [C84], [C85] | Phone command and returning Shuckie | No phone interpreter or borrowed Shuckle event. |

### Internal routines

| Crystal | Topic | Yellow comparison |
| --- | --- | --- |
| [C86] | Interrupted writes | **Patch** · [001](bugfix-compilation.md#001--box-change-cloning) and [002](bugfix-compilation.md#002--continue-accepts-an-interrupted-save) share an [interruption marker](../engine/menus/save.asm#L374) across box and main saves. It detects incomplete writes without restoring overwritten data. |
| [C87] | Script stack depth | Yellow does not use Crystal’s fixed-depth script return stack. |
| [C88] | Sprite graphics capacity | [The picture loader](../engine/overworld/map_sprites.asm#L53) bounds regular and small picture searches separately. Map object counts are a different limit. |
| [C89] | Wild species validation | **Patch** · [277](bugfix-compilation.md#277--invalid-wild-species-reach-battle-setup) [Invalid slots rejected](#other-candidates-and-rule-differences). |
| [C90] | Encounter time of day | No morning, day or night encounter tables. |
| [C91] | Object dispatch after failed lookup | Yellow has no equivalent `TryObjectEvent` dispatch. [Text command handling](../home/text_script.asm#L37) is separate. |
| [C92] | Map object overflow | **Patch** · [278](bugfix-compilation.md#278--map-objects-can-occupy-the-follower-slot) [Assembly reserves the player and follower slots](#other-candidates-and-rule-differences). |
| [C93] | WRAM bank clearing | [Yellow clears its flat WRAM region](../home/init.asm#L33) without cycling through seven switchable banks. |
| [C94] | Partial animation cleanup | [AnimationCleanOAM](../engine/battle/animations.asm#L685) calls [ClearSprites](../home/clear_sprites.asm#L1), which uses the full shadow OAM buffer length. |
| [C95] | Options on entry | **Patch** · [034](bugfix-compilation.md#034--options-change-on-entry) [clears pending direction input](../engine/menus/options.asm#L12) before initializing the rows. |

[C01]: https://github.com/pret/pokecrystal/blob/cd787f948bdf0d9b3ecf63912e98511fe5c96d66/docs/bugs_and_glitches.md?plain=1#L126
[C02]: https://github.com/pret/pokecrystal/blob/cd787f948bdf0d9b3ecf63912e98511fe5c96d66/docs/bugs_and_glitches.md?plain=1#L174
[C03]: https://github.com/pret/pokecrystal/blob/cd787f948bdf0d9b3ecf63912e98511fe5c96d66/docs/bugs_and_glitches.md?plain=1#L200
[C04]: https://github.com/pret/pokecrystal/blob/cd787f948bdf0d9b3ecf63912e98511fe5c96d66/docs/bugs_and_glitches.md?plain=1#L287
[C05]: https://github.com/pret/pokecrystal/blob/cd787f948bdf0d9b3ecf63912e98511fe5c96d66/docs/bugs_and_glitches.md?plain=1#L314
[C06]: https://github.com/pret/pokecrystal/blob/cd787f948bdf0d9b3ecf63912e98511fe5c96d66/docs/bugs_and_glitches.md?plain=1#L355
[C07]: https://github.com/pret/pokecrystal/blob/cd787f948bdf0d9b3ecf63912e98511fe5c96d66/docs/bugs_and_glitches.md?plain=1#L382
[C08]: https://github.com/pret/pokecrystal/blob/cd787f948bdf0d9b3ecf63912e98511fe5c96d66/docs/bugs_and_glitches.md?plain=1#L414
[C09]: https://github.com/pret/pokecrystal/blob/cd787f948bdf0d9b3ecf63912e98511fe5c96d66/docs/bugs_and_glitches.md?plain=1#L507
[C10]: https://github.com/pret/pokecrystal/blob/cd787f948bdf0d9b3ecf63912e98511fe5c96d66/docs/bugs_and_glitches.md?plain=1#L542
[C11]: https://github.com/pret/pokecrystal/blob/cd787f948bdf0d9b3ecf63912e98511fe5c96d66/docs/bugs_and_glitches.md?plain=1#L568
[C12]: https://github.com/pret/pokecrystal/blob/cd787f948bdf0d9b3ecf63912e98511fe5c96d66/docs/bugs_and_glitches.md?plain=1#L591
[C13]: https://github.com/pret/pokecrystal/blob/cd787f948bdf0d9b3ecf63912e98511fe5c96d66/docs/bugs_and_glitches.md?plain=1#L620
[C14]: https://github.com/pret/pokecrystal/blob/cd787f948bdf0d9b3ecf63912e98511fe5c96d66/docs/bugs_and_glitches.md?plain=1#L642
[C15]: https://github.com/pret/pokecrystal/blob/cd787f948bdf0d9b3ecf63912e98511fe5c96d66/docs/bugs_and_glitches.md?plain=1#L675
[C16]: https://github.com/pret/pokecrystal/blob/cd787f948bdf0d9b3ecf63912e98511fe5c96d66/docs/bugs_and_glitches.md?plain=1#L706
[C17]: https://github.com/pret/pokecrystal/blob/cd787f948bdf0d9b3ecf63912e98511fe5c96d66/docs/bugs_and_glitches.md?plain=1#L724
[C18]: https://github.com/pret/pokecrystal/blob/cd787f948bdf0d9b3ecf63912e98511fe5c96d66/docs/bugs_and_glitches.md?plain=1#L753
[C19]: https://github.com/pret/pokecrystal/blob/cd787f948bdf0d9b3ecf63912e98511fe5c96d66/docs/bugs_and_glitches.md?plain=1#L802
[C20]: https://github.com/pret/pokecrystal/blob/cd787f948bdf0d9b3ecf63912e98511fe5c96d66/docs/bugs_and_glitches.md?plain=1#L818
[C21]: https://github.com/pret/pokecrystal/blob/cd787f948bdf0d9b3ecf63912e98511fe5c96d66/docs/bugs_and_glitches.md?plain=1#L913
[C22]: https://github.com/pret/pokecrystal/blob/cd787f948bdf0d9b3ecf63912e98511fe5c96d66/docs/bugs_and_glitches.md?plain=1#L960
[C23]: https://github.com/pret/pokecrystal/blob/cd787f948bdf0d9b3ecf63912e98511fe5c96d66/docs/bugs_and_glitches.md?plain=1#L978
[C24]: https://github.com/pret/pokecrystal/blob/cd787f948bdf0d9b3ecf63912e98511fe5c96d66/docs/bugs_and_glitches.md?plain=1#L1019
[C25]: https://github.com/pret/pokecrystal/blob/cd787f948bdf0d9b3ecf63912e98511fe5c96d66/docs/bugs_and_glitches.md?plain=1#L1051
[C26]: https://github.com/pret/pokecrystal/blob/cd787f948bdf0d9b3ecf63912e98511fe5c96d66/docs/bugs_and_glitches.md?plain=1#L1083
[C27]: https://github.com/pret/pokecrystal/blob/cd787f948bdf0d9b3ecf63912e98511fe5c96d66/docs/bugs_and_glitches.md?plain=1#L1109
[C28]: https://github.com/pret/pokecrystal/blob/cd787f948bdf0d9b3ecf63912e98511fe5c96d66/docs/bugs_and_glitches.md?plain=1#L1133
[C29]: https://github.com/pret/pokecrystal/blob/cd787f948bdf0d9b3ecf63912e98511fe5c96d66/docs/bugs_and_glitches.md?plain=1#L1150
[C30]: https://github.com/pret/pokecrystal/blob/cd787f948bdf0d9b3ecf63912e98511fe5c96d66/docs/bugs_and_glitches.md?plain=1#L1171
[C31]: https://github.com/pret/pokecrystal/blob/cd787f948bdf0d9b3ecf63912e98511fe5c96d66/docs/bugs_and_glitches.md?plain=1#L1204
[C32]: https://github.com/pret/pokecrystal/blob/cd787f948bdf0d9b3ecf63912e98511fe5c96d66/docs/bugs_and_glitches.md?plain=1#L1239
[C33]: https://github.com/pret/pokecrystal/blob/cd787f948bdf0d9b3ecf63912e98511fe5c96d66/docs/bugs_and_glitches.md?plain=1#L1257
[C34]: https://github.com/pret/pokecrystal/blob/cd787f948bdf0d9b3ecf63912e98511fe5c96d66/docs/bugs_and_glitches.md?plain=1#L1283
[C35]: https://github.com/pret/pokecrystal/blob/cd787f948bdf0d9b3ecf63912e98511fe5c96d66/docs/bugs_and_glitches.md?plain=1#L1299
[C36]: https://github.com/pret/pokecrystal/blob/cd787f948bdf0d9b3ecf63912e98511fe5c96d66/docs/bugs_and_glitches.md?plain=1#L1313
[C37]: https://github.com/pret/pokecrystal/blob/cd787f948bdf0d9b3ecf63912e98511fe5c96d66/docs/bugs_and_glitches.md?plain=1#L1335
[C38]: https://github.com/pret/pokecrystal/blob/cd787f948bdf0d9b3ecf63912e98511fe5c96d66/docs/bugs_and_glitches.md?plain=1#L1361
[C39]: https://github.com/pret/pokecrystal/blob/cd787f948bdf0d9b3ecf63912e98511fe5c96d66/docs/bugs_and_glitches.md?plain=1#L1378
[C40]: https://github.com/pret/pokecrystal/blob/cd787f948bdf0d9b3ecf63912e98511fe5c96d66/docs/bugs_and_glitches.md?plain=1#L1393
[C41]: https://github.com/pret/pokecrystal/blob/cd787f948bdf0d9b3ecf63912e98511fe5c96d66/docs/bugs_and_glitches.md?plain=1#L1423
[C42]: https://github.com/pret/pokecrystal/blob/cd787f948bdf0d9b3ecf63912e98511fe5c96d66/docs/bugs_and_glitches.md?plain=1#L1449
[C43]: https://github.com/pret/pokecrystal/blob/cd787f948bdf0d9b3ecf63912e98511fe5c96d66/docs/bugs_and_glitches.md?plain=1#L1474
[C44]: https://github.com/pret/pokecrystal/blob/cd787f948bdf0d9b3ecf63912e98511fe5c96d66/docs/bugs_and_glitches.md?plain=1#L1510
[C45]: https://github.com/pret/pokecrystal/blob/cd787f948bdf0d9b3ecf63912e98511fe5c96d66/docs/bugs_and_glitches.md?plain=1#L1532
[C46]: https://github.com/pret/pokecrystal/blob/cd787f948bdf0d9b3ecf63912e98511fe5c96d66/docs/bugs_and_glitches.md?plain=1#L1560
[C47]: https://github.com/pret/pokecrystal/blob/cd787f948bdf0d9b3ecf63912e98511fe5c96d66/docs/bugs_and_glitches.md?plain=1#L1580
[C48]: https://github.com/pret/pokecrystal/blob/cd787f948bdf0d9b3ecf63912e98511fe5c96d66/docs/bugs_and_glitches.md?plain=1#L1595
[C49]: https://github.com/pret/pokecrystal/blob/cd787f948bdf0d9b3ecf63912e98511fe5c96d66/docs/bugs_and_glitches.md?plain=1#L1618
[C50]: https://github.com/pret/pokecrystal/blob/cd787f948bdf0d9b3ecf63912e98511fe5c96d66/docs/bugs_and_glitches.md?plain=1#L1676
[C51]: https://github.com/pret/pokecrystal/blob/cd787f948bdf0d9b3ecf63912e98511fe5c96d66/docs/bugs_and_glitches.md?plain=1#L1701
[C52]: https://github.com/pret/pokecrystal/blob/cd787f948bdf0d9b3ecf63912e98511fe5c96d66/docs/bugs_and_glitches.md?plain=1#L1770
[C53]: https://github.com/pret/pokecrystal/blob/cd787f948bdf0d9b3ecf63912e98511fe5c96d66/docs/bugs_and_glitches.md?plain=1#L1785
[C54]: https://github.com/pret/pokecrystal/blob/cd787f948bdf0d9b3ecf63912e98511fe5c96d66/docs/bugs_and_glitches.md?plain=1#L1813
[C55]: https://github.com/pret/pokecrystal/blob/cd787f948bdf0d9b3ecf63912e98511fe5c96d66/docs/bugs_and_glitches.md?plain=1#L1866
[C56]: https://github.com/pret/pokecrystal/blob/cd787f948bdf0d9b3ecf63912e98511fe5c96d66/docs/bugs_and_glitches.md?plain=1#L1877
[C57]: https://github.com/pret/pokecrystal/blob/cd787f948bdf0d9b3ecf63912e98511fe5c96d66/docs/bugs_and_glitches.md?plain=1#L1888
[C58]: https://github.com/pret/pokecrystal/blob/cd787f948bdf0d9b3ecf63912e98511fe5c96d66/docs/bugs_and_glitches.md?plain=1#L1907
[C59]: https://github.com/pret/pokecrystal/blob/cd787f948bdf0d9b3ecf63912e98511fe5c96d66/docs/bugs_and_glitches.md?plain=1#L1918
[C60]: https://github.com/pret/pokecrystal/blob/cd787f948bdf0d9b3ecf63912e98511fe5c96d66/docs/bugs_and_glitches.md?plain=1#L1950
[C61]: https://github.com/pret/pokecrystal/blob/cd787f948bdf0d9b3ecf63912e98511fe5c96d66/docs/bugs_and_glitches.md?plain=1#L1974
[C62]: https://github.com/pret/pokecrystal/blob/cd787f948bdf0d9b3ecf63912e98511fe5c96d66/docs/bugs_and_glitches.md?plain=1#L1997
[C63]: https://github.com/pret/pokecrystal/blob/cd787f948bdf0d9b3ecf63912e98511fe5c96d66/docs/bugs_and_glitches.md?plain=1#L2020
[C64]: https://github.com/pret/pokecrystal/blob/cd787f948bdf0d9b3ecf63912e98511fe5c96d66/docs/bugs_and_glitches.md?plain=1#L2039
[C65]: https://github.com/pret/pokecrystal/blob/cd787f948bdf0d9b3ecf63912e98511fe5c96d66/docs/bugs_and_glitches.md?plain=1#L2191
[C66]: https://github.com/pret/pokecrystal/blob/cd787f948bdf0d9b3ecf63912e98511fe5c96d66/docs/bugs_and_glitches.md?plain=1#L2222
[C67]: https://github.com/pret/pokecrystal/blob/cd787f948bdf0d9b3ecf63912e98511fe5c96d66/docs/bugs_and_glitches.md?plain=1#L2241
[C68]: https://github.com/pret/pokecrystal/blob/cd787f948bdf0d9b3ecf63912e98511fe5c96d66/docs/bugs_and_glitches.md?plain=1#L2263
[C69]: https://github.com/pret/pokecrystal/blob/cd787f948bdf0d9b3ecf63912e98511fe5c96d66/docs/bugs_and_glitches.md?plain=1#L2283
[C70]: https://github.com/pret/pokecrystal/blob/cd787f948bdf0d9b3ecf63912e98511fe5c96d66/docs/bugs_and_glitches.md?plain=1#L2312
[C71]: https://github.com/pret/pokecrystal/blob/cd787f948bdf0d9b3ecf63912e98511fe5c96d66/docs/bugs_and_glitches.md?plain=1#L2335
[C72]: https://github.com/pret/pokecrystal/blob/cd787f948bdf0d9b3ecf63912e98511fe5c96d66/docs/bugs_and_glitches.md?plain=1#L2350
[C73]: https://github.com/pret/pokecrystal/blob/cd787f948bdf0d9b3ecf63912e98511fe5c96d66/docs/bugs_and_glitches.md?plain=1#L2378
[C74]: https://github.com/pret/pokecrystal/blob/cd787f948bdf0d9b3ecf63912e98511fe5c96d66/docs/bugs_and_glitches.md?plain=1#L2403
[C75]: https://github.com/pret/pokecrystal/blob/cd787f948bdf0d9b3ecf63912e98511fe5c96d66/docs/bugs_and_glitches.md?plain=1#L2424
[C76]: https://github.com/pret/pokecrystal/blob/cd787f948bdf0d9b3ecf63912e98511fe5c96d66/docs/bugs_and_glitches.md?plain=1#L2444
[C77]: https://github.com/pret/pokecrystal/blob/cd787f948bdf0d9b3ecf63912e98511fe5c96d66/docs/bugs_and_glitches.md?plain=1#L2468
[C78]: https://github.com/pret/pokecrystal/blob/cd787f948bdf0d9b3ecf63912e98511fe5c96d66/docs/bugs_and_glitches.md?plain=1#L2493
[C79]: https://github.com/pret/pokecrystal/blob/cd787f948bdf0d9b3ecf63912e98511fe5c96d66/docs/bugs_and_glitches.md?plain=1#L2538
[C80]: https://github.com/pret/pokecrystal/blob/cd787f948bdf0d9b3ecf63912e98511fe5c96d66/docs/bugs_and_glitches.md?plain=1#L2567
[C81]: https://github.com/pret/pokecrystal/blob/cd787f948bdf0d9b3ecf63912e98511fe5c96d66/docs/bugs_and_glitches.md?plain=1#L2612
[C82]: https://github.com/pret/pokecrystal/blob/cd787f948bdf0d9b3ecf63912e98511fe5c96d66/docs/bugs_and_glitches.md?plain=1#L2629
[C83]: https://github.com/pret/pokecrystal/blob/cd787f948bdf0d9b3ecf63912e98511fe5c96d66/docs/bugs_and_glitches.md?plain=1#L2660
[C84]: https://github.com/pret/pokecrystal/blob/cd787f948bdf0d9b3ecf63912e98511fe5c96d66/docs/bugs_and_glitches.md?plain=1#L2687
[C85]: https://github.com/pret/pokecrystal/blob/cd787f948bdf0d9b3ecf63912e98511fe5c96d66/docs/bugs_and_glitches.md?plain=1#L2710
[C86]: https://github.com/pret/pokecrystal/blob/cd787f948bdf0d9b3ecf63912e98511fe5c96d66/docs/bugs_and_glitches.md?plain=1#L2724
[C87]: https://github.com/pret/pokecrystal/blob/cd787f948bdf0d9b3ecf63912e98511fe5c96d66/docs/bugs_and_glitches.md?plain=1#L2731
[C88]: https://github.com/pret/pokecrystal/blob/cd787f948bdf0d9b3ecf63912e98511fe5c96d66/docs/bugs_and_glitches.md?plain=1#L2770
[C89]: https://github.com/pret/pokecrystal/blob/cd787f948bdf0d9b3ecf63912e98511fe5c96d66/docs/bugs_and_glitches.md?plain=1#L2803
[C90]: https://github.com/pret/pokecrystal/blob/cd787f948bdf0d9b3ecf63912e98511fe5c96d66/docs/bugs_and_glitches.md?plain=1#L2823
[C91]: https://github.com/pret/pokecrystal/blob/cd787f948bdf0d9b3ecf63912e98511fe5c96d66/docs/bugs_and_glitches.md?plain=1#L2842
[C92]: https://github.com/pret/pokecrystal/blob/cd787f948bdf0d9b3ecf63912e98511fe5c96d66/docs/bugs_and_glitches.md?plain=1#L2870
[C93]: https://github.com/pret/pokecrystal/blob/cd787f948bdf0d9b3ecf63912e98511fe5c96d66/docs/bugs_and_glitches.md?plain=1#L2901
[C94]: https://github.com/pret/pokecrystal/blob/cd787f948bdf0d9b3ecf63912e98511fe5c96d66/docs/bugs_and_glitches.md?plain=1#L2928
[C95]: https://github.com/pret/pokecrystal/blob/cd787f948bdf0d9b3ecf63912e98511fe5c96d66/docs/bugs_and_glitches.md?plain=1#L2947
