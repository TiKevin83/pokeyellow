# Pokémon Yellow bugfix compilation

This audit groups **278 reports into 267 entries** in Pokémon Yellow and related releases. It compares the behavior of international Yellow with the fixes enabled by `BUGFIX=1` across battles, overworld events, menus, graphics, audio, storage, saves and link play.

The patch addresses **178 entries** and reduces the risk in one more. International Yellow already handles 37 cases. Of the remaining 51 entries, 22 concern other releases, seven document intentional choices and 22 need further investigation.

Each entry describes the symptom, the outcome with the fix or the expected behavior, and the underlying programming mistake where known. Source tables and local revision IDs identify the evidence for each issue. Reports that trace to the same programming mistake share an entry. Separate mistakes can affect the same feature. Browse the [contents](#contents) or search by source ID or CWE number.

## Verification and limits

The [gameplay](../tests/review.py), [integrity](../tests/integrity.py), [hardening](../tests/hardening.py), [Substitute](../tests/substitute.py) and [random generator](../tests/xorshift.py) suites passed 145 checks on each of the release, debug and Virtual Console builds. With `BUGFIX=0`, the release ROM, debug ROM and VC patch matched their reference hashes.

With [faster sprite decompression](bugfix-hardening.md#sprite-decompression), the scripted opening reached the same position in the player’s room 191 frames earlier than the preceding patched build on each variant. All 380 compressed sprites decoded identically in both orientations.

The tests run assembled routines with controlled inputs. Some simulate the display, sound, link partner or surrounding scripts. Full gameplay checks remain for some map events, movement sequences, graphics and link interactions. Use matching patched builds for link play because the battle rules and random draws have changed. Back up saves before testing. Interruption detection cannot roll back a write.

The [gameplay tests](../tests/review.py) cover the ten findings from local source comments and Git history (254–263). Together with the [save test](../tests/integrity.py#L162), they also cover the seven Glitch City reports numbered 264–270. Five of those checks failed on the [first v1.1 build](https://github.com/TiKevin83/pokeyellow/commit/6645e63d92be8d270b09bd9336507da7c347ac24) and pass on the revised build. The escape spin (266, now in 148) and binoculars (269, now in 153) passed on both builds. The intro test renders frames in PyBoy.

The [Crystal review](pokecrystal.md#additional-findings) added seven [emulator checks](../tests/review.py#L1616) for entries 271–277. For entry 278, test maps with 14, 15 and 16 objects assembled in original mode. The patched build accepted 14 and rejected both larger maps. Three more checks cover [Acid and confusion cures](pokecrystal.md#battle-rule-changes).

## Reading an entry

- **Changed** and **Protected** both indicate that the patch addresses the reported problem. **Mitigated** means the patch reduces the risk while leaving a possible failure.
- **Base** means the international Yellow path already addresses or avoids the problem. **Other** identifies another release or service. **Choice** records an unchanged rule or presentation decision.
- **Not reproduced** records a negative replay result. **Latent** describes a conditional implementation concern. **Unverified** identifies a report that still needs reproduction or a stronger trace. Expected behavior describes the goal for an unresolved case.
- **Developer mistake** describes the implementation error where known. For a choice or an unconfirmed report it records the limits of the evidence. [CWE](https://cwe.mitre.org/data/index.html) numbers describe programming mistakes by analogy for gameplay issues. They do not imply a security finding. Entries without an established Yellow defect can have no CWE.

The [OWASP risk ratings](owasp.md) estimate the impact and likelihood of each reported behavior before the fix. Merged entries link to the original ratings by report number. The linked severity uses the OWASP matrix with gameplay factors. The score out of 10 ranks reports within each severity. Base, Other and Choice ratings are for comparison. Latent, Unverified and Not reproduced ratings are provisional.

### Source key

**Yes** links to a mention in the reviewed material. **No** means no matching mention was located in that source set. A dash (—) marks a source we have yet to check. These are coverage labels. A mention can describe the same bug family in another version or group several effects under one heading. The ID links above each table include all matching rows, including additional references in the same column.

- **Local** refers to the [three Yellow entries][P23] this compilation replaced (P, source line). **Archive** refers to the [earlier four-entry version][Y22] (Y, original line), which also covered Counter.
- **Source comments and Git history** provide evidence for entries 254–263. These entries cite local revisions in place of comparison tables. A revision may be newer than the code it describes. The Glitch City review found no direct matches for these ten entries.
- **Red/Blue** uses the 94 [archived pokered wiki](https://github.com/pret/pokered/wiki/%5BARCHIVED%5D-Bugs-and-Glitches) cases (H, heading order in wiki revision `3317246`).
- **TCRF** uses 66 headings from the [local transcription](tcrf-bugs.md) (T, source line).
- **Bulbapedia** covers 139 headings from the Generation I lists, including 26 from [general revision 4681288](https://bulbapedia.bulbagarden.net/w/index.php?title=List_of_glitches_in_Generation_I&oldid=4681288) (G), 52 from [overworld revision 4683058](https://bulbapedia.bulbagarden.net/w/index.php?title=List_of_overworld_glitches_in_Generation_I&oldid=4683058) (W) and 61 from [battle revision 4658166](https://bulbapedia.bulbagarden.net/w/index.php?title=List_of_battle_glitches_in_Generation_I&oldid=4658166) (B).
- **Serebii** covers the selected [FAQ][F] and [forum posts][S], including [the Ditto variation](https://forums.serebii.net/threads/missingno-and-glitches-talk-about-them-here.76413/page-110). **Smogon** uses the [RBY mechanics guide][M]. The forum references cover only these selected discussions.
- **Glitch City** covers the [Yellow follower investigation][L] and all 73 pages listed directly in the [Generation I category](https://glitchcity.wiki/wiki/Category:Generation_I_glitches), including the [natural glitch list][GC01] and [master directory][GC02]. GC01–GC73 follow the category order at review. GC01a–GC01n identify 14 additional articles linked from the natural glitch list. Each wiki ID links to the revision reviewed. The review excludes navigation boxes and a recursive search of the 29 subcategories. Of the seven reports numbered 264–270, five added entries and two described additional symptoms of existing bugs.
- **Static Yellow** covers the [ROM hack at revision `eee46f5e`](https://github.com/CreamElDudJafar/StaticYellow/tree/eee46f5e2b7466ae3c9da447552879f074741a6e), its commit history and selected source files (SY, entry number). The 79 matches link to commits, documentation or code that addresses the same case. A mention counts even if the change was later reverted. Coverage does not establish that the two games behave identically.
- **Crystal** covers [all 95 reports](pokecrystal.md#report-index) in [pret’s guide at `cd787f94`](https://github.com/pret/pokecrystal/blob/cd787f948bdf0d9b3ecf63912e98511fe5c96d66/docs/bugs_and_glitches.md). C01–C95 follow heading order. Sixteen reports match 17 entries because C86 covers both box transfers and main saves. The C references appear in the source lists. Entries 271–278 describe fixes from this review. Two additional [battle rule changes](pokecrystal.md#battle-rule-changes) adapt C09 and C43. They are excluded from the defect counts and ratings.

### Fixes by source

The Red/Blue column counts the archived guide. The restored wiki guides overlap with these sources and are excluded from the totals.

Each entry counts once per source, even if the source describes several symptoms. The **Fixes** column includes only entries marked **Changed** or **Protected**. Several sources can mention the same fix, so the rows overlap.

| Source | Entries | Fixes |
| --- | ---: | ---: |
| Local | 3 | 3 |
| Archive | 4 | 4 |
| Red/Blue | 94 | 57 |
| TCRF | 97 | 79 |
| Bulbapedia | 140 | 80 |
| Serebii | 2 | 2 |
| Smogon | 29 | 29 |
| Glitch City | 118 | 76 |
| Static Yellow | 79 | 64 |
| [Crystal](pokecrystal.md) | 17 | 16 |
| Source comments and Git history | 10 | 10 |

Six fixes cite only the [hardening notes](bugfix-hardening.md). The inline D references identify implementation details by line number and are excluded from the source counts.

## Contents

Entries are grouped by topic. Gaps in the numbering reflect merged reports. Unnumbered leads at the end of a topic identify Glitch City reports for separate review and are excluded from the counts. A fix for one prerequisite may leave other ways to trigger a glitch.

- [Save and quit RNG manipulation](#save-and-quit-rng-manipulation)
- [Storage, rewards and travel](#storage-rewards-and-travel)
- [Pikachu and the adventure](#pikachu-and-the-adventure)
- [Battle mechanics and presentation](#battle-mechanics-and-presentation)
- [Menus, map events and audiovisual effects](#menus-map-events-and-audiovisual-effects)
- [Data integrity and exceptional states](#data-integrity-and-exceptional-states)
- [Gameplay and presentation choices](#gameplay-and-presentation-choices)
- [Reports specific to other versions](#reports-specific-to-other-versions)
- [Map data, elevators and interactions](#map-data-elevators-and-interactions)

## Save and quit RNG manipulation

[Critical · 8.65/10](owasp.md#speedrunning)

The [Yellow speedrunning FAQ](https://www.speedrun.com/pkmnyellow/forums/g6pc5) documents using a completed save and a hard reset to influence encounters. This technique leaves the save intact. It is tracked separately from the 278 issue reports because its use can be permitted by category rules.

Original Yellow draws on the hardware divider. Fort Knox uses [Xorshift](../engine/math/random.asm#L1), [saves four bytes of generator state](../engine/menus/save.asm#L417) and [restores them on Continue](../engine/menus/save.asm#L64). The [save tests](../tests/integrity.py#L191) check that state survives a reload. They do not establish that all manipulation is prevented.

## Storage, rewards and travel

### 001 · Box change cloning

**Protected** · [CWE-754] · [G07], [GC01], [GC01e], [D44], [C86] · [Medium · 6.00/10](owasp.md#issue-001)

**Before** An interrupted box transfer can leave the party and the box reflecting different saves.

**After** The save marker spans the old box transfer, new box and party. An interrupted snapshot fails validation.

#### Developer mistake

The [box transfer](../engine/menus/save.asm#L534) wrote the outgoing box before the main save began. A reset in that gap could leave the same Pokémon in both the box and the saved party. The interruption marker now covers that first write as well as the [main save](#002--continue-accepts-an-interrupted-save).

| Local | Archive | Red/Blue | TCRF | Bulbapedia | Serebii | Smogon | Glitch City | Static Yellow |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| No | No | No | No | [Yes][G07] | No | No | [Yes][GC01e] | No |

<a name="003--new-game-inherits-an-old-party"></a>

### 002 · Continue accepts an interrupted save

**Protected** · [CWE-754] · [G10], [G11], [H93], [GC01], [GC02], [GC52], [D44], [C86] · [002 · Critical · 7.70/10](owasp.md#issue-002)

**Before** A reset during a save can leave a file that passes validation even though its sections come from different saves. When a new game replaces an old one, the new player can inherit the old party or an invalid party count ([003 · High · 6.70/10](owasp.md#issue-003)). The [save corruption speedrun route](owasp.md#speedrunning) also relies on access beyond the inventory (191).

**After** Continue rejects an unfinished save. It cannot recover data that was already overwritten.

#### Developer mistake

The game wrote a valid checksum after each section. The [save routine](../engine/menus/save.asm#L374) now keeps the interruption marker set until it has written the main data, party, Pokédex and final checksum.

| Local | Archive | Red/Blue | TCRF | Bulbapedia | Serebii | Smogon | Glitch City | Static Yellow |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| No | No | [Yes][H93] | No | [Yes][G10] | No | No | [Yes][GC02] | No |

### 004 · Reset during a trade

**Mitigated** · [CWE-362], [CWE-393] · [G12], [GC01], [GC01e] · [Medium · 6.15/10](owasp.md#issue-004)

**Before** One console can keep the outgoing Pokémon while the other has saved the incoming one.

**With the mitigation** Each console saves the swap before animation and any evolution before the final acknowledgement. A reset between the two physical writes remains possible.

#### Developer mistake

The game deferred saving until after the animation and completion message. The cartridges have independent storage.

[cable_club.asm L856](../engine/link/cable_club.asm#L856)

| Local | Archive | Red/Blue | TCRF | Bulbapedia | Serebii | Smogon | Glitch City | Static Yellow |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| No | No | No | No | [Yes][G12] | No | No | [Yes][GC01e] | No |

### 005 · Depositing the last conscious Pokémon

**Changed** · [CWE-754] · [G08], [T279] · [Medium · 5.25/10](owasp.md#issue-005)

**Before** A party of fainted Pokémon remains after a PC or day-care deposit and can black out immediately.

**After** Both services refuse the deposit unless at least one other member has HP.

#### Developer mistake

The count check treated fainted members as usable replacements.

[bills_pc.asm L211](../engine/pokemon/bills_pc.asm#L211) · [Daycare.asm L39](../scripts/Daycare.asm#L39)

| Local | Archive | Red/Blue | TCRF | Bulbapedia | Serebii | Smogon | Glitch City | Static Yellow |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| No | No | No | [Yes][T279] | [Yes][G08] | No | No | No | No |

### 006 · PC withdrawal never returns

**Changed** · [CWE-835] · [G01] · [Medium · 5.70/10](owasp.md#issue-006)

**Before** An extreme experience total can keep the player waiting forever when withdrawing a boxed Pokémon.

**After** The level search stops at 100 even if the stored total is too large.

#### Developer mistake

An eight-bit level counter could wrap before reaching a larger experience threshold.

[experience.asm L8](../engine/pokemon/experience.asm#L8)

| Local | Archive | Red/Blue | TCRF | Bulbapedia | Serebii | Smogon | Glitch City | Static Yellow |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| No | No | No | No | [Yes][G01] | No | No | No | No |

### 007 · A level-one Pokémon jumps to level 100

**Changed** · [CWE-191] · [B10], [GC01], [C24] · [Critical · 8.20/10](owasp.md#issue-007)

**Before** A small award can propel a newly generated Medium Slow Pokémon straight to the cap.

**After** The low end starts at zero experience. Existing malformed totals are not rewritten.

#### Developer mistake

At level one the growth formula yields −54, which an unsigned experience field represents as a very large number.

[experience.asm L38](../engine/pokemon/experience.asm#L38)

| Local | Archive | Red/Blue | TCRF | Bulbapedia | Serebii | Smogon | Glitch City | Static Yellow |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| No | No | No | No | [Yes][B10] | No | No | [Yes][GC01] | No |

### 008 · Rare Candy wraps the level byte

**Changed** · [CWE-190] · [G05] · [Medium · 5.60/10](owasp.md#issue-008)

**Before** Candy can raise an already invalid level and eventually turn 255 into zero.

**After** Levels at or above 100 cannot be raised with candy.

#### Developer mistake

The code checked equality with the limit instead of checking the entire upper range.

[item_effects.asm L1636](../engine/items/item_effects.asm#L1636)

| Local | Archive | Red/Blue | TCRF | Bulbapedia | Serebii | Smogon | Glitch City | Static Yellow |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| No | No | No | No | [Yes][G05] | No | No | No | No |

### 009 · Invalid moves during party healing

**Changed** · [CWE-129], [CWE-670] · [H49] · [Low · 3.60/10](owasp.md#issue-009)

**Before** An invalid move can fetch unrelated PP data. Skipping a slot can also leave later moves untreated.

**After** Healing skips invalid or empty slots and still restores later valid moves, including PP Ups. PP items ignore damaged slots and the maximum PP lookup returns zero.

#### Developer mistake

The base PP, bonus and display paths all trusted the move ID. The healing loop advanced its record pointer only for valid entries.

[heal_party.asm L34](../engine/events/heal_party.asm#L34) · [add_mon.asm L261](../engine/pokemon/add_mon.asm#L261) · [item_effects.asm L3001](../engine/items/item_effects.asm#L3001)

| Local | Archive | Red/Blue | TCRF | Bulbapedia | Serebii | Smogon | Glitch City | Static Yellow |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| No | No | [Yes][H49] | No | No | No | No | No | No |

### 010 · Oak’s missing Poké Balls

**Changed** · [CWE-252] · [W09] · [High · 5.25/10](owasp.md#issue-010)

**Before** After the optional Route 22 battle Oak can announce five Poké Balls even when the bag is full. The player loses the offer.

**After** A failed gift leaves the event unset. Make space and return while eligible to receive the balls once.

#### Developer mistake

The script set the event before calling GiveItem and ignored its failure result.

[OaksLab.asm L883](../scripts/OaksLab.asm#L883)

| Local | Archive | Red/Blue | TCRF | Bulbapedia | Serebii | Smogon | Glitch City | Static Yellow |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| No | No | No | No | [Yes][W09] | No | No | No | No |

### 011 · Oak refuses the parcel

**Changed** · [CWE-697] · [W28], [GC01], [SY011] · [High · 7.90/10](owasp.md#issue-011)

**Before** Two owned species before receiving the Pokédex can make Oak offer a rating instead of accepting the parcel.

**After** The handoff remains available until the Pokédex event is set. Normal Yellow play rarely reaches this state.

#### Developer mistake

The script inferred story progression from the number of owned species.

[OaksLab.asm L824](../scripts/OaksLab.asm#L824)

| Local | Archive | Red/Blue | TCRF | Bulbapedia | Serebii | Smogon | Glitch City | Static Yellow |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| No | No | No | No | [Yes][W28] | No | No | [Yes][GC01] | [Yes][SY011] |

### 012 · Friendship from ineffective items

**Changed** · [CWE-670], [CWE-672] · [G16], [T65], [GC01] · [High · 6.90/10](owasp.md#issue-012)

**Before** Repeated unsuccessful medicine, vitamin or capped stat-item uses can raise Pikachu’s friendship.

**After** Only eligible treatments and actual stat stage increases award friendship. The battle item still follows its usual consumption rules.

#### Developer mistake

The friendship call could run regardless of the treatment result or use the menu cursor instead of the recipient.

[item_effects.asm L2011](../engine/items/item_effects.asm#L2011)

| Local | Archive | Red/Blue | TCRF | Bulbapedia | Serebii | Smogon | Glitch City | Static Yellow |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| No | No | No | [Yes][T65] | [Yes][G16] | No | No | [Yes][GC01] | No |

### 013 · Town Map repeats the current location

**Changed** · [CWE-665], [CWE-125] · [G23] · [Medium · 3.50/10](owasp.md#issue-013)

**Before** From Route 1 the first Up can appear to do nothing. The Power Plant has the same problem with Down.

**After** The cursor starts at the displayed map’s list index. Unlisted maps retain the Pallet fallback.

#### Developer mistake

The first drawing used the current map but the first input used index zero.

[town_map.asm L29](../engine/items/town_map.asm#L29)

| Local | Archive | Red/Blue | TCRF | Bulbapedia | Serebii | Smogon | Glitch City | Static Yellow |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| No | No | No | No | [Yes][G23] | No | No | No | No |

### 014 · Cycling Road without a bicycle

**Changed** · [CWE-841] · [W03], [GC01], [GC12], [SY014] · [High · 6.35/10](owasp.md#issue-014)

**Before** Holding Left can carry the player past the guard from the lane beside the counter.

**After** The guard controls direction input through the warning and the forced step back.

#### Developer mistake

Only the longer route through the upward walking script locked direction input.

[Route16Gate1F.asm L22](../scripts/Route16Gate1F.asm#L22)

| Local | Archive | Red/Blue | TCRF | Bulbapedia | Serebii | Smogon | Glitch City | Static Yellow |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| No | No | No | No | [Yes][W03] | No | No | [Yes][GC12] | [Yes][SY014] |

### 015 · Ten coins under a slot machine

**Changed** · [CWE-684] · [W04] · [Medium · 4.80/10](owasp.md#issue-015)

**Before** Examining the hidden coins starts a machine instead.

**After** The ten coins are on the floor at (12, 16). Their original collection flag is preserved.

#### Developer mistake

A higher-priority machine event and a pickup shared (12, 15).

[hidden_events.asm L529](../data/events/hidden_events.asm#L529) · [hidden_coins.asm L19](../data/events/hidden_coins.asm#L19)

| Local | Archive | Red/Blue | TCRF | Bulbapedia | Serebii | Smogon | Glitch City | Static Yellow |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| No | No | No | No | [Yes][W04] | No | No | No | No |

### 016 · Unreachable Safari gate Nugget

**Changed** · [CWE-129] · [W40], [SY016] · [Medium · 4.50/10](owasp.md#issue-016)

**Before** Itemfinder can signal treasure the player cannot reach.

**After** The event and detector agree on the floor at (4, 1). The pickup retains its collection flag.

#### Developer mistake

The original X coordinate of 10 was outside the gate’s eight columns.

[hidden_events.asm L543](../data/events/hidden_events.asm#L543) · [hidden_item_coords.asm L61](../data/events/hidden_item_coords.asm#L61)

| Local | Archive | Red/Blue | TCRF | Bulbapedia | Serebii | Smogon | Glitch City | Static Yellow |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| No | No | No | No | [Yes][W40] | No | No | No | [Yes][SY016] |

### 017 · Repel expires after Continue

**Changed** · [CWE-665] · [W11] · [Medium · 5.10/10](owasp.md#issue-017)

**Before** Reloading loses unused protection.

**After** The remaining count survives a full save and load in a previously unused byte. New games clear it.

#### Developer mistake

The counter lived outside the saved range.

[wram.asm L1959](../ram/wram.asm#L1959)

| Local | Archive | Red/Blue | TCRF | Bulbapedia | Serebii | Smogon | Glitch City | Static Yellow |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| No | No | No | No | [Yes][W11] | No | No | No | No |

### 018 · Turning spends Repel

**Changed** · [CWE-682] · [W12] · [Medium · 4.50/10](owasp.md#issue-018)

**Before** A change of facing uses up protection without moving a tile.

**After** Turning can still check for encounters while leaving the counter intact.

#### Developer mistake

Turning and stepping both called the encounter routine, which decremented the counter unconditionally.

[wild_encounters.asm L19](../engine/battle/wild_encounters.asm#L19)

| Local | Archive | Red/Blue | TCRF | Bulbapedia | Serebii | Smogon | Glitch City | Static Yellow |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| No | No | No | No | [Yes][W12] | No | No | No | No |

### 019 · Cut terrain and collision disagree

**Changed** · [CWE-459] · [W08], [H33], [GC01] · [Low · 4.30/10](owasp.md#issue-019)

**Before** After crossing a connected border, a cut patch can look clear while grass encounters return, or a tree can block a clear-looking path.

**After** The next connected map redraws the reloaded blocks after Cut. A full Route 14 replay is still useful.

#### Developer mistake

Reloading rebuilt collision data without refreshing the visible portion of the previous map.

[cut.asm L253](../engine/overworld/cut.asm#L253) · [overworld.asm L666](../home/overworld.asm#L666)

| Local | Archive | Red/Blue | TCRF | Bulbapedia | Serebii | Smogon | Glitch City | Static Yellow |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| No | No | [Yes][H33] | No | [Yes][W08] | No | No | [Yes][GC01] | No |

### 020 · Walking NPCs slide while the map scrolls

**Changed** · [CWE-670] · [W33], [GC15] · [Medium · 3.10/10](owasp.md#issue-020)

**Before** NPC positions can advance while their walking images stay on one frame.

**After** Active NPCs refresh their frame during player movement.

#### Developer mistake

The early exit for scrolling also bypassed the sprite image update.

[movement.asm L525](../engine/overworld/movement.asm#L525)

| Local | Archive | Red/Blue | TCRF | Bulbapedia | Serebii | Smogon | Glitch City | Static Yellow |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| No | No | No | No | [Yes][W33] | No | No | [Yes][GC15] | No |

### 021 · Pallet Town walkers obstruct Oak

**Changed** · [CWE-684] · [W37], [W42], [GC01], [GC01i] · [Medium · 4.25/10](owasp.md#issue-021)

**Before** A wandering resident can block the lab door or overlap the escort.

**After** The girl walks vertically and the fisher horizontally, keeping their routes clear of the escort and doorway.

#### Developer mistake

Unrestricted roaming overlapped a fixed scripted path that ignores normal collisions.

[PalletTown.asm L22](../data/maps/objects/PalletTown.asm#L22)

| Local | Archive | Red/Blue | TCRF | Bulbapedia | Serebii | Smogon | Glitch City | Static Yellow |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| No | No | No | No | [Yes][W37] | No | No | [Yes][GC01i] | No |

### 022 · Pewter guide disappears at a dead end

**Changed** · [CWE-684] · [W39] · [Low · 3.45/10](owasp.md#issue-022)

**Before** The guide walks straight toward a blocked path and disappears there.

**After** After four steps east he turns south and leaves the screen before hiding.

#### Developer mistake

The exit list specified only eastward steps and ended at the obstruction.

[PewterCity.asm L162](../scripts/PewterCity.asm#L162)

| Local | Archive | Red/Blue | TCRF | Bulbapedia | Serebii | Smogon | Glitch City | Static Yellow |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| No | No | No | No | [Yes][W39] | No | No | No | No |

### 023 · Delayed Pikachu after the Tower heal

**Changed** · [CWE-665], [CWE-696] · [W49], [GC01], [GC01d] · [Low · 2.75/10](owasp.md#issue-023)

**Before** A quick first step after revival can leave Pikachu behind or overlapping the player.

**After** The healing script refreshes starter eligibility and places a revived follower behind the player before releasing movement.

#### Developer mistake

Eligibility was sampled before the map script healed the party. The first command could arrive before the next refresh.

[PokemonTower5F.asm L34](../scripts/PokemonTower5F.asm#L34)

| Local | Archive | Red/Blue | TCRF | Bulbapedia | Serebii | Smogon | Glitch City | Static Yellow |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| No | No | No | No | [Yes][W49] | No | No | [Yes][GC01d] | No |

### 024 · Forest Lass floats above grass

**Changed** · [CWE-682] · [W51] · [Medium · 3.80/10](owasp.md#issue-024)

**Before** A stationary trainer appears on top of tall grass instead of partly behind it.

**After** NPCs use the bottom-left grass sample. The Lass still has zero sight range and can be challenged by talking.

#### Developer mistake

The old priority test sampled the decorated top-right subtile while encounters sampled the bottom left.

[movement.asm L521](../engine/overworld/movement.asm#L521)

| Local | Archive | Red/Blue | TCRF | Bulbapedia | Serebii | Smogon | Glitch City | Static Yellow |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| No | No | No | No | [Yes][W51] | No | No | No | No |

### 025 · Sprites disappear during repeated lab exits

**Not reproduced** · [W34], [GC01], [GC56] · [Provisional · Low · 2.75/10](owasp.md#issue-025)

**Before** The report describes missing people and ball graphics after repeated attempts to leave during starter selection.

**Replay result** A PyBoy replay followed Oak into the lab from a new game. After the first warning, the player tried to leave 256 times per build and returned to (5, 5) each time. The 16×16 regions showing the player, Oak and the Poké Ball matched the first return in all 768 comparisons.

#### Developer mistake

[Glitch City][GC56] attributes the Red and Blue case to an eleventh sprite overflowing the sprite buffer into the tilemap. Yellow has a different lab layout with one ball. The replay sampled each return and cannot exclude a transient frame.

| Local | Archive | Red/Blue | TCRF | Bulbapedia | Serebii | Smogon | Glitch City | Static Yellow |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| No | No | No | No | [Yes][W34] | No | No | [Yes][GC56] | No |

### 027 · Double resistance becomes a miss

**Changed** · [CWE-682] · [B01], [GC01], [SY027] · [Low · 3.35/10](owasp.md#issue-027)

**Before** A weak attack against two resisting types can display a miss even when it hits.

**After** A resisted hit deals at least one HP. True immunities still produce no damage in either type order.

#### Developer mistake

Integer division rounded the result to zero and the engine treated every zero as immunity.

[core.asm L5877](../engine/battle/core.asm#L5877)

| Local | Archive | Red/Blue | TCRF | Bulbapedia | Serebii | Smogon | Glitch City | Static Yellow |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| No | No | No | No | [Yes][B01] | No | No | [Yes][GC01] | [Yes][SY027] |

### 028 · Sleep never counts down after trapping

**Changed** · [CWE-670] · [B35], [GC01] · [Medium · 5.00/10](owasp.md#issue-028)

**Before** A combatant put to sleep as binding ends can keep skipping turns until cured.

**After** Both sides still advance the sleep counter while a stale no-move selection is present.

#### Developer mistake

The no-move sentinel bypassed the sleep handler left responsible for waking the combatant.

[core.asm L3418](../engine/battle/core.asm#L3418) · [core.asm L6212](../engine/battle/core.asm#L6212)

| Local | Archive | Red/Blue | TCRF | Bulbapedia | Serebii | Smogon | Glitch City | Static Yellow |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| No | No | No | No | [Yes][B35] | No | No | [Yes][GC01] | No |

### 029 · Silence after beating the Champion

**Changed** · [CWE-684] · [B47], [GC01] · [Low · 2.70/10](owasp.md#issue-029)

**Before** An evolution can leave the victory scene silent until Oak appears.

**After** The Champion’s victory theme resumes after evolution. Other trainers keep their ordinary music path.

#### Developer mistake

Evolution stopped the theme while the final battle suppressed automatic map music.

[end_of_battle.asm L48](../engine/battle/end_of_battle.asm#L48)

| Local | Archive | Red/Blue | TCRF | Bulbapedia | Serebii | Smogon | Glitch City | Static Yellow |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| No | No | No | No | [Yes][B47] | No | No | [Yes][GC01] | No |

### 030 · Residual damage after fainting

**Changed** · [CWE-841] · [B54] · [Low · 2.60/10](owasp.md#issue-030)

**Before** An attacker that faints from recoil or confusion can still receive a poison or burn message and animation.

**After** Residual effects stop at zero HP, including Leech Seed after a lethal poison or burn tick.

#### Developer mistake

The turn checked the defender’s survival before applying effects to the attacker but omitted the attacker’s HP check.

[core.asm L517](../engine/battle/core.asm#L517)

| Local | Archive | Red/Blue | TCRF | Bulbapedia | Serebii | Smogon | Glitch City | Static Yellow |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| No | No | No | No | [Yes][B54] | No | No | No | No |

### 031 · Disable builds Rage without damage

**Changed** · [CWE-670] · [M] · [Low · 4.30/10](owasp.md#issue-031)

**Before** A missed Disable can raise the target’s Attack.

**After** Rage requires a successful damaging hit.

#### Developer mistake

The Rage handler ran before Disable’s accuracy check despite the move having inflicted no damage.

[core.asm L5543](../engine/battle/core.asm#L5543)

| Local | Archive | Red/Blue | TCRF | Bulbapedia | Serebii | Smogon | Glitch City | Static Yellow |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| No | No | No | No | No | No | [Yes][M] | No | No |

### 032 · Ball-specific capture bias

**Protected** · [CWE-330] · [B04] · [Medium · 5.40/10](owasp.md#issue-032)

**Before** Repeated draws from the original generator can distort the odds for balls that reject high rolls.

**After** The branch uses a different generator. Sampling 262,144 accepted rolls per cap (255, 200 and 150) showed no comparable large bias. Full capture rates were not measured.

#### Developer mistake

The rejection loop depended on draws from a correlated generator.

| Local | Archive | Red/Blue | TCRF | Bulbapedia | Serebii | Smogon | Glitch City | Static Yellow |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| No | No | No | No | [Yes][B04] | No | No | No | No |

### 033 · Link animations disagree

**Base** · [B52] · [Comparison · Low · 3.05/10](owasp.md#issue-033)

**Before** With different animation preferences the two players can see different effects such as Acid Armor’s disappearance.

**In Yellow** Yellow enables animations at link battle entry for both peers. No change was needed.

#### Developer mistake

The reported condition depends on separate preferences remaining active. Yellow clears the local disable bit.

| Local | Archive | Red/Blue | TCRF | Bulbapedia | Serebii | Smogon | Glitch City | Static Yellow |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| No | No | No | No | [Yes][B52] | No | No | No | No |

### 258 · Poké Flute counts empty party slots

**Changed** · [CWE-129], [CWE-684] · `de53a13b` · [Low · 3.00/10](owasp.md#issue-258)

**Before** Sleep bits left in an unused slot can trigger a wake-up message. Conversely, sleep recorded only on the active player Pokémon can be cleared without recording a wake-up.

**After** The flute checks occupied party slots and both active battlers. Wild battles skip the opposing party. Empty or oversized parties are skipped.

#### Developer mistake

[WakeUpEntireParty](../engine/items/item_effects.asm#L2170) always scanned six records. The separate active status checks only counted sleep on the enemy side. Each occupied record and active battler now uses the same sleep check.

### 270 · Reloading postpones poison damage

**Changed** · [CWE-665] · [GC48] · [Low · 3.75/10](owasp.md#issue-270)

**Before** The wiki reports that reloading every three steps avoids poison damage in Red and Blue and asks whether Yellow behaves the same way.

**After** The [save routine](../engine/menus/save.asm#L283) stores the inverted walking counter in a spare byte. [Map entry](../engine/overworld/clear_variables.asm#L7) consumes that value once after Continue. The original $FF value restores zero. Ordinary map changes still reset the counter.

#### Developer mistake

The game discarded partial progress toward the [fourth-step poison check](../engine/events/poison.asm#L17) on every reload. The counter also times Pikachu’s walking happiness check. With a save and reload every three steps, a poisoned Pokémon starting at 10 HP now has 7 HP after 12 steps. The test exercises SRAM writes and reads without going through the menus.

| Local | Archive | Red/Blue | TCRF | Bulbapedia | Serebii | Smogon | Glitch City | Static Yellow |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| — | — | — | — | — | — | — | [Yes][GC48] | — |

### Further leads on storage and inventory

- **Party and storage** · [Box data shift][GC39], [party scrolling][GC47], [participants][GC46], [Pay Day][GC43]. Distinguish shifted stats in oversized boxes from out-of-range party animation and battle participation. The increased payout uses the participation flags, unlike the missing payout when a substitute breaks ([100](#100--breaking-a-substitute-cancels-move-effects)).
- **Inventory** · [Duplicate stacks][GC36], [Safari Ball debits][GC58], [Celadon coordinates][GC09]. Check whether invalid quantities, an unexpected Safari trainer or an already expanded list is required. The Safari report also describes loss of the first item before underflow.

## Pikachu and the adventure

### 034 · Options change on entry

**Protected** · [CWE-665] · [Y22], [P23], [SY034], [C95] · [Low · 3.95/10](owasp.md#issue-034)

**Before** Pressing Left or Right as the Options menu opens can change every setting at once.

**After** The menu begins with no pending directional press.

#### Developer mistake

The initializer reused input from the previous screen.

[options.asm L13](../engine/menus/options.asm#L13)

| Local | Archive | Red/Blue | TCRF | Bulbapedia | Serebii | Smogon | Glitch City | Static Yellow |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| [Yes][P23] | [Yes][Y22] | No | No | No | No | No | No | [Yes][SY034] |

### 035 · Oak’s first battle reads beyond the party

**Protected** · [CWE-125] · [Y37], [P38], [T6], [D19], [SY035] · [Medium · 3.50/10](owasp.md#issue-035)

**Before** When Oak catches Pikachu, the player has an empty party. Data from the rival’s name can affect which battle transition plays.

**After** The scan stops at the party count and uses a fallback for an empty or fainted team.

#### Developer mistake

The loop assumed a living lead existed.

[battle_transitions.asm L102](../engine/battle/battle_transitions.asm#L102)

| Local | Archive | Red/Blue | TCRF | Bulbapedia | Serebii | Smogon | Glitch City | Static Yellow |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| [Yes][P38] | [Yes][Y37] | No | [Yes][T6] | No | No | No | No | [Yes][SY035] |

### 036 · Pikachu walks off the command queue

**Protected** · [CWE-787], [CWE-125] · [Y55], [P56], [T76], [T92], [W27], [L], [GC01], [GC02], [D18], [SY036] · [High · 6.65/10](owasp.md#issue-036)

**Before** Leaving the follower behind can corrupt nearby state such as play time or friendship and destabilize the game.

**After** The 16-command queue stops accepting entries when full and validates each read and shift.

#### Developer mistake

The writer kept advancing the last index even after the allocated commands ran out.

[pikachu_follow.asm L1175](../engine/pikachu/pikachu_follow.asm#L1175)

| Local | Archive | Red/Blue | TCRF | Bulbapedia | Serebii | Smogon | Glitch City | Static Yellow |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| [Yes][P56] | [Yes][Y55] | No | [Yes][T76] | [Yes][W27] | No | No | [Yes][L] | [Yes][SY036] |

### 037 · Pikachu presses Victory Road switches

**Base** · [T27], [GC01] · [Comparison · High · 5.40/10](owasp.md#issue-037)

**Before** Early Japanese releases can count the follower as a boulder and lower a barrier.

**In Yellow** International Yellow excludes Pikachu from those switch checks.

#### Developer mistake

A sprite occupancy check accepted a follower where a boulder was required.

| Local | Archive | Red/Blue | TCRF | Bulbapedia | Serebii | Smogon | Glitch City | Static Yellow |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| No | No | No | [Yes][T27] | No | No | No | [Yes][GC01] | No |

### 038 · Bulbasaur offered for an absent starter

**Protected** · [CWE-697] · [T33] · [High · 5.85/10](owasp.md#issue-038)

**Before** A saved friendship score can qualify the player for the gift without the required companion present.

**After** Melanie checks for a conscious starter and at least 147 friendship.

#### Developer mistake

The score alone was used as proof that the eligible Pokémon was present.

| Local | Archive | Red/Blue | TCRF | Bulbapedia | Serebii | Smogon | Glitch City | Static Yellow |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| No | No | No | [Yes][T33] | No | No | No | No | No |

### 039 · Several Pikachu qualify as the starter

**Protected** · [CWE-287] · [T39] · [Low · 4.20/10](owasp.md#issue-039)

**Before** Lookalikes can receive starter treatment, affecting walking and item reactions.

**After** The branch records the starter’s DVs and consistently picks the first matching slot. Legacy saves use the trainer ID and [full trainer name](#272--starter-check-ignores-the-end-of-the-trainer-name). Identical clones still match.

#### Developer mistake

Original trainer information alone could identify more than one Pokémon.

| Local | Archive | Red/Blue | TCRF | Bulbapedia | Serebii | Smogon | Glitch City | Static Yellow |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| No | No | No | [Yes][T39] | No | No | No | No | No |

### 040 · Sleeping Pikachu left in Pewter

**Protected** · [CWE-459] · [T51] · [Low · 4.15/10](owasp.md#issue-040)

**Before** The sleeping companion can disappear or leave a stale follower state after the party changes.

**After** The Pokémon Center clears the sleep and spawn state when the starter is absent.

#### Developer mistake

The event assumed the sleeping party member would remain available.

| Local | Archive | Red/Blue | TCRF | Bulbapedia | Serebii | Smogon | Glitch City | Static Yellow |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| No | No | No | [Yes][T51] | No | No | No | No | No |

### 041 · A dancing Pikachu freezes after a jump

**Protected** · [CWE-697] · [T59], [W50] · [Low · 2.80/10](owasp.md#issue-041)

**Before** An interrupted animation stalls until its counter wraps.

**After** The walking animation proceeds once the frame threshold has been reached or passed.

#### Developer mistake

An equality check missed overshot frames.

| Local | Archive | Red/Blue | TCRF | Bulbapedia | Serebii | Smogon | Glitch City | Static Yellow |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| No | No | No | [Yes][T59] | [Yes][W50] | No | No | No | No |

### 042 · First rival battle shows the wrong entry

**Protected** · [CWE-684] · [T68], [B60] · [Medium · 3.80/10](owasp.md#issue-042)

**Before** Pikachu slides into battle before it has left the Poké Ball in the story.

**After** The laboratory battle uses the ball entrance.

#### Developer mistake

The follower entrance ignored the laboratory context.

| Local | Archive | Red/Blue | TCRF | Bulbapedia | Serebii | Smogon | Glitch City | Static Yellow |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| No | No | No | [Yes][T68] | [Yes][B60] | No | No | No | No |

<a name="043--link-partners-see-different-pikachu-entrances"></a>
<a name="044--link-partners-hear-different-pikachu-cries"></a>

### 043 · Link partners see and hear different Pikachu entrances

**Protected** · [CWE-684] · [T72], [B61], [B48] · [043 · Low · 3.05/10](owasp.md#issue-043)

**Before** The owner can see the starter walk in and hear a voice clip while the other player sees a Poké Ball and hears a regular cry ([044 · Low · 3.05/10](owasp.md#issue-044)).

**After** Both sides use the ball entrance and regular cry. Paired audio remains unverified.

#### Developer mistake

Only the owner knows which Pikachu is the starter. The [entrance routine](../engine/battle/core.asm#L1938) used that local information to select both the animation and the cry. It now checks for a link battle first.

| Local | Archive | Red/Blue | TCRF | Bulbapedia | Serebii | Smogon | Glitch City | Static Yellow |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| No | No | No | [Yes][T72] | [Yes][B61] | No | No | No | No |

### 045 · Pikachu lights up Rock Tunnel

**Protected** · [CWE-684] · [T109] · [Medium · 4.50/10](owasp.md#issue-045)

**Before** An electric reaction can temporarily reveal the unlit map.

**After** The animation keeps its timing and leaves the darkness palette alone.

#### Developer mistake

The effect restored a normal palette without checking darkness.

| Local | Archive | Red/Blue | TCRF | Bulbapedia | Serebii | Smogon | Glitch City | Static Yellow |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| No | No | No | [Yes][T109] | No | No | No | No | No |

### 046 · Orange portrait box in darkness

**Protected** · [CWE-684] · [T112] · [Low · 3.05/10](owasp.md#issue-046)

**Before** Viewing Pikachu can leave a colored rectangle in Rock Tunnel.

**After** The portrait respects the dark palette. Hardware color verification is pending.

#### Developer mistake

The portrait loader assumed normal lighting.

| Local | Archive | Red/Blue | TCRF | Bulbapedia | Serebii | Smogon | Glitch City | Static Yellow |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| No | No | No | [Yes][T112] | No | No | No | No | No |

### 047 · Water graphics damage Pikachu’s image

**Base** · [T116] · [Comparison · Low · 2.90/10](owasp.md#issue-047)

**Before** The earlier tile transfer can corrupt the picture on water.

**In Yellow** The local TCRF notes describe the international release as corrected.

#### Developer mistake

The report concerns conflicting video memory use in an earlier build.

| Local | Archive | Red/Blue | TCRF | Bulbapedia | Serebii | Smogon | Glitch City | Static Yellow |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| No | No | No | [Yes][T116] | No | No | No | No | No |

### 048 · Vaporeon misses a same-level move

**Protected** · [CWE-670] · [T119], [SY048] · [High · 6.20/10](owasp.md#issue-048)

**Before** Only the first of several moves learned at the same level is offered.

**After** The learner continues through every matching entry.

#### Developer mistake

The scan stopped after one match.

| Local | Archive | Red/Blue | TCRF | Bulbapedia | Serebii | Smogon | Glitch City | Static Yellow |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| No | No | No | [Yes][T119] | No | No | No | No | [Yes][SY048] |

### 049 · Vermilion Gym’s second switch

**Protected** · [CWE-129], [CWE-571] · [T1], [D24], [SY049] · [High · 5.35/10](owasp.md#issue-049)

**Before** A first switch along the edge can send the second switch to an unrelated location or leave it unreachable.

**After** The selector returns one of the three valid neighbors for all 256 rolls.

#### Developer mistake

The chosen index went to the wrong register. A later attempted fix also reused a carry result incorrectly.

| Local | Archive | Red/Blue | TCRF | Bulbapedia | Serebii | Smogon | Glitch City | Static Yellow |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| No | No | No | [Yes][T1] | No | No | No | No | [Yes][SY049] |

### 050 · Predictable Red and Blue locks

**Base** · [T206], [H29] · [Comparison · Low · 4.25/10](owasp.md#issue-050)

**Before** The earlier algorithm makes particular switch locations disproportionately likely.

**In Yellow** Yellow uses a revised picker. Its separate three-neighbor error is covered above.

#### Developer mistake

The earlier mapping constrained the random choice before the second lock was placed.

| Local | Archive | Red/Blue | TCRF | Bulbapedia | Serebii | Smogon | Glitch City | Static Yellow |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| No | No | [Yes][H29] | [Yes][T206] | No | No | No | No | No |

### 051 · Safari timeout outside the park

**Protected** · [CWE-457], [CWE-459] · [T124], [H63], [W07], [W38], [GC01], [GC06], [GC60], [D25] · [High · 6.85/10](owasp.md#issue-051)

**Before** After a save, reset or blackout the timer can continue outside and cause a wrong warp or repeated spin.

**After** The gate reconstructs the visit from the saved event and clears both counter bytes on exit.

#### Developer mistake

Transient script state and the persisted visit flag could disagree.

| Local | Archive | Red/Blue | TCRF | Bulbapedia | Serebii | Smogon | Glitch City | Static Yellow |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| No | No | [Yes][H63] | [Yes][T124] | [Yes][W07] | No | No | [Yes][GC06] | No |

<a name="026--a-cave-trainer-can-be-challenged-repeatedly"></a>

### 052 · Trainer Fly and unexpected encounters

**Protected** · [CWE-841] · [T154], [H66], [B20], [B26], [F], [GC01], [GC02], [GC26], [GC40], [GC57], [GC69], [SY052] · [052 · High · 6.70/10](owasp.md#issue-052)

**Before** Leaving a map while a trainer approaches can trigger an unrelated battle on return, including the documented Mew encounter. Losing a wild battle during trainer detection can also leave a cave trainer available for repeated challenges ([026 · Medium · 5.30/10](owasp.md#issue-026)).

**After** Entering a map cancels the pending challenge in both cases. The [blackout test](../tests/review.py#L761) checks cancellation without replaying the full cave sequence.

#### Developer mistake

The trainer script survived a map change and could resume with unrelated battle data. [Map entry](../engine/overworld/clear_variables.asm#L30) now signals cancellation and clears the encounter flag.

| Local | Archive | Red/Blue | TCRF | Bulbapedia | Serebii | Smogon | Glitch City | Static Yellow |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| No | No | [Yes][H66] | [Yes][T154] | [Yes][B20] | [Yes][F] | No | [Yes][GC40] | [Yes][SY052] |

### 053 · Safari admission blocks completion

**Base** · [T176] · [Comparison · Critical · 8.40/10](owasp.md#issue-053)

**Before** A player without enough money can be unable to reach required items.

**In Yellow** Yellow provides a way to enter when short of funds.

#### Developer mistake

The old gate had no fallback for an essential area.

| Local | Archive | Red/Blue | TCRF | Bulbapedia | Serebii | Smogon | Glitch City | Static Yellow |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| No | No | No | [Yes][T176] | No | No | No | No | No |

### 054 · Man on the roof

**Base** · [T186], [H42], [GC01] · [Comparison · Low · 2.60/10](owasp.md#issue-054)

**Before** Opening a dialog as an NPC loads can leave the sprite facing down in the wrong place, often the top-left corner.

**In Yellow** Yellow hides the sprite until its position is ready.

#### Developer mistake

The dialog interrupted setup before both coordinates and facing were initialized.

| Local | Archive | Red/Blue | TCRF | Bulbapedia | Serebii | Smogon | Glitch City | Static Yellow |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| No | No | [Yes][H42] | [Yes][T186] | No | No | No | [Yes][GC01] | No |

### 055 · Escape Rope in the Fan Club

**Base** · [T196], [W17] · [Comparison · Medium · 3.90/10](owasp.md#issue-055)

**Before** An Escape Rope can take the player out of the Vermilion Fan Club as if it were a cave.

**In Yellow** Yellow prevents the indoor escape.

#### Developer mistake

The earlier map was eligible for a dungeon exit.

| Local | Archive | Red/Blue | TCRF | Bulbapedia | Serebii | Smogon | Glitch City | Static Yellow |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| No | No | No | [Yes][T196] | [Yes][W17] | No | No | No | No |

### 056 · Invisible computer and bench

**Base** · [T200], [H34], [W19], [GC01] · [Comparison · Medium · 3.85/10](owasp.md#issue-056)

**Before** A wall or empty tile can respond as a PC or bench.

**In Yellow** Yellow omits the stray interactions in the reported interiors.

#### Developer mistake

Interaction entries remained after the visible furnishings changed.

| Local | Archive | Red/Blue | TCRF | Bulbapedia | Serebii | Smogon | Glitch City | Static Yellow |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| No | No | [Yes][H34] | [Yes][T200] | [Yes][W19] | No | No | [Yes][GC01] | No |

### 057 · Poison escapes the Cable Club

**Base** · [T228], [W02], [GC01], [GC06] · [Comparison · Medium · 4.80/10](owasp.md#issue-057)

**Before** A poison blackout can remove a player from an active link room.

**In Yellow** Yellow suppresses overworld poison processing there. [Glitch City][GC06] describes a separate escape via the Safari timer (051). The poison check alone does not cover that route.

#### Developer mistake

The poison step handler allowed a map transition during a link session.

| Local | Archive | Red/Blue | TCRF | Bulbapedia | Serebii | Smogon | Glitch City | Static Yellow |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| No | No | No | [Yes][T228] | [Yes][W02] | No | No | [Yes][GC06] | No |

### 058 · Vending machine sells an unaffordable drink

**Protected** · [CWE-682] · [T235], [W14], [GC01], [GC68] · [High · 5.50/10](owasp.md#issue-058)

**Before** The player can buy a more expensive drink than the balance allows.

**After** Every drink requires its own price, including the exact-price boundary.

#### Developer mistake

The affordability check used a different price from the selected product.

| Local | Archive | Red/Blue | TCRF | Bulbapedia | Serebii | Smogon | Glitch City | Static Yellow |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| No | No | No | [Yes][T235] | [Yes][W14] | No | No | [Yes][GC68] | No |

### 059 · Gym statues behave as water

**Base** · [T239], [H67], [W22], [GC01], [GC02], [GC30] · [Comparison · Medium · 4.45/10](owasp.md#issue-059)

**Before** Fishing or Surf can work at a statue.

**In Yellow** Yellow excludes the affected Gym and Dojo tiles.

#### Developer mistake

A tile ID was interpreted as water without sufficient tileset context.

| Local | Archive | Red/Blue | TCRF | Bulbapedia | Serebii | Smogon | Glitch City | Static Yellow |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| No | No | [Yes][H67] | [Yes][T239] | [Yes][W22] | No | No | [Yes][GC01] | No |

### 060 · New Game inherits Cycling Road

**Protected** · [CWE-459] · [T248], [H61], [W06], [GC01], [GC27] · [High · 5.65/10](owasp.md#issue-060)

**Before** Starting over from a cycling save can disable Bicycle or Surf use.

**After** New Game clears the previous ride restriction while retaining the debug setting.

#### Developer mistake

Persistent status bits survived the transition to a new game.

| Local | Archive | Red/Blue | TCRF | Bulbapedia | Serebii | Smogon | Glitch City | Static Yellow |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| No | No | [Yes][H61] | [Yes][T248] | [Yes][W06] | No | No | [Yes][GC27] | No |

### 061 · Lift Key lands out of reach

**Base** · [T251], [H88], [W44], [GC01] · [Comparison · High · 6.55/10](owasp.md#issue-061)

**Before** The key can appear in an unsuitable spot after approaching the Grunt from a different direction.

**In Yellow** Yellow places it where the player can collect it.

#### Developer mistake

The original drop did not account for the parties’ relative positions.

| Local | Archive | Red/Blue | TCRF | Bulbapedia | Serebii | Smogon | Glitch City | Static Yellow |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| No | No | [Yes][H88] | [Yes][T251] | [Yes][W44] | No | No | [Yes][GC01] | No |

### 062 · Silph Scope drops under the player

**Protected** · [CWE-664] · [T251] · [Medium · 4.85/10](owasp.md#issue-062)

**Before** If the player faces Giovanni from the north, the Scope appears under the player at (25, 2).

**After** The item appears on Giovanni’s vacated square at (25, 3).

#### Developer mistake

The script used a fixed drop square independent of the approach.

| Local | Archive | Red/Blue | TCRF | Bulbapedia | Serebii | Smogon | Glitch City | Static Yellow |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| No | No | No | [Yes][T251] | No | No | No | No | No |

### 063 · Silph elevator misses a door tile

**Base** · [T258], [H89], [GC01] · [Comparison · Medium · 4.65/10](owasp.md#issue-063)

**Before** An exit from floor 11 can fail to trigger correctly.

**In Yellow** Yellow handles both doorway tiles.

#### Developer mistake

The interior warp list omitted part of the entrance.

| Local | Archive | Red/Blue | TCRF | Bulbapedia | Serebii | Smogon | Glitch City | Static Yellow |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| No | No | [Yes][H89] | [Yes][T258] | No | No | No | [Yes][GC01] | No |

### 064 · Surf moves in the wrong direction after loading

**Protected** · [CWE-697] · [T267], [W13], [GC01], [GC02], [GC30], [GC65] · [Medium · 5.05/10](owasp.md#issue-064)

**Before** The player can enter land or overlap an object after checking water in a different direction.

**After** The first Surf step uses the same facing as the water test.

#### Developer mistake

The check and the movement read different direction fields.

| Local | Archive | Red/Blue | TCRF | Bulbapedia | Serebii | Smogon | Glitch City | Static Yellow |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| No | No | No | [Yes][T267] | [Yes][W13] | No | No | [Yes][GC65] | No |

### 065 · Mansion Burglar seals an exit

**Protected** · [CWE-684] · [T272], [GC01] · [High · 5.40/10](owasp.md#issue-065)

**Before** A trainer can obstruct a narrow escape route.

**After** The Burglar stays clear of the exit.

#### Developer mistake

A roaming or approach path intersected the only usable passage.

| Local | Archive | Red/Blue | TCRF | Bulbapedia | Serebii | Smogon | Glitch City | Static Yellow |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| No | No | No | [Yes][T272] | No | No | No | [Yes][GC01] | No |

### 066 · Cerulean officer blocks progress with a full bag

**Protected** · [CWE-670] · [T272] · [High · 6.50/10](owasp.md#issue-066)

**Before** Failing to receive TM28 can keep the officer in the way.

**After** The officer moves and the Rocket remains available for a retry.

#### Developer mistake

Progress depended on a successful inventory insertion.

| Local | Archive | Red/Blue | TCRF | Bulbapedia | Serebii | Smogon | Glitch City | Static Yellow |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| No | No | No | [Yes][T272] | No | No | No | No | No |

### 067 · Walking indefinitely with a fainted party

**Base** · [T279], [H51], [GC01] · [Comparison · Medium · 5.15/10](owasp.md#issue-067)

**Before** Repeated reloads can postpone a blackout with no conscious Pokémon.

**In Yellow** Yellow also checks the party between poison ticks.

#### Developer mistake

The older check ran only during periodic poison damage.

| Local | Archive | Red/Blue | TCRF | Bulbapedia | Serebii | Smogon | Glitch City | Static Yellow |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| No | No | [Yes][H51] | [Yes][T279] | No | No | No | [Yes][GC01] | No |

### 068 · Lorelei’s Dewgong cannot finish the battle

**Base** · [T294], [GC01], [GC01h] · [Comparison · Medium · 5.55/10](owasp.md#issue-068)

**Before** Dewgong can keep selecting an ineffective action against a particular opponent.

**In Yellow** Yellow gives this opponent an AI exception that breaks the loop.

#### Developer mistake

Move scoring repeatedly preferred an action that could not advance the battle.

| Local | Archive | Red/Blue | TCRF | Bulbapedia | Serebii | Smogon | Glitch City | Static Yellow |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| No | No | No | [Yes][T294] | No | No | No | [Yes][GC01h] | No |

### 069 · A species substitutes for an evolution stone

**Base** · [T308], [H46], [B38], [GC01], [SY069] · [Comparison · Medium · 6.30/10](owasp.md#issue-069)

**Before** Finishing a battle with certain species can trigger an item evolution.

**In Yellow** Yellow’s battle evolution pass skips stone requirements.

#### Developer mistake

An identifier from the battle was interpreted as an item ID.

| Local | Archive | Red/Blue | TCRF | Bulbapedia | Serebii | Smogon | Glitch City | Static Yellow |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| No | No | [Yes][H46] | [Yes][T308] | [Yes][B38] | No | No | [Yes][GC01] | [Yes][SY069] |

### 070 · Unrelated items trigger evolution

**Base** · [H45] · [Comparison · High · 6.35/10](owasp.md#issue-070)

**Before** Using an unrelated item can be mistaken for a stone evolution request.

**In Yellow** Yellow checks the evolution context before applying the item requirement.

#### Developer mistake

A shared item field was consulted outside its intended action.

| Local | Archive | Red/Blue | TCRF | Bulbapedia | Serebii | Smogon | Glitch City | Static Yellow |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| No | No | [Yes][H45] | No | No | No | No | No | No |

### 255 · Pikachu loses the walking cycle during scripted steps

**Changed** · [CWE-672] · `041c4f28` · [Medium · 3.10/10](owasp.md#issue-255)

**Before** During the [Fan Club walk](../scripts/PokemonFanClub.asm#L64), each step to the right restarts the animation. Pikachu never reaches the fourth frame on those steps.

**After** The timer sets the pace and the frame counter advances the walking cycle, preserving the selected direction.

#### Developer mistake

[The movement routine](../engine/pikachu/pikachu_movement.asm#L617) calculated the frame counter address in HL before calling a helper that replaced HL with the timer address. It now checks the timer first and uses the jump animation’s counters to keep the frame in the 0–3 range expected by ordinary walking. The test exercises both direction modes over a full cycle.

### 272 · Starter check ignores the end of the trainer name

**Protected** · [CWE-187] · [C82] · [Low · 3.55/10](owasp.md#issue-272)

**Before** A Pikachu with the same trainer ID and the first five letters of the player’s name can qualify despite a different name ending. Recorded DVs must also match when present.

**After** Party and PC checks compare the full international name through its terminator. Padding after that byte is ignored.

#### Developer mistake

The [ownership check](../engine/pikachu/pikachu_status.asm#L189) used the Japanese name length. The duplicate rule in [039](#039--several-pikachu-qualify-as-the-starter) could therefore select the wrong candidate.

### Further leads on trainer events and the Pokédex

- **Trainer events** · [Dig Rocket][GC14], [Master Ball][GC26], [Snorlax][GC57], [Route 20 Oak portrait][GC54]. Separate the Cerulean reward after a Pewter bypass, the two Trainer Fly outcomes (052) and the portrait after crossing the Seafoam barrier.
- **Pokédex** · [Entry 152][GC52], [extended list][GC22]. The unused bit in the normal species flags and an artificially extended list have different prerequisites.

## Battle mechanics and presentation

### 071 · Perfect accuracy still misses

**Protected** · [CWE-193] · [T287], [H1], [B02], [M], [GC01], [SY071] · [Low · 4.25/10](owasp.md#issue-071)

**Before** A roll of 255 can defeat a move whose final accuracy is at the maximum.

**After** Maximum accuracy passes every roll on either side. Ordinary immunity and invulnerability checks remain.

#### Developer mistake

A strict comparison lost the highest of 256 possible outcomes.

| Local | Archive | Red/Blue | TCRF | Bulbapedia | Serebii | Smogon | Glitch City | Static Yellow |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| No | No | [Yes][H1] | [Yes][T287] | [Yes][B02] | No | [Yes][M] | [Yes][GC01] | [Yes][SY071] |

### 072 · Capped critical rate still fails

**Protected** · [CWE-193] · [T287], [H2], [M], [GC01], [D55], [SY072] · [Low · 3.00/10](owasp.md#issue-072)

**Before** Even a capped critical threshold can miss its critical hit.

**After** The maximum threshold always succeeds.

#### Developer mistake

The top roll was excluded from the success range.

| Local | Archive | Red/Blue | TCRF | Bulbapedia | Serebii | Smogon | Glitch City | Static Yellow |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| No | No | [Yes][H2] | [Yes][T287] | No | No | [Yes][M] | [Yes][GC01] | [Yes][SY072] |

### 073 · Focus Energy and Dire Hit backfire

**Protected** · [CWE-682] · [T343], [H3], [B06], [M], [D55], [SY073] · [Medium · 5.75/10](owasp.md#issue-073)

**Before** Both boosts can reduce critical hits instead of increasing them.

**After** Both use the same flag to raise the threshold. This branch separately chooses a fourfold unboosted high-critical multiplier.

#### Developer mistake

The boosted calculation shifted the threshold in the wrong direction.

| Local | Archive | Red/Blue | TCRF | Bulbapedia | Serebii | Smogon | Glitch City | Static Yellow |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| No | No | [Yes][H3] | [Yes][T343] | [Yes][B06] | No | [Yes][M] | No | [Yes][SY073] |

### 074 · Ghost attacks fail against Psychic

**Protected** · [CWE-682] · [T319], [M], [SY074] · [High · 6.05/10](owasp.md#issue-074)

**Before** The matchup contradicts the intended Ghost advantage.

**After** The branch treats Ghost as super effective against Psychic. This changes the type chart.

#### Developer mistake

The matchup table assigned immunity to the defending type.

| Local | Archive | Red/Blue | TCRF | Bulbapedia | Serebii | Smogon | Glitch City | Static Yellow |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| No | No | No | [Yes][T319] | No | No | [Yes][M] | No | [Yes][SY074] |

### 075 · Pokédex reveals an unidentified ghost

**Protected** · [CWE-203] · [T324], [H20], [GC01], [GC67] · [Medium · 4.80/10](owasp.md#issue-075)

**Before** A battle can record the underlying species before the player has the Silph Scope.

**After** The disguised encounter does not mark that species seen.

#### Developer mistake

Registration ran before the identity was meant to be known.

| Local | Archive | Red/Blue | TCRF | Bulbapedia | Serebii | Smogon | Glitch City | Static Yellow |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| No | No | [Yes][H20] | [Yes][T324] | No | No | No | [Yes][GC67] | No |

### 076 · Party screen reveals a ghost

**Protected** · [CWE-203] · [T324], [H21], [B50], [GC01], [GC01n], [SY076] · [Medium · 4.00/10](owasp.md#issue-076)

**Before** Returning from party stats can expose the hidden opponent.

**After** The ghost disguise survives the redraw.

#### Developer mistake

The menu return used the underlying species rather than the encounter’s display state.

| Local | Archive | Red/Blue | TCRF | Bulbapedia | Serebii | Smogon | Glitch City | Static Yellow |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| No | No | [Yes][H21] | [Yes][T324] | [Yes][B50] | No | No | [Yes][GC01n] | [Yes][SY076] |

### 077 · Poké Doll clears the Tower encounter

**Protected** · [CWE-841] · [T324], [H47], [B11], [GC01], [GC01j], [SY077] · [Critical · 8.00/10](owasp.md#issue-077)

**Before** Escaping the story fight can count as defeating Marowak.

**After** The escape ends the battle without opening the story path.

#### Developer mistake

The progression script accepted the escape result as a win.

| Local | Archive | Red/Blue | TCRF | Bulbapedia | Serebii | Smogon | Glitch City | Static Yellow |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| No | No | [Yes][H47] | [Yes][T324] | [Yes][B11] | No | No | [Yes][GC01j] | [Yes][SY077] |

### 078 · Psywave splits a link battle

**Protected** · [CWE-682] · [T334], [H12], [B23], [M], [GC01] · [Medium · 4.30/10](owasp.md#issue-078)

**Before** Peers can disagree about damage and the next random draw.

**After** Both sides discard zero and consume matching draws.

#### Developer mistake

One side accepted a roll the other side rejected.

| Local | Archive | Red/Blue | TCRF | Bulbapedia | Serebii | Smogon | Glitch City | Static Yellow |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| No | No | [Yes][H12] | [Yes][T334] | [Yes][B23] | No | [Yes][M] | [Yes][GC01] | No |

### 079 · Low-level Psywave hangs

**Protected** · [CWE-835] · [T334], [B24] · [Medium · 5.45/10](owasp.md#issue-079)

**Before** At level one the old rejection loop can find no legal damage roll.

**After** The low-level case terminates with valid damage.

#### Developer mistake

The random range contained no accepted nonzero result.

| Local | Archive | Red/Blue | TCRF | Bulbapedia | Serebii | Smogon | Glitch City | Static Yellow |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| No | No | No | [Yes][T334] | [Yes][B24] | No | No | No | No |

### 080 · Interrupted Fly or Dig leaves immunity

**Protected** · [CWE-459] · [T337], [H13], [B17], [M], [GC01], [SY080] · [Medium · 5.60/10](owasp.md#issue-080)

**Before** A fully paralyzed combatant can remain unreachable after its attack stops.

**After** Interrupting the move clears the temporary invulnerability on either side.

#### Developer mistake

The interrupted branch skipped part of the move cleanup.

| Local | Archive | Red/Blue | TCRF | Bulbapedia | Serebii | Smogon | Glitch City | Static Yellow |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| No | No | [Yes][H13] | [Yes][T337] | [Yes][B17] | No | [Yes][M] | [Yes][GC01] | [Yes][SY080] |

### 081 · Recovery fails at 255 or 511 missing HP

**Protected** · [CWE-697] · [T340], [H14], [B13], [B27], [M], [GC01], [D23], [SY081] · [Medium · 4.35/10](owasp.md#issue-081)

**Before** Recover, Softboiled or Rest can fail despite a large HP deficit.

**After** They compare full HP values and fail only at full HP. A failed Rest preserves status.

#### Developer mistake

The comparison confused certain low-byte differences with equality.

| Local | Archive | Red/Blue | TCRF | Bulbapedia | Serebii | Smogon | Glitch City | Static Yellow |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| No | No | [Yes][H14] | [Yes][T340] | [Yes][B13] | No | [Yes][M] | [Yes][GC01] | [Yes][SY081] |

### 082 · Freeze during Hyper Beam locks turns

**Protected** · [CWE-459] · [T350], [H16], [B14], [GC01], [SY082] · [Medium · 4.30/10](owasp.md#issue-082)

**Before** After freezing and thawing the user can remain unable to select an action.

**After** Freezing clears the forced move state before thawing.

#### Developer mistake

Recharge survived interruption while its normal completion path was lost.

| Local | Archive | Red/Blue | TCRF | Bulbapedia | Serebii | Smogon | Glitch City | Static Yellow |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| No | No | [Yes][H16] | [Yes][T350] | [Yes][B14] | No | No | [Yes][GC01] | [Yes][SY082] |

### 083 · Sleep bypasses checks during recharge

**Protected** · [CWE-670] · [T350], [B15], [M], [GC01] · [High · 5.10/10](owasp.md#issue-083)

**Before** A sleep-inducing move can bypass accuracy or a conflicting status while the target recharges.

**After** Sleep uses its ordinary accuracy, status and protection tests.

#### Developer mistake

The recharge shortcut jumped directly to setting the sleep timer.

| Local | Archive | Red/Blue | TCRF | Bulbapedia | Serebii | Smogon | Glitch City | Static Yellow |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| No | No | No | [Yes][T350] | [Yes][B15] | No | [Yes][M] | [Yes][GC01] | No |

### 084 · Skipped Hyper Beam recharge

**Protected** · [CWE-670], [CWE-696] · [T350], [M], [GC01], [GC01b] · [High · 5.90/10](owasp.md#issue-084)

**Before** A knockout, flinch or attempted binding move can cancel the required rest turn.

**After** Recharge is registered before the knockout check and retained through interruptions that do not clear it.

#### Developer mistake

Several exits skipped or reset the recharge state.

| Local | Archive | Red/Blue | TCRF | Bulbapedia | Serebii | Smogon | Glitch City | Static Yellow |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| No | No | No | [Yes][T350] | No | No | [Yes][M] | [Yes][GC01b] | No |

### 085 · Mirror Move trapping desynchronization

**Protected** · [CWE-670] · [T358], [B22], [M], [GC01], [GC45], [SY085] · [Medium · 4.80/10](owasp.md#issue-085)

**Before** After a trapped switch the two games can execute different moves. The [wiki index][GC01] lists Red and Blue. The [Mirror Move article][GC45] also names Yellow and describes one console continuing the trapping move while the other reports failure.

**After** Both peers restart the original move slot for Mirror Move and Metronome.

#### Developer mistake

One side retained the copied move while the other retained the selecting move.

| Local | Archive | Red/Blue | TCRF | Bulbapedia | Serebii | Smogon | Glitch City | Static Yellow |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| No | No | No | [Yes][T358] | [Yes][B22] | No | [Yes][M] | [Yes][GC45] | [Yes][SY085] |

### 086 · Transform move rearrangement leaks into party data

**Base** · [T361], [H26], [B34], [GC01] · [Comparison · High · 6.80/10](owasp.md#issue-086)

**Before** Swapping a copied move can change the permanent moveset in earlier releases.

**In Yellow** Yellow blocks rearrangement while transformed.

#### Developer mistake

Temporary battle slots were treated as permanent move slots.

| Local | Archive | Red/Blue | TCRF | Bulbapedia | Serebii | Smogon | Glitch City | Static Yellow |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| No | No | [Yes][H26] | [Yes][T361] | [Yes][B34] | No | No | [Yes][GC01] | No |

### 087 · Every transformed capture becomes Ditto

**Protected** · [CWE-684] · [T361], [H19], [B34], [S], [GC16], [SY087], [C23] · [Medium · 6.10/10](owasp.md#issue-087)

**Before** Catching a transformed wild Pokémon can change its original species to Ditto.

**After** The captured Pokémon keeps its starting species.

#### Developer mistake

The capture path treated the transformed flag as proof of species.

| Local | Archive | Red/Blue | TCRF | Bulbapedia | Serebii | Smogon | Glitch City | Static Yellow |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| No | No | [Yes][H19] | [Yes][T361] | [Yes][B34] | [Yes][S] | No | [Yes][GC16] | [Yes][SY087] |

<a name="088--learning-erases-transform"></a>
<a name="130--learning-cancels-mimic"></a>

### 088 · Learning a move erases copied moves

**Protected** · [CWE-668] · [T361], [B34], [B21], [GC01] · [088 · Low · 3.80/10](owasp.md#issue-088)

**Before** Learning a move during battle can replace the entire moveset copied by Transform or erase a move copied by Mimic in another slot ([130 · Low · 3.85/10](owasp.md#issue-130)).

**After** The new move goes into the permanent party record. In battle, a transformed Pokémon keeps all its copied moves. Otherwise, only the learned slot and its PP change.

#### Developer mistake

The [move learner](../engine/pokemon/learn_move.asm#L64) copied all four moves and their PP from the party record over the temporary battle data.

| Local | Archive | Red/Blue | TCRF | Bulbapedia | Serebii | Smogon | Glitch City | Static Yellow |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| No | No | No | [Yes][T361] | [Yes][B34] | No | No | [Yes][GC01] | No |

### 089 · Transform refunds PP to the wrong slot

**Protected** · [CWE-668], [CWE-129] · [T361], [B34], [GC01] · [Low · 3.85/10](owasp.md#issue-089)

**Before** Calling another move can raise PP in the original Pokémon’s moveset.

**After** PP adjustments stay in the active copied data.

#### Developer mistake

A temporary move index was reused in permanent storage.

| Local | Archive | Red/Blue | TCRF | Bulbapedia | Serebii | Smogon | Glitch City | Static Yellow |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| No | No | No | [Yes][T361] | [Yes][B34] | No | No | [Yes][GC01] | No |

### 090 · Transform redraw uses Ditto colors

**Base** · [CWE-684] · [T361], [B34] · [Comparison · Low · 2.75/10](owasp.md#issue-090)

**Before** In Red and Blue on Super Game Boy, returning from the party stats screen can give a transformed Pokémon Ditto’s gray palette even when the user was another species.

**In Yellow** The original game uses the player’s party species on redraw. The [patched palette routine](../engine/gfx/palettes.asm#L33) instead uses the copied battle species. Yellow already avoids the forced gray palette.

#### Developer mistake

Red and Blue treat the transformed flag as proof that the user was Ditto. In a PyBoy check with Mew transformed into Pikachu, the original Red and Blue routines selected palette 25 (Ditto) and Yellow selected palette 16 (Mew).

| Local | Archive | Red/Blue | TCRF | Bulbapedia | Serebii | Smogon | Glitch City | Static Yellow |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| No | No | No | [Yes][T361] | [Yes][B34] | No | No | No | No |

### 091 · Transformed criticals use original stats

**Protected** · [CWE-682] · [T361], [B34] · [Low · 3.35/10](owasp.md#issue-091)

**Before** Critical damage can reflect the original Pokémon’s stats instead of its copied form.

**After** Critical calculations use the copied unmodified battle stats.

#### Developer mistake

The critical path bypassed the transformed stat source.

| Local | Archive | Red/Blue | TCRF | Bulbapedia | Serebii | Smogon | Glitch City | Static Yellow |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| No | No | No | [Yes][T361] | [Yes][B34] | No | No | No | No |

### 092 · Repeated Transform changes permanent DVs

**Protected** · [CWE-835] · [T361], [B34], [GC16] · [High · 6.90/10](owasp.md#issue-092)

**Before** Capturing a repeat Transform user can preserve the copied individual values.

**After** The game rejects repeat transformations and already transformed targets before copying values.

#### Developer mistake

A second copy replaced the backup of the opponent’s original values.

| Local | Archive | Red/Blue | TCRF | Bulbapedia | Serebii | Smogon | Glitch City | Static Yellow |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| No | No | No | [Yes][T361] | [Yes][B34] | No | No | [Yes][GC16] | No |

### 093 · Endless Transform battle

**Protected** · [CWE-835] · [T500], [B34], [M] · [Medium · 5.10/10](owasp.md#issue-093)

**Before** Two users can refill copied PP indefinitely by transforming into each other.

**After** A transformed user or target cannot repeat the cycle.

#### Developer mistake

Each transformation reset PP without checking either transformation flag.

| Local | Archive | Red/Blue | TCRF | Bulbapedia | Serebii | Smogon | Glitch City | Static Yellow |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| No | No | No | [Yes][T500] | [Yes][B34] | No | [Yes][M] | No | No |

### 094 · Struggle cannot finish a Ghost battle

**Protected** · [CWE-682] · [T500], [M] · [Medium · 5.60/10](owasp.md#issue-094)

**Before** After both sides exhaust PP, a Normal-type fallback can never hit Ghost.

**After** Struggle ignores type matchups and can end the battle.

#### Developer mistake

The last-resort attack inherited Normal immunity.

| Local | Archive | Red/Blue | TCRF | Bulbapedia | Serebii | Smogon | Glitch City | Static Yellow |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| No | No | No | [Yes][T500] | No | No | [Yes][M] | No | No |

### 095 · PP Up bits hide exhaustion

**Base** · [H10], [SY095], [C11] · [Comparison · Low · 4.50/10](owasp.md#issue-095)

**Before** A move with zero PP but remaining boost bits can delay Struggle.

**In Yellow** Yellow counts usable PP separately from boost bits.

#### Developer mistake

Testing the entire packed byte mistakes metadata for remaining PP.

| Local | Archive | Red/Blue | TCRF | Bulbapedia | Serebii | Smogon | Glitch City | Static Yellow |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| No | No | [Yes][H10] | No | No | No | No | No | [Yes][SY095] |

### 096 · Substitute faints its user

**Protected** · [CWE-193] · [H4], [T373], [M], [GC01], [GC64], [D27], [SY096] · [High · 5.20/10](owasp.md#issue-096)

**Before** Paying exactly the remaining HP can reduce the user to zero.

**After** Creating a substitute requires HP strictly above its cost.

#### Developer mistake

The affordability check accepted equality.

| Local | Archive | Red/Blue | TCRF | Bulbapedia | Serebii | Smogon | Glitch City | Static Yellow |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| No | No | [Yes][H4] | [Yes][T373] | No | No | [Yes][M] | [Yes][GC64] | [Yes][SY096] |

### 097 · Draining through a substitute

**Protected** · [CWE-1025] · [T373], [H6], [B30], [GC01], [GC64], [D28], [SY097] · [Medium · 4.45/10](owasp.md#issue-097)

**Before** Drain attacks can hit a decoy and give inconsistent healing.

**After** This branch makes drains and Dream Eater fail against the decoy.

#### Developer mistake

The substitute check overwrote the move effect being compared.

| Local | Archive | Red/Blue | TCRF | Bulbapedia | Serebii | Smogon | Glitch City | Static Yellow |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| No | No | [Yes][H6] | [Yes][T373] | [Yes][B30] | No | No | [Yes][GC64] | [Yes][SY097] |

### 098 · Confusion hurts the opposite substitute

**Protected** · [CWE-670] · [T373], [B31], [M], [GC01], [GC64], [SY098] · [Low · 3.70/10](owasp.md#issue-098)

**Before** Self-damage can hit a decoy on the wrong side or disappear.

**After** Confusion and crash damage reach the user directly.

#### Developer mistake

The damage routine entered the normal opponent-targeting path.

| Local | Archive | Red/Blue | TCRF | Bulbapedia | Serebii | Smogon | Glitch City | Static Yellow |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| No | No | No | [Yes][T373] | [Yes][B31] | No | [Yes][M] | [Yes][GC64] | [Yes][SY098] |

### 099 · Status moves pass through a substitute

**Protected** · [CWE-670] · [T373], [M] · [High · 5.40/10](owasp.md#issue-099)

**Before** Sleep, direct paralysis or secondary confusion can reach a protected target.

**After** An intact substitute blocks the affected effects.

#### Developer mistake

Individual effect handlers omitted the protection check.

| Local | Archive | Red/Blue | TCRF | Bulbapedia | Serebii | Smogon | Glitch City | Static Yellow |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| No | No | No | [Yes][T373] | No | No | [Yes][M] | No | No |

<a name="100--explosion-survives-a-broken-decoy"></a>
<a name="101--recoil-disappears-on-a-decoy-break"></a>
<a name="102--hyper-beam-skips-recovery-on-a-decoy"></a>
<a name="103--pay-day-loses-its-payout"></a>
<a name="104--secondary-confusion-disappears-on-a-break"></a>
<a name="105--multi-hit-sequence-stops-at-a-decoy"></a>

### 100 · Breaking a substitute cancels move effects

**Protected** · [CWE-670] · [T373], [B58], [M], [GC01], [GC64]

**Before** A hit that breaks a substitute can lose the rest of its effects. The outcome depends on the move.

- Explosion or Self-Destruct makes the attacker disappear without fainting ([100 · High · 5.65/10](owasp.md#issue-100)).
- The attacker avoids recoil ([101 · Medium · 4.70/10](owasp.md#issue-101)) or skips Hyper Beam’s recharge turn ([102 · Medium · 4.70/10](owasp.md#issue-102)).
- Pay Day scatters no money ([103 · Low · 4.05/10](owasp.md#issue-103)).
- Confusion and Psybeam lose their chance to confuse the target ([104 · Low · 3.50/10](owasp.md#issue-104)).
- A multi-hit attack ends on the hit that breaks the substitute ([105 · Medium · 4.20/10](owasp.md#issue-105)).

**After** The attacker still faints, takes recoil or recharges as required. Pay Day records its payout. Eligible hits can confuse the exposed target, and any remaining hits continue against it.

#### Developer mistake

The [substitute handler](../engine/battle/core.asm#L5545) cleared the attacker’s move effect when it removed the decoy. Keeping the effect lets the battle engine finish resolving the move. The [Acid exception](pokecrystal.md#battle-rule-changes) suppresses only the Defense drop when the decoy absorbs that hit.

| Local | Archive | Red/Blue | TCRF | Bulbapedia | Serebii | Smogon | Glitch City | Static Yellow |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| No | No | No | [Yes][T373] | [Yes][B58] | No | [Yes][M] | [Yes][GC64] | No |

### 106 · Leech Seed amplifies Toxic

**Protected** · [CWE-682] · [T389], [B33], [M], [GC01], [SY106] · [High · 6.25/10](owasp.md#issue-106)

**Before** The two effects can accelerate each other’s damage.

**After** Seed damage uses a separate base tick and leaves Toxic’s escalation alone.

#### Developer mistake

Both effects advanced the same counter.

| Local | Archive | Red/Blue | TCRF | Bulbapedia | Serebii | Smogon | Glitch City | Static Yellow |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| No | No | No | [Yes][T389] | [Yes][B33] | No | [Yes][M] | [Yes][GC01] | [Yes][SY106] |

### 107 · Toxic survives a cure

**Protected** · [CWE-459] · [T389], [B33], [M] · [Medium · 5.00/10](owasp.md#issue-107)

**Before** Rest or a cure can leave escalating damage for a later status.

**After** Curing the condition clears its flag and counter.

#### Developer mistake

The visible condition was reset separately from its escalation state.

| Local | Archive | Red/Blue | TCRF | Bulbapedia | Serebii | Smogon | Glitch City | Static Yellow |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| No | No | No | [Yes][T389] | [Yes][B33] | No | [Yes][M] | No | No |

### 108 · Blaine wastes healing items

**Base** · [T394], [H18], [GC01] · [Comparison · Medium · 4.45/10](owasp.md#issue-108)

**Before** The trainer can try to heal without sufficient damage.

**In Yellow** Yellow checks HP before deciding to heal.

#### Developer mistake

The earlier comparison used an incorrect injury threshold.

| Local | Archive | Red/Blue | TCRF | Bulbapedia | Serebii | Smogon | Glitch City | Static Yellow |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| No | No | [Yes][H18] | [Yes][T394] | No | No | No | [Yes][GC01] | No |

### 109 · Cooltrainer switches too often

**Protected** · [CWE-670] · [T399], [H17], [SY109] · [Low · 3.70/10](owasp.md#issue-109)

**Before** A failed switch roll can still produce a switch.

**After** The trainer returns when the 25 percent roll fails.

#### Developer mistake

Execution fell through into the switch handler.

| Local | Archive | Red/Blue | TCRF | Bulbapedia | Serebii | Smogon | Glitch City | Static Yellow |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| No | No | [Yes][H17] | [Yes][T399] | No | No | No | No | [Yes][SY109] |

### 110 · Counter reuses old damage

**Protected** · [CWE-672] · [Y66], [T402], [H8], [B05], [M], [GC01], [SY110], [C10] · [High · 5.60/10](owasp.md#issue-110)

**Before** Counter can return damage from another turn or respond to a changed menu cursor.

**After** Only eligible Normal or Fighting damage from this turn is returned.

#### Developer mistake

The engine consulted shared damage and selected moves after the relevant hit had passed.

| Local | Archive | Red/Blue | TCRF | Bulbapedia | Serebii | Smogon | Glitch City | Static Yellow |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| No | [Yes][Y66] | [Yes][H8] | [Yes][T402] | [Yes][B05] | No | [Yes][M] | [Yes][GC01] | [Yes][SY110] |

### 111 · Counter overcounts decoy damage

**Protected** · [CWE-682] · [T402], [B05], [M] · [Low · 4.35/10](owasp.md#issue-111)

**Before** Counter can return more damage than the substitute actually lost.

**After** The record is capped at the decoy’s remaining HP.

#### Developer mistake

The move recorded potential damage instead of actual HP loss.

| Local | Archive | Red/Blue | TCRF | Bulbapedia | Serebii | Smogon | Glitch City | Static Yellow |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| No | No | No | [Yes][T402] | [Yes][B05] | No | [Yes][M] | No | No |

### 112 · Metronome’s Counter always fails

**Protected** · [CWE-682] · [T402] · [Note · 2.10/10](owasp.md#issue-112)

**Before** Calling Counter indirectly can ignore an eligible hit.

**After** Indirect Counter uses the same eligible damage record.

#### Developer mistake

The old check relied on how the move was selected.

| Local | Archive | Red/Blue | TCRF | Bulbapedia | Serebii | Smogon | Glitch City | Static Yellow |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| No | No | No | [Yes][T402] | No | No | No | No | No |

### 113 · Counter announces a meaningless critical

**Protected** · [CWE-682] · [T402] · [Low · 2.15/10](owasp.md#issue-113)

**Before** A critical message can accompany unchanged fixed damage.

**After** Counter cannot claim a critical hit.

#### Developer mistake

A fixed-damage move passed through the ordinary critical test.

| Local | Archive | Red/Blue | TCRF | Bulbapedia | Serebii | Smogon | Glitch City | Static Yellow |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| No | No | No | [Yes][T402] | No | No | No | No | No |

### 114 · Incorrect dual-type effectiveness message

**Protected** · [CWE-682] · [T410], [H5], [B49], [GC01], [SY114] · [Medium · 4.75/10](owasp.md#issue-114)

**Before** A neutral combination can display a weakness or resistance message.

**After** The message reflects the combined matchup.

#### Developer mistake

The last type comparison replaced the first result.

| Local | Archive | Red/Blue | TCRF | Bulbapedia | Serebii | Smogon | Glitch City | Static Yellow |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| No | No | [Yes][H5] | [Yes][T410] | [Yes][B49] | No | No | [Yes][GC01] | [Yes][SY114] |

### 115 · Bide inherits damage after a faint

**Protected** · [CWE-459] · [T413], [H9], [GC01], [SY115] · [Low · 4.05/10](owasp.md#issue-115)

**Before** A replacement can inherit part of its predecessor’s stored damage.

**After** Both bytes are cleared when a combatant faints.

#### Developer mistake

A two-byte accumulator was only partly cleared.

| Local | Archive | Red/Blue | TCRF | Bulbapedia | Serebii | Smogon | Glitch City | Static Yellow |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| No | No | [Yes][H9] | [Yes][T413] | No | No | No | [Yes][GC01] | [Yes][SY115] |

### 116 · Bide hits hidden targets

**Protected** · [CWE-670] · [T413], [B03], [M], [GC01] · [Low · 4.30/10](owasp.md#issue-116)

**Before** Bide can hit or reveal a combatant during Fly or Dig.

**After** Bide bypasses accuracy but respects temporary invulnerability.

#### Developer mistake

The guaranteed-hit path skipped the separate visibility check.

| Local | Archive | Red/Blue | TCRF | Bulbapedia | Serebii | Smogon | Glitch City | Static Yellow |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| No | No | No | [Yes][T413] | [Yes][B03] | No | [Yes][M] | [Yes][GC01] | No |

### 117 · Victory music plays on a blackout

**Protected** · [CWE-696] · [T418], [H77], [B46], [SY117] · [Low · 2.95/10](owasp.md#issue-117)

**Before** A double knockout can trigger the victory theme even when the player loses the whole team.

**After** Wild victory music waits for the surviving-party check.

#### Developer mistake

The music cue was played before determining the result.

| Local | Archive | Red/Blue | TCRF | Bulbapedia | Serebii | Smogon | Glitch City | Static Yellow |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| No | No | [Yes][H77] | [Yes][T418] | [Yes][B46] | No | No | No | [Yes][SY117] |

### 118 · Jump Kick always costs one HP on a miss

**Protected** · [CWE-682] · [T421], [B18], [M], [SY118] · [Medium · 4.85/10](owasp.md#issue-118)

**Before** Crash damage can be only one HP regardless of attack strength.

**After** The branch uses one eighth of the potential damage for both jumping kicks.

#### Developer mistake

Failure discarded the damage needed to calculate the penalty.

| Local | Archive | Red/Blue | TCRF | Bulbapedia | Serebii | Smogon | Glitch City | Static Yellow |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| No | No | No | [Yes][T421] | [Yes][B18] | No | [Yes][M] | No | [Yes][SY118] |

### 119 · Reflect or Light Screen wraps defense

**Protected** · [CWE-190] · [T424], [GC01], [GC01g], [D21], [C04] · [Medium · 5.00/10](owasp.md#issue-119)

**Before** An extreme defense boost can reduce effective defense or produce zero.

**After** Both sides clamp the boosted defense to 999 before scaling.

#### Developer mistake

The doubled stat was narrowed before enforcing a maximum.

| Local | Archive | Red/Blue | TCRF | Bulbapedia | Serebii | Smogon | Glitch City | Static Yellow |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| No | No | No | [Yes][T424] | No | No | No | [Yes][GC01g] | No |

### 120 · Opposing Reflect changes confusion damage

**Protected** · [CWE-682] · [T424], [D32] · [Low · 3.25/10](owasp.md#issue-120)

**Before** The opponent’s screen can change how hard a Pokémon hits itself.

**After** Confusion ignores the opponent’s screen.

#### Developer mistake

The self-hit reused an opponent defense adjustment.

| Local | Archive | Red/Blue | TCRF | Bulbapedia | Serebii | Smogon | Glitch City | Static Yellow |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| No | No | No | [Yes][T424] | No | No | No | No | No |

### 121 · Damage calculation freezes

**Protected** · [CWE-369] · [T429], [B08], [D22] · [Medium · 5.80/10](owasp.md#issue-121)

**Before** A very low defending stat can produce a battle lock when the attacker’s stat is high.

**After** The scaled divisor has a minimum of one.

#### Developer mistake

Dividing a defense from one to three by four rounded it to zero.

| Local | Archive | Red/Blue | TCRF | Bulbapedia | Serebii | Smogon | Glitch City | Static Yellow |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| No | No | No | [Yes][T429] | [Yes][B08] | No | No | No | No |

### 122 · Exp. All divides the reward twice

**Protected** · [CWE-682] · [T438], [H23], [B09], [GC01] · [High · 7.05/10](owasp.md#issue-122)

**Before** Using several participants can reduce experience and stat experience across the team.

**After** Each distribution starts from the original reward and excludes fainted recipients where appropriate.

#### Developer mistake

The second pass reused values already divided on the first.

| Local | Archive | Red/Blue | TCRF | Bulbapedia | Serebii | Smogon | Glitch City | Static Yellow |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| No | No | [Yes][H23] | [Yes][T438] | [Yes][B09] | No | No | [Yes][GC01] | No |

### 123 · Badge boosts stack repeatedly

**Protected** · [CWE-682] · [T441], [B28], [GC01], [GC01f], [SY123] · [High · 7.50/10](owasp.md#issue-123)

**Before** Changing a stat can multiply unrelated badge bonuses again.

**After** Each affected stat gets its [badge bonus](../engine/battle/core.asm#L7300) once, including after a [level-up](../engine/battle/experience.asm#L259). The Thunder Badge boosts Speed and the Soul Badge boosts Defense. Link battles skip all badge bonuses.

#### Developer mistake

The recalculation started from an already boosted value.

| Local | Archive | Red/Blue | TCRF | Bulbapedia | Serebii | Smogon | Glitch City | Static Yellow |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| No | No | No | [Yes][T441] | [Yes][B28] | No | No | [Yes][GC01f] | [Yes][SY123] |

### 124 · Stat changes erase or repeat status penalties

**Protected** · [CWE-682] · [T441], [B28], [M], [GC01], [GC01f], [SY124] · [High · 5.45/10](owasp.md#issue-124)

**Before** Burn or paralysis can disappear from a stat calculation or compound after another change.

**After** Inflicting burn or paralysis and changing a stat now use the [same calculation](../engine/battle/effects.asm#L635). It applies stages, then the status penalty, then any player badge bonus. Haze resets both sides’ stages and cures only the target, so the user keeps any burn or paralysis penalty. [Returning trainer Pokémon](#271--trainer-switches-erase-status-penalties) now use the same calculation.

#### Developer mistake

Applying a penalty to an already boosted stat rounded differently from applying it before the badge bonus. For example, raising Defense could change a burned Pokémon’s Attack from 8 to 7. Haze copied raw stats even when a penalty still applied.

| Local | Archive | Red/Blue | TCRF | Bulbapedia | Serebii | Smogon | Glitch City | Static Yellow |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| No | No | No | [Yes][T441] | [Yes][B28] | No | [Yes][M] | [Yes][GC01f] | [Yes][SY124] |

### 125 · Cures erase stage changes

**Protected** · [CWE-459] · [T441], [H24], [SY125], [C44] · [Medium · 4.90/10](owasp.md#issue-125)

**Before** Healing a status can erase boosts or leave a penalty behind.

**After** A successful [Rest](../engine/battle/move_effects/heal.asm#L66), a player’s medicine and a [trainer’s Full Heal or Full Restore](../engine/battle/trainer_ai.asm#L652) remove the old penalty while preserving stages and applicable badges. A failed Rest leaves the status and stats intact. Full Heal and Full Restore also [cure confusion](pokecrystal.md#battle-rule-changes) on the active battler.

#### Developer mistake

Medicine could copy raw party stats over battle modifiers. Rest and trainer cures could clear the status while leaving the reduced Attack or Speed in effect.

| Local | Archive | Red/Blue | TCRF | Bulbapedia | Serebii | Smogon | Glitch City | Static Yellow |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| No | No | [Yes][H24] | [Yes][T441] | No | No | No | No | [Yes][SY125] |

### 126 · Stat cap and stage diverge

**Protected** · [CWE-682] · [T441], [M] · [Low · 4.25/10](owasp.md#issue-126)

**Before** A move can change a stage while the stat is pinned at a limit.

**After** The cap and floor are checked before committing the stage.

#### Developer mistake

The code updated the stage first and inconsistently undid the change.

| Local | Archive | Red/Blue | TCRF | Bulbapedia | Serebii | Smogon | Glitch City | Static Yellow |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| No | No | No | [Yes][T441] | No | No | [Yes][M] | No | No |

### 127 · A stat drop raises a capped stat

**Protected** · [CWE-682] · [T441], [M] · [Medium · 4.45/10](owasp.md#issue-127)

**Before** Lowering a boosted stat can expose a value over 999 or make it wrap.

**After** Rebuilding a lowered stat applies the same upper limit as a boost.

#### Developer mistake

The old cap applied in the increasing direction only.

| Local | Archive | Red/Blue | TCRF | Bulbapedia | Serebii | Smogon | Glitch City | Static Yellow |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| No | No | No | [Yes][T441] | No | No | [Yes][M] | No | No |

### 128 · Multiple levels skip moves

**Protected** · [CWE-193] · [T461], [B19], [SY128] · [High · 6.65/10](owasp.md#issue-128)

**Before** A large experience award can bypass an intermediate move.

**After** The learner checks every level gained in order.

#### Developer mistake

Only the final level was checked.

| Local | Archive | Red/Blue | TCRF | Bulbapedia | Serebii | Smogon | Glitch City | Static Yellow |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| No | No | No | [Yes][T461] | [Yes][B19] | No | No | No | [Yes][SY128] |

### 129 · Mimic displays impossible PP

**Protected** · [CWE-682] · [T464], [B53] · [Medium · 3.55/10](owasp.md#issue-129)

**Before** The display can show more PP than the copied move’s maximum.

**After** The denominator uses the relevant permanent PP slot outside Transform.

#### Developer mistake

The display used the copied move ID to find a limit that belonged to the original slot.

| Local | Archive | Red/Blue | TCRF | Bulbapedia | Serebii | Smogon | Glitch City | Static Yellow |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| No | No | No | [Yes][T464] | [Yes][B53] | No | No | No | No |

### 131 · Binding spends PP below zero

**Protected** · [CWE-191] · [T469], [B29], [M], [GC01], [GC01b], [D20] · [High · 5.75/10](owasp.md#issue-131)

**Before** Automatic reuse can turn zero PP into 63 and alter PP Up bits.

**After** A zero PP slot remains zero and the boost bits are preserved.

#### Developer mistake

An unchecked decrement borrowed through a packed byte.

| Local | Archive | Red/Blue | TCRF | Bulbapedia | Serebii | Smogon | Glitch City | Static Yellow |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| No | No | No | [Yes][T469] | [Yes][B29] | No | [Yes][M] | [Yes][GC01b] | No |

### 132 · Mid-turn thaw desynchronizes peers

**Protected** · [CWE-665] · [T472], [B07], [M], [GC01], [GC01a], [D32], [SY132] · [Medium · 3.95/10](owasp.md#issue-132)

**Before** A thawed Pokémon can execute a stale command on one console.

**After** Both consoles treat the frozen selection as no action for that turn.

#### Developer mistake

The frozen side retained an old move index when it could not select a move.

| Local | Archive | Red/Blue | TCRF | Bulbapedia | Serebii | Smogon | Glitch City | Static Yellow |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| No | No | No | [Yes][T472] | [Yes][B07] | No | [Yes][M] | [Yes][GC01a] | [Yes][SY132] |

### 133 · Minimized substitute redraw

**Base** · [T479], [H71], [B56], [GC01], [GC64] · [Comparison · Low · 2.90/10](owasp.md#issue-133)

**Before** Opening stats can restore the wrong sprite when a minimized user has a decoy.

**In Yellow** Yellow redraws the proper state after leaving the menu.

#### Developer mistake

The older redraw path did not preserve the distinction between the two display states.

| Local | Archive | Red/Blue | TCRF | Bulbapedia | Serebii | Smogon | Glitch City | Static Yellow |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| No | No | [Yes][H71] | [Yes][T479] | [Yes][B56] | No | No | [Yes][GC64] | No |

### 134 · Dungeon gets the wrong transition

**Protected** · [CWE-697] · [T484], [H53] · [Medium · 3.55/10](owasp.md#issue-134)

**Before** Some dungeons use the wrong entry animation.

**After** The lookup checks every listed dungeon range.

#### Developer mistake

The scan assumed the ranges were sorted and stopped early.

| Local | Archive | Red/Blue | TCRF | Bulbapedia | Serebii | Smogon | Glitch City | Static Yellow |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| No | No | [Yes][H53] | [Yes][T484] | No | No | No | No | No |

### 135 · Repeated attacks lose accuracy each turn

**Protected** · [CWE-682] · [T505], [M] · [High · 5.30/10](owasp.md#issue-135)

**Before** Rage, Thrash or a similar sequence can get progressively less accurate without a new stat change.

**After** The effective chance is recalculated from the same base each turn.

#### Developer mistake

The modified chance overwrote the base value used on the next turn.

| Local | Archive | Red/Blue | TCRF | Bulbapedia | Serebii | Smogon | Glitch City | Static Yellow |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| No | No | No | [Yes][T505] | No | No | [Yes][M] | No | No |

### 254 · Leech Seed heals more HP than it drains

**Changed** · [CWE-682] · `ca6b4348` · [Medium · 4.35/10](owasp.md#issue-254)

**Before** A seeded Pokémon with 160 maximum HP and 1 HP remaining can heal its opponent by 10 HP on the last tick.

**After** The opponent receives only the 1 HP lost, subject to its own maximum HP.

#### Developer mistake

[Residual damage](../engine/battle/core.asm#L676) stopped at zero HP but left the full calculated damage in BC for the healing routine. The test covers both battle sides, including a heal across the 255 HP boundary.

### 271 · Trainer switches erase status penalties

**Changed** · [CWE-682] · [C32] · [Low · 4.45/10](owasp.md#issue-271)

**Before** A burned or paralyzed Pokémon can return to a trainer battle with full Attack or Speed.

**After** The [trainer loader](../engine/battle/core.asm#L6982) applies the penalty once. Curing the condition restores the original stat.

#### Developer mistake

The loader restored status after calculating stats and skipped the penalty step used in link battles. [Juggler 1](pokecrystal.md#c32-trainer-switches) demonstrates both cases.

### 273 · Switch messages divide by zero

**Protected** · [CWE-369] · [C20] · [Medium · 4.95/10](owasp.md#issue-273)

**Before** Switching with an enemy maximum of 1–3 HP can hang the game. Those values require abnormal data. Even at ordinary HP the wrong message can appear.

**After** Send-out and recall use the full maximum and default to neutral text for zero maximum HP. At 6/11 HP the send-out calculation now yields 54%.

#### Developer mistake

Both paths rounded the denominator down before dividing. [The shared calculation](../engine/battle/common_text.asm#L268) uses bounded subtraction and a wide product. Recall still accounts for net healing (138).

### 275 · Battle transition uses the last trainer level

**Changed** · [CWE-682] · [C64] · [Medium · 3.40/10](owasp.md#issue-275)

**Before** With a level-17 lead against Misty, the spiral signals a stronger opponent even though Staryu is only level 18.

**After** Trainer transitions compare the first conscious player Pokémon against the opposing lead. Wild encounters and prize money retain their previous inputs.

#### Developer mistake

[ReadTrainer](../engine/battle/read_trainer_party.asm#L65) left the final level in a field used for prize money. The [transition](../engine/battle/battle_transitions.asm#L138) read that field even for mixed-level teams.

### Further leads on battle mechanics

- **Battle state** · [Invalid encounter modes][GC29], [instant wins][GC33], [zero maximum HP][GC73]. Check item access, unexpected battle endings and the HP display separately. The zero denominator here is maximum HP, distinct from defense in 121.
- The [natural glitch list][GC01] also flags Bide counting damage again after a non-damaging action, separate from a faint (115).

## Menus, map events and audiovisual effects

### 136 · Max Ether and Max Elixir at full PP

**Protected** · [CWE-697] · [H7], [GC01], [GC53], [SY136] · [Medium · 4.30/10](owasp.md#issue-136)

**Before** A fully restored move with PP Ups can appear to need another refill.

**After** The item reports no effect when all targeted PP counts are full.

#### Developer mistake

The comparison included the two bits that encode PP Ups.

[item_effects.asm L2546](../engine/items/item_effects.asm#L2546)

| Local | Archive | Red/Blue | TCRF | Bulbapedia | Serebii | Smogon | Glitch City | Static Yellow |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| No | No | [Yes][H7] | No | No | No | No | [Yes][GC53] | [Yes][SY136] |

### 137 · Psychic wave leaves the screen shifted

**Protected** · [CWE-665], [CWE-459] · [H11], [GC01], [SY137] · [Low · 2.90/10](owasp.md#issue-137)

**Before** The top of the wave can be misaligned and scrolling can outlast the animation.

**After** The effect starts and ends with the correct horizontal offset.

#### Developer mistake

Scroll initialization missed the first scanlines and cleanup omitted the final reset.

| Local | Archive | Red/Blue | TCRF | Bulbapedia | Serebii | Smogon | Glitch City | Static Yellow |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| No | No | [Yes][H11] | No | No | No | No | [Yes][GC01] | [Yes][SY137] |

### 138 · Recall praise after healing

**Protected** · [CWE-191] · [H15], [GC01] · [Medium · 3.20/10](owasp.md#issue-138)

**Before** A Pokémon recalled with more HP than it started with can receive an inappropriate message.

**After** The default recall message appears after a net gain.

#### Developer mistake

Unsigned subtraction treated a gain as a large loss.

| Local | Archive | Red/Blue | TCRF | Bulbapedia | Serebii | Smogon | Glitch City | Static Yellow |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| No | No | [Yes][H15] | No | No | No | No | [Yes][GC01] | No |

### 139 · Wrong move replacement sound

**Base** · [H22] · [Comparison · Medium · 3.20/10](owasp.md#issue-139)

**Before** Forgetting an old move can play a sound from the wrong bank.

**In Yellow** Yellow selects the intended sound bank and restores the previous one.

#### Developer mistake

The original sound call assumed the needed audio bank was already active.

| Local | Archive | Red/Blue | TCRF | Bulbapedia | Serebii | Smogon | Glitch City | Static Yellow |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| No | No | [Yes][H22] | No | No | No | No | No | No |

### 140 · Trainer healing leaves an obsolete HUD

**Protected** · [CWE-684] · [H25], [SY140] · [Medium · 4.35/10](owasp.md#issue-140)

**Before** An opponent can recover HP or lose a status while its display still shows the old condition.

**After** The HUD refreshes after either kind of treatment.

#### Developer mistake

The item changed the record without redrawing the affected fields.

| Local | Archive | Red/Blue | TCRF | Bulbapedia | Serebii | Smogon | Glitch City | Static Yellow |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| No | No | [Yes][H25] | No | No | No | No | No | [Yes][SY140] |

### 141 · Cinnabar shore inherits encounters

**Base** · [H27], [W23], [B42], [B43], [GC01], [GC02], [SY141] · [Comparison · Critical · 7.25/10](owasp.md#issue-141)

**Before** Coastal water can produce Pokémon from another area, including Safari encounters or data left by the catching tutorial.

**In Yellow** Yellow samples the lower-left tile and uses the appropriate encounter terrain.

#### Developer mistake

An inconsistent tile test allowed a shore encounter to use stale land encounter data.

| Local | Archive | Red/Blue | TCRF | Bulbapedia | Serebii | Smogon | Glitch City | Static Yellow |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| No | No | [Yes][H27] | No | [Yes][W23] | No | No | [Yes][GC02] | [Yes][SY141] |

### 142 · Decorative forest grass

**Base** · [H28], [GC01] · [Comparison · Low · 3.30/10](owasp.md#issue-142)

**Before** Some forest grass can appear to have a different encounter rule from the adjoining patch.

**In Yellow** Yellow tests the grass tile beside the decoration.

#### Developer mistake

The earlier sampling point could select the decorative part of a grass block.

| Local | Archive | Red/Blue | TCRF | Bulbapedia | Serebii | Smogon | Glitch City | Static Yellow |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| No | No | [Yes][H28] | No | No | No | No | [Yes][GC01] | No |

### 143 · Adding to a full item stack

**Base** · [H30], [GC01] · [Comparison · Medium · 4.70/10](owasp.md#issue-143)

**Before** An attempt to add to a stack of 99 can scan beyond the last entry.

**In Yellow** Yellow checks the list terminator and the patch also validates quantities.

#### Developer mistake

The earlier search could continue past the end when a matching stack was full.

| Local | Archive | Red/Blue | TCRF | Bulbapedia | Serebii | Smogon | Glitch City | Static Yellow |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| No | No | [Yes][H30] | No | No | No | No | [Yes][GC01] | No |

### 144 · Instant text after the Bike Shop

**Base** · [H31], [G25], [GC01] · [Comparison · Medium · 4.75/10](owasp.md#issue-144)

**Before** Leaving the bicycle offer can make unrelated dialogue print instantly.

**In Yellow** Yellow clears fast text on either exit.

#### Developer mistake

A temporary text-speed override survived a menu exit.

| Local | Archive | Red/Blue | TCRF | Bulbapedia | Serebii | Smogon | Glitch City | Static Yellow |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| No | No | [Yes][H31] | No | [Yes][G25] | No | No | [Yes][GC01] | No |

### 145 · Sign on the Route 16 boundary

**Protected** · [CWE-684] · [H32], [GC01], [GC11], [SY145] · [Low · 3.05/10](owasp.md#issue-145)

**Before** Reading the sign from Route 17 can display unrelated text.

**After** Both approaches show the Route 16 sign.

#### Developer mistake

The neighboring map had a sign event without the corresponding text pointer.

| Local | Archive | Red/Blue | TCRF | Bulbapedia | Serebii | Smogon | Glitch City | Static Yellow |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| No | No | [Yes][H32] | No | No | No | No | [Yes][GC11] | [Yes][SY145] |

### 146 · Jump lands on a person

**Protected** · [CWE-754], [CWE-362] · [H35], [W35], [GC01], [GC38], [SY146] · [Low · 3.35/10](owasp.md#issue-146)

**Before** A ledge jump can put the player on the same square as an NPC.

**After** An occupied destination prevents the jump and walkers wait during the two steps.

#### Developer mistake

Scripted jumps skipped ordinary collision checks and left time for another sprite to enter.

[ledges.asm L42](../engine/overworld/ledges.asm#L42) · [movement.asm L184](../engine/overworld/movement.asm#L184)

| Local | Archive | Red/Blue | TCRF | Bulbapedia | Serebii | Smogon | Glitch City | Static Yellow |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| No | No | [Yes][H35] | No | [Yes][W35] | No | No | [Yes][GC38] | [Yes][SY146] |

### 147 · Bicycle music after a fall

**Protected** · [CWE-459] · [H36], [W29], [GC01], [GC05], [SY147] · [Medium · 3.45/10](owasp.md#issue-147)

**Before** Walking after a fall can sound like riding the bicycle.

**After** The patch ends bicycle music when the ride ends. Yellow also restores map music on dungeon warps.

#### Developer mistake

The falling path could clear the riding state before updating the soundtrack.

| Local | Archive | Red/Blue | TCRF | Bulbapedia | Serebii | Smogon | Glitch City | Static Yellow |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| No | No | [Yes][H36] | No | [Yes][W29] | No | No | [Yes][GC05] | [Yes][SY147] |

<a name="148--escape-rope-faces-the-wrong-way"></a>
<a name="266--letters-replace-the-player-during-an-escape"></a>

### 148 · Escape spins show wrong directions or letters

**Protected** · [CWE-688] · [H37], [GC19], [GC01] · [148 · Medium · 3.10/10](owasp.md#issue-148)

**Before** During Dig, Teleport or an Escape Rope departure, the player can spin in the wrong direction. On a monochrome Game Boy, a flipped block of letters can briefly replace the player ([266 · Low · 2.90/10](owasp.md#issue-266)).

**After** The [departure](../engine/overworld/player_animations.asm#L120) and [arrival](../engine/overworld/player_animations.asm#L95) spins use the intended standing images. The [test](../tests/review.py#L1405) checks all five steps of both spins with each value of the Super Game Boy flag.

#### Developer mistake

The callers left HL pointing to the frame delay instead of the direction list. A delay of three selected a walking frame whose tiles the menu had reused for letters.

| Local | Archive | Red/Blue | TCRF | Bulbapedia | Serebii | Smogon | Glitch City | Static Yellow |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| No | No | [Yes][H37] | No | No | No | No | [Yes][GC19] | No |

### 149 · Itemfinder misses coordinate zero

**Latent** · [CWE-193] · [H38], [SY149] · [Provisional · Low · 2.55/10](owasp.md#issue-149)

**Before** A hidden item on the top or left boundary would fall outside the search.

**Exposure and remedy** Include zero when clamping the search. Current hidden items avoid that coordinate and coins use another table.

#### Developer mistake

The lower limit clips a valid zero coordinate.

| Local | Archive | Red/Blue | TCRF | Bulbapedia | Serebii | Smogon | Glitch City | Static Yellow |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| No | No | [Yes][H38] | No | No | No | No | No | [Yes][SY149] |

### 150 · Asymmetric NPC roaming

**Latent** · CWE pending verification · [H39], [GC01], [GC01k], [SY150] · [Provisional · Low · 2.50/10](owasp.md#issue-150)

**Before** A walker can have a different range on opposite sides of its origin.

**Exposure and remedy** Yellow removes the upward lock. A symmetric range would need a specified radius.

#### Developer mistake

The positive and negative displacement tests use different limits.

| Local | Archive | Red/Blue | TCRF | Bulbapedia | Serebii | Smogon | Glitch City | Static Yellow |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| No | No | [Yes][H39] | No | No | No | No | [Yes][GC01k] | [Yes][SY150] |

### 151 · NPC vanishes on the screen edge

**Protected** · [CWE-193] · [H40] · [Medium · 3.35/10](owasp.md#issue-151)

**Before** A sprite disappears a tile early on the bottom or right.

**After** The final visible row and column still render.

#### Developer mistake

An inclusive screen edge was treated as the first invisible position.

| Local | Archive | Red/Blue | TCRF | Bulbapedia | Serebii | Smogon | Glitch City | Static Yellow |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| No | No | [Yes][H40] | No | No | No | No | No | No |

### 152 · NPC pauses for 256 ticks

**Protected** · [CWE-191] · [H41], [GC01k], [SY152] · [Low · 2.75/10](owasp.md#issue-152)

**Before** A walker with no delay left can wait a full timer cycle.

**After** A zero timer expires immediately.

#### Developer mistake

Decrementing zero wrapped the timer to 255.

[movement.asm L352](../engine/overworld/movement.asm#L352)

| Local | Archive | Red/Blue | TCRF | Bulbapedia | Serebii | Smogon | Glitch City | Static Yellow |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| No | No | [Yes][H41] | No | No | No | No | [Yes][GC01k] | [Yes][SY152] |

<a name="269--holding-a-at-binoculars-stops-walkers"></a>

### 153 · Wrong side of the binoculars

**Protected** · [CWE-684] · [H43], [GC01], [GC44] · [153 · Medium · 3.15/10](owasp.md#issue-153)

**Before** Using gatehouse binoculars from the side or back can leave the player without a message. Holding A then makes nearby walkers appear frozen ([269 · Low · 2.75/10](owasp.md#issue-269)).

**After** All five gates show the TV’s wrong-side message. In the Route 16 gate, walkers paused during dialogue and resumed after dismissal in both v1.1 builds.

#### Developer mistake

The [gate script](../scripts/Route12Gate2F.asm#L68) skipped the message unless the player faced up. The text routine still [waited for A to be released](../home/text_script.asm#L133). The script now uses a local text pointer to display the message and follows the usual dismissal rules.

| Local | Archive | Red/Blue | TCRF | Bulbapedia | Serebii | Smogon | Glitch City | Static Yellow |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| No | No | [Yes][H43] | No | No | No | No | [Yes][GC44] | No |

### 154 · Trainer result strings alias

**Protected** · [CWE-688] · [H44], [SY154] · [Low · 2.95/10](owasp.md#issue-154)

**Before** A battle can use the same line for two different outcomes.

**After** Each result retains its own dialogue address.

#### Developer mistake

The second text lookup overwrote the register holding the first result.

[trainers.asm L109](../home/trainers.asm#L109)

| Local | Archive | Red/Blue | TCRF | Bulbapedia | Serebii | Smogon | Glitch City | Static Yellow |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| No | No | [Yes][H44] | No | No | No | No | No | [Yes][SY154] |

### 155 · Oversized sprites damage the Hall of Fame

**Protected** · [CWE-787] · [H48], [G02], [GC61] · [Medium · 5.60/10](owasp.md#issue-155)

**Before** Decoding oversized graphics can overwrite the championship record in adjacent save memory.

**After** Each dimension is restricted to one through seven tiles for the shared decoder.

#### Developer mistake

The decoder trusted image dimensions without checking its SRAM allocation.

| Local | Archive | Red/Blue | TCRF | Bulbapedia | Serebii | Smogon | Glitch City | Static Yellow |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| No | No | [Yes][H48] | No | [Yes][G02] | No | No | [Yes][GC61] | No |

### 156 · Strength smoke changes another sprite

**Protected** · [CWE-193] · [H50], [SY156] · [Low · 2.60/10](owasp.md#issue-156)

**Before** Moving a boulder can change a neighboring sprite’s appearance.

**After** The vertical adjustment writes only to each smoke sprite’s Y coordinate. At 112 or above, it writes 160 to hide the sprite.

#### Developer mistake

A backward step reached the preceding sprite’s attributes. Removing that step alone left `ld [hli], a` advancing the pointer to X. The loop now advances only by `OBJ_SIZE`, keeping it on Y for all four sprites.

| Local | Archive | Red/Blue | TCRF | Bulbapedia | Serebii | Smogon | Glitch City | Static Yellow |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| No | No | [Yes][H50] | No | No | No | No | No | [Yes][SY156] |

### 157 · Surf through a blocking sprite

**Base** · [H52], [SY157] · [Comparison · Medium · 4.60/10](owasp.md#issue-157)

**Before** A water move can overlap a person or object.

**In Yellow** Yellow takes the collision path when a sprite blocks the tile.

#### Developer mistake

The water path could ignore an occupied destination.

| Local | Archive | Red/Blue | TCRF | Bulbapedia | Serebii | Smogon | Glitch City | Static Yellow |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| No | No | [Yes][H52] | No | No | No | No | No | [Yes][SY157] |

### 238 · Walking on a water square

**Protected** · [CWE-697] · [W48], [GC01], [GC70] · [Low · 4.00/10](owasp.md#issue-238)

**Before** Using Surf again while facing occupied land to the right could switch the player to walking on water. The [Route 12 test](../tests/review.py#L1300) reproduced this in international Yellow at (13, 35), facing the [TM Pay Day pickup](../data/maps/objects/Route12.asm#L35).

**After** The player keeps surfing if the landing is occupied. After collecting the TM, the same command starts the step onto land.

#### Developer mistake

The [Start menu](../engine/menus/draw_start_menu.asm#L5) can [hide the sprite](../engine/overworld/movement.asm#L494) from the [visibility check](../home/overworld.asm#L1148). Surf switched to walking before the sprite reappeared and blocked the step. The [landing check](../engine/items/item_effects.asm#L827) now also checks map positions and skips objects that have been removed. Entry 064 covers direction after loading and 157 covers movement on water.

| Local | Archive | Red/Blue | TCRF | Bulbapedia | Serebii | Smogon | Glitch City | Static Yellow |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| No | No | No | No | [Yes][W48] | No | No | [Yes][GC70] | No |

### 158 · Slot graphics read past their end

**Protected** · [CWE-126] · [H54], [SY158] · [Medium · 3.15/10](owasp.md#issue-158)

**Before** Opening the slots can copy unrelated graphics data.

**After** Both video memory destinations receive exactly 24 tiles.

#### Developer mistake

The transfer count exceeded the available tile data.

| Local | Archive | Red/Blue | TCRF | Bulbapedia | Serebii | Smogon | Glitch City | Static Yellow |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| No | No | [Yes][H54] | No | No | No | No | No | [Yes][SY158] |

### 159 · Lucky machine misses the first seven

**Protected** · [CWE-570] · [T243], [H55], [GC01], [SY159] · [Low · 3.05/10](owasp.md#issue-159)

**Before** The first reel ignores a seven during its special stop check.

**After** The reel recognizes the seven.

#### Developer mistake

The branch tested carry where only an equality test could succeed.

| Local | Archive | Red/Blue | TCRF | Bulbapedia | Serebii | Smogon | Glitch City | Static Yellow |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| No | No | [Yes][H55] | [Yes][T243] | No | No | No | [Yes][GC01] | [Yes][SY159] |

### 160 · Lucky machine stops on the wrong pair

**Protected** · [CWE-670], [CWE-697] · [T243], [H56], [SY160] · [Low · 3.05/10](owasp.md#issue-160)

**Before** In seven and bar mode, the second reel can miss a matching pair of bars or stop on a lone seven or bar.

**After** Bonus mode seeks matching sevens or bars.

#### Developer mistake

The search returned on the first ordinary match even if a later pair qualified. When no pair matched, the stop check still examined the bottom symbol of the second reel.

| Local | Archive | Red/Blue | TCRF | Bulbapedia | Serebii | Smogon | Glitch City | Static Yellow |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| No | No | [Yes][H56] | [Yes][T243] | No | No | No | No | [Yes][SY160] |

### 161 · Forty hidden coins pay twenty

**Protected** · [CWE-670] · [H57], [W05], [SY161] · [High · 5.00/10](owasp.md#issue-161)

**Before** The bag gains half the announced number of coins.

**After** The pickup awards 40 and the other denominations retain their values.

#### Developer mistake

The 40-coin event took the 20-coin award path.

[hidden_items.asm L85](../engine/events/hidden_items.asm#L85)

| Local | Archive | Red/Blue | TCRF | Bulbapedia | Serebii | Smogon | Glitch City | Static Yellow |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| No | No | [Yes][H57] | No | [Yes][W05] | No | No | No | [Yes][SY161] |

### 162 · Intro star count

**Protected** · [CWE-682] · [H58], [SY162] · [Note · 3.10/10](owasp.md#issue-162)

**Before** The opening animation counts stars that are outside the display.

**After** It processes the four visible stars.

#### Developer mistake

The loop included two off-screen entries in the active count.

| Local | Archive | Red/Blue | TCRF | Bulbapedia | Serebii | Smogon | Glitch City | Static Yellow |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| No | No | [Yes][H58] | No | No | No | No | No | [Yes][SY162] |

### 163 · Healing monitor copies an extra tile

**Protected** · [CWE-126] · [H59], [SY163] · [Medium · 3.45/10](owasp.md#issue-163)

**Before** The healing display can pick up data past the monitor graphic.

**After** It copies the two supplied tiles.

#### Developer mistake

The transfer requested three tiles from a two-tile source.

| Local | Archive | Red/Blue | TCRF | Bulbapedia | Serebii | Smogon | Glitch City | Static Yellow |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| No | No | [Yes][H59] | No | No | No | No | No | [Yes][SY163] |

### 164 · TM and HM names change on selection

**Protected** · [CWE-665], [CWE-843] · [H60], [SY164] · [Medium · 4.15/10](owasp.md#issue-164)

**Before** A machine can display the right name in a list and the wrong name when selected.

**After** Selection and display use the same item naming rules.

#### Developer mistake

Selection reused a stale list type and the lookup interpreted IDs from other lists as machines.

[list_menu.asm L149](../home/list_menu.asm#L149) · [names2.asm L43](../home/names2.asm#L43)

| Local | Archive | Red/Blue | TCRF | Bulbapedia | Serebii | Smogon | Glitch City | Static Yellow |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| No | No | [Yes][H60] | No | No | No | No | No | [Yes][SY164] |

### 165 · Naming screen ED graphic

**Base** · [H62] · [Comparison · Low · 2.95/10](owasp.md#issue-165)

**Before** The ED tile can disappear on an emulator that handles the original cartridge’s bank-zero selection incorrectly.

**In Yellow** Yellow copies the graphic during HBlank.

#### Developer mistake

Red and Blue request bank zero, which selects bank one on the original cartridge. The tile displays correctly there.

| Local | Archive | Red/Blue | TCRF | Bulbapedia | Serebii | Smogon | Glitch City | Static Yellow |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| No | No | [Yes][H62] | No | No | No | No | No | No |

### 166 · NPC movement pointer carry

**Latent** · [CWE-190] · [H64], [SY166] · [Provisional · Low · 2.95/10](owasp.md#issue-166)

**Before** A different memory layout could send a sprite update to the wrong page.

**Exposure and remedy** A full-width addition would preserve carry. The highest address here is $D4FF in all three builds.

#### Developer mistake

Only the low byte of the address is updated.

| Local | Archive | Red/Blue | TCRF | Bulbapedia | Serebii | Smogon | Glitch City | Static Yellow |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| No | No | [Yes][H64] | No | No | No | No | No | [Yes][SY166] |

### 167 · Misaligned collision pair scan

**Protected** · [CWE-193] · [H65] · [Low · 4.00/10](owasp.md#issue-167)

**Before** The engine can treat portions of adjacent tile pairs as a match.

**After** Each failed comparison advances to the next complete pair.

#### Developer mistake

A failed first comparison left the scanner on the second byte of the same pair.

| Local | Archive | Red/Blue | TCRF | Bulbapedia | Serebii | Smogon | Glitch City | Static Yellow |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| No | No | [Yes][H65] | No | No | No | No | No | No |

### 168 · Oak walks into a wall

**Unverified** · CWE pending verification · [H68], [GC01], [GC01i] · [Provisional · Medium · 4.10/10](owasp.md#issue-168)

**Before** An escort can reportedly continue after missing the lab entrance. The [related account][GC01i] describes the player getting stuck after a walker disrupts the escort (021). It does not establish that Oak misses the warp in Yellow.

**Expected behavior** The player should enter the lab before the next scene starts. Yellow uses a different opening.

#### Developer mistake

The script checks movement completion without confirming the warp. A missed warp in Yellow remains unconfirmed.

| Local | Archive | Red/Blue | TCRF | Bulbapedia | Serebii | Smogon | Glitch City | Static Yellow |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| No | No | [Yes][H68] | No | No | No | No | [Yes][GC01i] | No |

### 169 · Faint and trainer sprites tear

**Protected** · [CWE-662] · [H69], [SY169] · [Low · 2.90/10](owasp.md#issue-169)

**Before** A sprite can appear split while moving off screen.

**After** Both slides suspend background transfers while shifting the rows.

#### Developer mistake

The display transfer could observe a partially updated picture.

| Local | Archive | Red/Blue | TCRF | Bulbapedia | Serebii | Smogon | Glitch City | Static Yellow |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| No | No | [Yes][H69] | No | No | No | No | No | [Yes][SY169] |

### 170 · Final slide tile disappears

**Protected** · [CWE-193] · [H70], [SY170] · [Medium · 3.10/10](owasp.md#issue-170)

**Before** Part of the opponent vanishes early during the slide.

**After** The last enemy tile stays visible for its full interval. Yellow already handles the player edge.

#### Developer mistake

The boundary comparison excluded tile $30.

| Local | Archive | Red/Blue | TCRF | Bulbapedia | Serebii | Smogon | Glitch City | Static Yellow |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| No | No | [Yes][H70] | No | No | No | No | No | [Yes][SY170] |

### 171 · Incomplete sprites during VBlank

**Base** · [H72] · [Comparison · Low · 2.60/10](owasp.md#issue-171)

**Before** A display interrupt can copy incomplete sprite data.

**In Yellow** Yellow defers the copy while the updater marks work in progress.

#### Developer mistake

The earlier transfer did not distinguish a complete frame from one under construction.

| Local | Archive | Red/Blue | TCRF | Bulbapedia | Serebii | Smogon | Glitch City | Static Yellow |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| No | No | [Yes][H72] | No | No | No | No | No | No |

### 172 · Trainer Card transition on a replacement LCD

**Unverified** · CWE pending verification · [H73], [GC01], [GC66] · [Provisional · Low · 1.75/10](owasp.md#issue-172)

**Before** A modified monochrome display reportedly shows a bad transition. [Glitch City][GC66] also reports brief badge graphics and stray text tiles on an original Game Boy, including Yellow.

**Expected behavior** The card should settle cleanly. Neither display has been tested here.

#### Developer mistake

A display delay has been suggested. The timing requirement has not been established.

| Local | Archive | Red/Blue | TCRF | Bulbapedia | Serebii | Smogon | Glitch City | Static Yellow |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| No | No | [Yes][H73] | No | No | No | No | [Yes][GC66] | No |

### 173 · Opponent Double-Edge points the wrong way

**Protected** · [CWE-684] · [H74] · [Medium · 3.15/10](owasp.md#issue-173)

**Before** The opponent’s attack effect travels in the wrong orientation.

**After** The opponent animation flips both axes.

#### Developer mistake

The transformation applied only part of the required reflection.

| Local | Archive | Red/Blue | TCRF | Bulbapedia | Serebii | Smogon | Glitch City | Static Yellow |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| No | No | [Yes][H74] | No | No | No | No | No | No |

### 174 · Sprite 15 turns after dialogue

**Base** · [H75] · [Comparison · Low · 2.90/10](owasp.md#issue-174)

**Before** Speaking to someone can also change a different sprite’s facing.

**In Yellow** Yellow omits the affected helper.

#### Developer mistake

The earlier facing update touched an unrelated sprite slot.

| Local | Archive | Red/Blue | TCRF | Bulbapedia | Serebii | Smogon | Glitch City | Static Yellow |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| No | No | [Yes][H75] | No | No | No | No | No | No |

### 175 · Pewter guide exits from the wrong square

**Protected** · [CWE-682] · [H76], [SY175] · [Low · 3.05/10](owasp.md#issue-175)

**Before** The guide appears offset during his departure.

**After** His exit starts one square to the right of the player.

#### Developer mistake

The initial horizontal coordinate did not match the scripted positions.

[PewterCity.asm L135](../scripts/PewterCity.asm#L135)

| Local | Archive | Red/Blue | TCRF | Bulbapedia | Serebii | Smogon | Glitch City | Static Yellow |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| No | No | [Yes][H76] | No | No | No | No | No | [Yes][SY175] |

### 176 · Oak’s Lab music timing

**Unverified** · CWE pending verification · [H78], [GC01], [GC55], [SY176] · [Provisional · Low · 2.15/10](owasp.md#issue-176)

**Before** Music can reportedly start incorrectly during the lab sequence.

**Expected behavior** Playback should start reliably across frame boundaries. A timing replay is still needed.

#### Developer mistake

The flag clear immediately precedes playback. An interrupt-related cause remains unconfirmed.

| Local | Archive | Red/Blue | TCRF | Bulbapedia | Serebii | Smogon | Glitch City | Static Yellow |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| No | No | [Yes][H78] | No | No | No | No | [Yes][GC55] | [Yes][SY176] |

### 177 · Hidden item jingle during a fade

**Unverified** · CWE pending verification · [H79], [GC01], [SY177] · [Provisional · Low · 2.00/10](owasp.md#issue-177)

**Before** A pickup sound may be lost during a music transition.

**Expected behavior** The pickup should remain audible if these events can coincide.

#### Developer mistake

The sound call lacks a fade check. Reachable overlap has not been demonstrated.

| Local | Archive | Red/Blue | TCRF | Bulbapedia | Serebii | Smogon | Glitch City | Static Yellow |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| No | No | [Yes][H79] | No | No | No | No | [Yes][GC01] | [Yes][SY177] |

### 178 · Upward pitch slide jumps

**Protected** · [CWE-682] · [H80] · [Low · 2.95/10](owasp.md#issue-178)

**Before** A rising note can miss the intended pitch when crossing a byte boundary.

**After** Pitch changes follow the full difference between the two notes.

#### Developer mistake

The calculation discarded a borrow before subtracting the high bytes.

| Local | Archive | Red/Blue | TCRF | Bulbapedia | Serebii | Smogon | Glitch City | Static Yellow |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| No | No | [Yes][H80] | No | No | No | No | No | No |

### 179 · Articuno and museum cries

**Unverified** · CWE pending verification · [H81], [W30], [GC01], [SY179] · [Provisional · Low · 2.45/10](owasp.md#issue-179)

**Before** A binocular or museum popup reportedly omits or interrupts a cry.

**Expected behavior** The intended sound should complete. The binocular report is version-specific and local playback needs checking.

#### Developer mistake

The cry precedes one popup and the shared display does not explicitly play a fossil cry. The cause is unresolved.

| Local | Archive | Red/Blue | TCRF | Bulbapedia | Serebii | Smogon | Glitch City | Static Yellow |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| No | No | [Yes][H81] | No | [Yes][W30] | No | No | [Yes][GC01] | [Yes][SY179] |

### 180 · Incorrect cry in Oak’s introduction

**Base** · [H82], [G20], [GC01] · [Comparison · Medium · 4.10/10](owasp.md#issue-180)

**Before** The introductory Nidorino in the older games sounds like another species.

**In Yellow** Yellow introduces Pikachu and avoids that sequence.

#### Developer mistake

The earlier script paired a sprite with another species’ sound.

| Local | Archive | Red/Blue | TCRF | Bulbapedia | Serebii | Smogon | Glitch City | Static Yellow |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| No | No | [Yes][H82] | No | [Yes][G20] | No | No | [Yes][GC01] | No |

### 181 · Oak’s overlapping instructions

**Base** · [H83], [W45], [SY181] · [Comparison · Medium · 3.75/10](owasp.md#issue-181)

**Before** Part of the Poké Ball tutorial can overwrite text already on screen.

**In Yellow** Yellow advances both lines correctly.

#### Developer mistake

The original text did not advance before printing the next instruction.

| Local | Archive | Red/Blue | TCRF | Bulbapedia | Serebii | Smogon | Glitch City | Static Yellow |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| No | No | [Yes][H83] | No | [Yes][W45] | No | No | No | [Yes][SY181] |

### 182 · Misleading trade evolution text

**Base** · [H84], [GC01], [GC20] · [Comparison · Medium · 4.10/10](owasp.md#issue-182)

**Before** Dialogue can promise an evolution the trade does not produce.

**In Yellow** Yellow avoids the inaccurate promise.

#### Developer mistake

The wording assumed the traded Pokémon would evolve.

| Local | Archive | Red/Blue | TCRF | Bulbapedia | Serebii | Smogon | Glitch City | Static Yellow |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| No | No | [Yes][H84] | No | No | No | No | [Yes][GC20] | No |

### 183 · Route 8 chemistry abbreviation

**Choice** · [H85] · [Comparison · Note · 3.25/10](owasp.md#issue-183)

**Before** A trainer uses abbreviated chemistry wording.

**Decision** The existing wording stays as requested.

#### Developer mistake

The concern is editorial. No control-flow or data error was identified.

| Local | Archive | Red/Blue | TCRF | Bulbapedia | Serebii | Smogon | Glitch City | Static Yellow |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| No | No | [Yes][H85] | No | No | No | No | No | No |

### 184 · No lucky machine

**Protected** · [CWE-129] · [T243], [H86], [SY184] · [Low · 3.35/10](owasp.md#issue-184)

**Before** Entering the Game Corner can award the bonus to an unusable seat.

**After** Every possible byte selects one of 25 playable machines.

#### Developer mistake

The roll and the one-based machine identifiers used different ranges.

| Local | Archive | Red/Blue | TCRF | Bulbapedia | Serebii | Smogon | Glitch City | Static Yellow |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| No | No | [Yes][H86] | [Yes][T243] | No | No | No | No | [Yes][SY184] |

### 185 · Route 8 guard faces the wrong way

**Base** · [H87] · [Comparison · Medium · 3.20/10](owasp.md#issue-185)

**Before** The player can face away while talking to the guard.

**In Yellow** Yellow turns the player toward the guard.

#### Developer mistake

The scene selected an inconsistent facing direction.

| Local | Archive | Red/Blue | TCRF | Bulbapedia | Serebii | Smogon | Glitch City | Static Yellow |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| No | No | [Yes][H87] | No | No | No | No | No | No |

### 186 · Trapped in Mr. Fuji’s house

**Protected** · [CWE-665] · [H90], [GC01], [GC42] · [High · 6.50/10](owasp.md#issue-186)

**Before** The rescue warp can leave the exit unusable.

**After** The player can leave after the rescue.

#### Developer mistake

The special entry path omitted the flag set by normal arrival.

| Local | Archive | Red/Blue | TCRF | Bulbapedia | Serebii | Smogon | Glitch City | Static Yellow |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| No | No | [Yes][H90] | No | No | No | No | [Yes][GC42] | No |

### 187 · Tower rival reads extra coordinates

**Protected** · [CWE-125] · [H91], [SY187] · [Low · 3.35/10](owasp.md#issue-187)

**Before** The second-floor rival script can interpret following instructions as player positions.

**After** Only the two listed positions qualify.

#### Developer mistake

The coordinate list lacked its required $FF terminator.

[PokemonTower2F.asm L62](../scripts/PokemonTower2F.asm#L62)

| Local | Archive | Red/Blue | TCRF | Bulbapedia | Serebii | Smogon | Glitch City | Static Yellow |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| No | No | [Yes][H91] | No | No | No | No | No | [Yes][SY187] |

### 188 · Mt. Moon battles stay disabled

**Base** · [H92], [SY188] · [Comparison · Medium · 5.65/10](owasp.md#issue-188)

**Before** Leaving during the fossil sequence can suppress later encounters.

**In Yellow** Yellow clears the suppression on Fly and dungeon arrivals, including Dig and Escape Rope.

#### Developer mistake

An interrupted event could bypass its usual cleanup.

| Local | Archive | Red/Blue | TCRF | Bulbapedia | Serebii | Smogon | Glitch City | Static Yellow |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| No | No | [Yes][H92] | No | No | No | No | No | [Yes][SY188] |

### 189 · Holding A keeps the save dialog open

**Choice** · [H94], [G21], [GC01], [SY189] · [Comparison · Note · 3.70/10](owasp.md#issue-189)

**Before** The confirmation remains visible until the button is released.

**Decision** Release-to-close remains as requested.

#### Developer mistake

The dialog waits for button release by design. No defect was established.

| Local | Archive | Red/Blue | TCRF | Bulbapedia | Serebii | Smogon | Glitch City | Static Yellow |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| No | No | [Yes][H94] | No | [Yes][G21] | No | No | [Yes][GC01] | [Yes][SY189] |

### 257 · Marsh and Volcano Badges play part of a ball effect

**Changed** · [CWE-684] · `139a28ff` · [Medium · 3.50/10](owasp.md#issue-257)

**Before** Sabrina and Blaine request the key item sound while the battle sound bank is active. That ID falls inside the ball effect.

**After** Both awards use the same battle-bank level-up cue as Giovanni’s Earth Badge. This choice keeps the victory music active.

#### Developer mistake

[Trainer victory](../engine/battle/core.asm#L1038) prints the end-of-battle text before restoring overworld audio. The [Saffron](../scripts/SaffronGym.asm#L144) and [Cinnabar](../scripts/CinnabarGym.asm#L299) scripts selected a sound by its overworld meaning. The regression checks the assembled commands. Playback was not assessed by ear.

### 262 · Copyright screen copies an extra tile

**Protected** · [CWE-193] · `3a5d7ec0` · [Note · 3.10/10](owasp.md#issue-262)

**Before** The copyright screen requests 30 tiles, including the first tile of the following text box graphics.

**After** The transfer stops after the 29 tiles at $60–$7C. No visible difference was observed in the opening comparison.

#### Developer mistake

[The copy length](../engine/movie/title.asm#L254) included an extra 16 bytes beyond the start of the next graphics block.

### 263 · Perfect pitch loses the high byte increment

**Protected** · [CWE-682] · `d38cf528` · [Low · 2.40/10](owasp.md#issue-263)

**Before** With perfect pitch enabled, the frequency adjustment can turn $01FF into $0100.

**After** The full register pair increments to $0200. With the flag clear, the frequency is unchanged.

#### Developer mistake

[The audio engine](../audio/engine_1.asm#L841) tested carry after an eight-bit increment that leaves carry unchanged. The test supplies boundary frequencies directly. The historical note reports no known affected note in the game.

### 265 · Scrambled tiles on entering the Trade Center

**Changed** · [CWE-665] · [GC01], [GC07] · [Low · 1.90/10](owasp.md#issue-265)

**Before** The two sides of the room can briefly swap places with stray tiles between them as the Trade Center loads.

**After** Both hardware scroll registers now match the new map origin before the LCD turns on. In PyBoy, both arrival positions in the Trade Center and Colosseum started at zero after entering with scroll offsets of 160 pixels horizontally and 48 vertically.

#### Developer mistake

[Map setup](../home/overworld.asm#L2073) cleared the software scroll values but left the previous offsets in the display registers until [VBlank](../home/vblank.asm#L16). The first frame could wrap through unused background tiles. The test used the room warp data directly. Two linked consoles still need a visual check.

| Local | Archive | Red/Blue | TCRF | Bulbapedia | Serebii | Smogon | Glitch City | Static Yellow |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| — | — | — | — | — | — | — | [Yes][GC07] | — |

### 267 · Game Freak logo flickers during the star animation

**Changed** · [CWE-684] · [GC25] · [Medium · 3.10/10](owasp.md#issue-267)

**Before** Part of the lettering can disappear as the star crosses the logo. The star can also change color on Super Game Boy.

**After** The [intro](../engine/movie/splash.asm#L32) draws the lettering on the background while the star passes, then restores the sprites for the flash. The final A and K stayed visible throughout the crossing in both monochrome and color PyBoy runs. The reported Super Game Boy tint remains untested.

#### Developer mistake

The ten letter positions already used every available sprite on their scanlines. Two more sprites from the star displaced the last two letters. PyBoy showed the missing pixels in both modes, including color mode despite the article’s narrower scope.

| Local | Archive | Red/Blue | TCRF | Bulbapedia | Serebii | Smogon | Glitch City | Static Yellow |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| — | — | — | — | — | — | — | [Yes][GC25] | — |

### 276 · Slot payouts interrupt the coin sound

**Changed** · [CWE-841] · [C67] · [Medium · 3.35/10](owasp.md#issue-276)

**Before** Each coin can restart the previous reward sound before it finishes.

**After** The [payout loop](../engine/slots/slot_machine.asm#L731) lets the active reward finish and preserves the four- or eight-frame coin interval.

#### Developer mistake

The loop requested the same effect on every iteration. The sound driver accepts a matching ID and resets its command pointer.

### Further leads on graphics and audio

- **Graphics and startup** · [Sprite animation state][GC13], [frame data destination][GC24], [color mode after a restart][GC28]. Separate blinking menu graphics from misplaced battle animation writes and loss of color detection after a restart.
- [Silence after a Safari timeout][GC01c] has a different trigger from the Champion music issue (029).

## Data integrity and exceptional states

### 190 · Empty stack wraps the inventory count

**Protected** · [CWE-20], [CWE-191] · [D43], [G04], [GC02], [GC09], [GC36], [GC37], [GC58] · [High · 6.10/10](owasp.md#issue-190)

**Before** Removing too many items can leave an empty stack or wrap a count and confuse later menus. The [item underflow speedrun route](owasp.md#speedrunning) combines this with out-of-bounds inventory access (191).

**After** The bag and PC require quantities of 1–99 and reject a debit larger than the stack before moving anything.

#### Developer mistake

Removal trusted the requested quantity and could subtract past zero.

| Local | Archive | Red/Blue | TCRF | Bulbapedia | Serebii | Smogon | Glitch City | Static Yellow |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| No | No | No | No | [Yes][G04] | No | No | [Yes][GC37] | No |

### 191 · List cursor leaves the inventory

**Protected** · [CWE-125], [CWE-129] · [D43], [GC02], [GC09], [GC21], [GC37] · [Medium · 4.35/10](owasp.md#issue-191)

**Before** A damaged count, terminator or swap position can make a list read unrelated memory.

**After** The routines validate the count, terminator and both selected positions before use.

#### Developer mistake

A cursor position or sentinel alone was treated as proof of a valid entry.

| Local | Archive | Red/Blue | TCRF | Bulbapedia | Serebii | Smogon | Glitch City | Static Yellow |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| No | No | No | No | No | No | No | [Yes][GC21] | No |

### 192 · Party list and stored Pokémon disagree

**Protected** · [CWE-20], [CWE-129] · [D44], [G06], [GC51] · [Medium · 6.10/10](owasp.md#issue-192)

**Before** Menus can name one species while the underlying record describes another.

**After** Save and transfer validation require each occupied record to match the species list. The game rejects existing mismatches.

#### Developer mistake

Checking only the outer count missed contradictions between the two representations.

| Local | Archive | Red/Blue | TCRF | Bulbapedia | Serebii | Smogon | Glitch City | Static Yellow |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| No | No | No | No | [Yes][G06] | No | No | [Yes][GC51] | No |

### 193 · Name runs into the next field

**Protected** · [CWE-170] · [D44], [GC02], [GC61] · [Low · 2.85/10](owasp.md#issue-193)

**Before** A damaged trainer or Pokémon name can display unrelated bytes.

**After** Each checked name must end inside its fixed field.

#### Developer mistake

Readers relied on a terminator that had never been verified.

| Local | Archive | Red/Blue | TCRF | Bulbapedia | Serebii | Smogon | Glitch City | Static Yellow |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| No | No | No | No | No | No | No | [Yes][GC61] | No |

### 194 · Damaged PC box becomes trusted

**Protected** · [CWE-354] · [D44], [GC23] · [High · 7.05/10](owasp.md#issue-194)

**Before** A box exchange can overwrite a good box or renew a checksum for unrelated damaged data.

**After** The incoming box is verified first and only the updated box receives a new checksum.

#### Developer mistake

The update trusted data outside the write and recomputed more checksums than it owned.

| Local | Archive | Red/Blue | TCRF | Bulbapedia | Serebii | Smogon | Glitch City | Static Yellow |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| No | No | No | No | No | No | No | [Yes][GC23] | No |

### 195 · Rejected save looks successful

**Protected** · [CWE-20], [CWE-393] · [D44] · [High · 6.10/10](owasp.md#issue-195)

**Before** The player can believe progress was saved even when validation prevented the write.

**After** The game reports rejection and preserves the earlier snapshot when validation fails before writing.

#### Developer mistake

The success message did not depend on the save result.

| Local | Archive | Red/Blue | TCRF | Bulbapedia | Serebii | Smogon | Glitch City | Static Yellow |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| No | No | No | No | No | No | No | No | No |

### 196 · Reordered save bytes escape detection

**Protected** · [CWE-354], [CWE-682] · [D44] · [High · 6.05/10](owasp.md#issue-196)

**Before** Swapping bytes can leave an ordinary additive checksum unchanged.

**After** The patched checksum rotates between additions so order affects the result. Collisions remain possible.

#### Developer mistake

A plain sum ignores byte positions.

| Local | Archive | Red/Blue | TCRF | Bulbapedia | Serebii | Smogon | Glitch City | Static Yellow |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| No | No | No | No | No | No | No | No | No |

### 197 · Missing item action

**Protected** · [CWE-129], [CWE-476] · [D45] · [Medium · 4.60/10](owasp.md#issue-197)

**Before** An unknown item can select a missing handler or an unrelated action.

**After** Item use checks the ID and the handler before dispatch. Elevator floor labels remain available.

#### Developer mistake

The code assumed every menu value identified a callable item effect.

| Local | Archive | Red/Blue | TCRF | Bulbapedia | Serebii | Smogon | Glitch City | Static Yellow |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| No | No | No | No | No | No | No | No | No |

### 198 · Invalid move disrupts the menu

**Protected** · [CWE-129] · [D45], [B32], [GC41] · [Low · 3.55/10](owasp.md#issue-198)

**Before** An unrecognized move can select data beyond the names or move table.

**After** Move lookup falls back to Struggle and the party validator rejects invalid move lists.

#### Developer mistake

Name and effect lookups trusted the move byte independently.

| Local | Archive | Red/Blue | TCRF | Bulbapedia | Serebii | Smogon | Glitch City | Static Yellow |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| No | No | No | No | [Yes][B32] | No | No | [Yes][GC41] | No |

### 199 · Invalid map script or movement

**Protected** · [CWE-129], [CWE-822] · [D45], [GC02], [GC40], [GC69] · [Medium · 5.75/10](owasp.md#issue-199)

**Before** A stale saved pointer or invalid script index can run an unrelated event or freeze movement.

**After** Map entry reloads ROM pointers and checks map, script and movement indices.

#### Developer mistake

Saved addresses and indices were accepted without checking the current table.

| Local | Archive | Red/Blue | TCRF | Bulbapedia | Serebii | Smogon | Glitch City | Static Yellow |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| No | No | No | No | No | No | No | [Yes][GC40] | No |

### 200 · Dialogue runs an unintended command

**Protected** · [CWE-94], [CWE-129] · [D45] · [High · 6.10/10](owasp.md#issue-200)

**Before** A malformed dialogue stream can select an unintended handler.

**After** Text indices are bounded and inline code requires a ROM stream.

#### Developer mistake

The interpreter trusted both the command number and the origin of the text.

| Local | Archive | Red/Blue | TCRF | Bulbapedia | Serebii | Smogon | Glitch City | Static Yellow |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| No | No | No | No | No | No | No | No | No |

### 201 · Cable transfer escapes its buffer

**Protected** · [CWE-125], [CWE-787] · [D46] · [Medium · 5.95/10](owasp.md#issue-201)

**Before** Malformed incoming link data can read or alter bytes beyond the transfer.

**After** The receiver bounds framing, decoded lengths and offsets and validates the party.

#### Developer mistake

The transfer assumed a correctly framed message and in-range offsets.

| Local | Archive | Red/Blue | TCRF | Bulbapedia | Serebii | Smogon | Glitch City | Static Yellow |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| No | No | No | No | No | No | No | No | No |

### 202 · Empty link selection

**Protected** · [CWE-129] · [D46] · [Medium · 5.20/10](owasp.md#issue-202)

**Before** A remote switch or trade can reference a nonexistent party member.

**After** Only occupied slots can participate in either action.

#### Developer mistake

The selection was used before checking it against the received party count.

| Local | Archive | Red/Blue | TCRF | Bulbapedia | Serebii | Smogon | Glitch City | Static Yellow |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| No | No | No | No | No | No | No | No | No |

### 203 · Encounter changes a bag quantity

**Unverified** · CWE pending verification · [G03], [GC36] · [Provisional · Medium · 5.20/10](owasp.md#issue-203)

**Before** An abnormal encounter can change a stack without an item transaction.

**Expected behavior** An encounter should leave inventory intact. Inventory validation alone cannot establish this for malformed encounters.

#### Developer mistake

The report suggests an out-of-range species flag. An independent path in this build remains unconfirmed.

| Local | Archive | Red/Blue | TCRF | Bulbapedia | Serebii | Smogon | Glitch City | Static Yellow |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| No | No | No | No | [Yes][G03] | No | No | [Yes][GC36] | No |

### 204 · Unexpected Rhydon

**Unverified** · CWE pending verification · [G09] · [Provisional · Medium · 4.70/10](owasp.md#issue-204)

**Before** An invalid species can become Rhydon during a state change.

**Expected behavior** Invalid saved species are rejected. In-memory conversions have not all been traced.

#### Developer mistake

The report describes fallback behavior for an unknown species. No ordinary encounter has been established.

| Local | Archive | Red/Blue | TCRF | Bulbapedia | Serebii | Smogon | Glitch City | Static Yellow |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| No | No | No | No | [Yes][G09] | No | No | No | No |

### 205 · Time Capsule eligibility mismatch

**Unverified** · CWE pending verification · [G17] · [Provisional · Medium · 4.55/10](owasp.md#issue-205)

**Before** A later-generation party can reportedly pass a transfer restriction.

**Expected behavior** Both peers should agree on eligibility. A Generation II peer is needed to verify this case.

#### Developer mistake

The local party checks do not establish what the other game accepts.

| Local | Archive | Red/Blue | TCRF | Bulbapedia | Serebii | Smogon | Glitch City | Static Yellow |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| No | No | No | No | [Yes][G17] | No | No | No | No |

### 206 · Trade evolution introduces a later move

**Unverified** · CWE pending verification · [G18], [GC01] · [Provisional · Medium · 5.30/10](owasp.md#issue-206)

**Before** An evolution on the other cartridge can introduce a move unavailable in Yellow.

**Expected behavior** Yellow rejects unknown received moves. Evolution order across versions remains untested.

#### Developer mistake

The report depends on when the peer checks moves relative to evolution.

| Local | Archive | Red/Blue | TCRF | Bulbapedia | Serebii | Smogon | Glitch City | Static Yellow |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| No | No | No | No | [Yes][G18] | No | No | [Yes][GC01] | No |

### 207 · Route 6 enters the wrong event

**Unverified** · CWE pending verification · [W01] · [Provisional · Medium · 4.50/10](owasp.md#issue-207)

**Before** An interrupted trainer sequence can lead to an unrelated Route 6 event.

**Expected behavior** A normal map entry should start with no pending encounter. The general cancellation guard exists but this variation needs a replay.

#### Developer mistake

An inherited trainer script is a candidate. The exact event transition is unconfirmed.

| Local | Archive | Red/Blue | TCRF | Bulbapedia | Serebii | Smogon | Glitch City | Static Yellow |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| No | No | No | No | [Yes][W01] | No | No | No | No |

### 208 · Walking through solid tiles

**Unverified** · CWE pending verification · [W15], [GC30], [GC54], [GC71] · [Provisional · High · 6.60/10](owasp.md#issue-208)

**Before** Several unrelated interruptions can reportedly leave collision checks disabled.

**Expected behavior** Ordinary walking should resume with normal collision checks after each interruption.

#### Developer mistake

The source groups multiple entry states. No single missing check explains every case.

| Local | Archive | Red/Blue | TCRF | Bulbapedia | Serebii | Smogon | Glitch City | Static Yellow |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| No | No | No | No | [Yes][W15] | No | No | [Yes][GC71] | No |

### 209 · Shop inventory changes after a malformed name

**Unverified** · CWE pending verification · [W16], [GC72] · [Provisional · Medium · 3.55/10](owasp.md#issue-209)

**Before** A damaged item name can appear to change which goods are offered.

**Expected behavior** The bag rejects invalid item IDs. Shop stock should remain independent of damaged names.

#### Developer mistake

A text overrun is suspected. The specific shop path has not been reproduced.

| Local | Archive | Red/Blue | TCRF | Bulbapedia | Serebii | Smogon | Glitch City | Static Yellow |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| No | No | No | No | [Yes][W16] | No | No | [Yes][GC72] | No |

### 210 · NPCs copy the player’s image

**Unverified** · CWE pending verification · [W31] · [Provisional · Low · 2.00/10](owasp.md#issue-210)

**Before** A gate entered outside its normal path can display the player graphic on other characters.

**Expected behavior** Each NPC should retain its own image. Normal gate entry has no confirmed failure.

#### Developer mistake

The report depends on bypassing the gate wall. The exact sprite initialization error is unknown.

| Local | Archive | Red/Blue | TCRF | Bulbapedia | Serebii | Smogon | Glitch City | Static Yellow |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| No | No | No | No | [Yes][W31] | No | No | No | No |

### 211 · Saving on a cut tree

**Unverified** · CWE pending verification · [W32], [GC01], [GC62] · [Provisional · Medium · 4.20/10](owasp.md#issue-211)

**Before** Reloading on a cleared square can put the player on a restored tree.

**Expected behavior** A reload should leave a usable path. The connected-map redraw fix addresses a separate transition.

#### Developer mistake

Map reconstruction can restore vegetation independently of saved player coordinates. The reload case still needs a replay.

| Local | Archive | Red/Blue | TCRF | Bulbapedia | Serebii | Smogon | Glitch City | Static Yellow |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| No | No | No | No | [Yes][W32] | No | No | [Yes][GC62] | No |

### 212 · Zoo Chansey looks away

**Unverified** · CWE pending verification · [W52] · [Provisional · Low · 2.30/10](owasp.md#issue-212)

**Before** Inside the enclosure, Chansey can face away from normal visitors.

**Expected behavior** The public viewing side should keep its intended presentation.

#### Developer mistake

The reported approach requires crossing a wall. No reachable dialogue fault was found.

| Local | Archive | Red/Blue | TCRF | Bulbapedia | Serebii | Smogon | Glitch City | Static Yellow |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| No | No | No | No | [Yes][W52] | No | No | No | No |

### 213 · Battle continues after a capture

**Unverified** · CWE pending verification · [B16] · [Provisional · Low · 4.00/10](owasp.md#issue-213)

**Before** An invalid species-zero encounter can stay active after capture.

**Expected behavior** A legitimate capture should end the encounter. This invalid state has not been reproduced.

#### Developer mistake

The report depends on a reserved species value. The termination path remains unconfirmed.

| Local | Archive | Red/Blue | TCRF | Bulbapedia | Serebii | Smogon | Glitch City | Static Yellow |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| No | No | No | No | [Yes][B16] | No | No | No | No |

### 214 · Invalid trainer damages party data

**Unverified** · CWE pending verification · [B36] · [Provisional · High · 6.50/10](owasp.md#issue-214)

**Before** A battle with an invalid opponent can alter unrelated party records.

**Expected behavior** An invalid opponent should be rejected without changing the party. The trainer cancellation fix blocks one precursor.

#### Developer mistake

The report starts outside the valid trainer set. Full coverage of abnormal initialization remains unverified.

| Local | Archive | Red/Blue | TCRF | Bulbapedia | Serebii | Smogon | Glitch City | Static Yellow |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| No | No | No | No | [Yes][B36] | No | No | No | No |

### 215 · Battle sprites appear reversed

**Unverified** · CWE pending verification · [B51] · [Provisional · Low · 2.25/10](owasp.md#issue-215)

**Before** An unusual species graphic can leave later images facing the wrong way.

**Expected behavior** Each image should get its own orientation. The dimension guard alone does not establish that.

#### Developer mistake

A persistent flip setting is a possible cause. No valid-species trigger was identified.

| Local | Archive | Red/Blue | TCRF | Bulbapedia | Serebii | Smogon | Glitch City | Static Yellow |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| No | No | No | No | [Yes][B51] | No | No | No | No |

### 259 · Pokémon removal shifts beyond the species list

**Protected** · [CWE-129], [CWE-170], [CWE-787] · `3a4382c6` · [High · 6.25/10](owasp.md#issue-259)

**Before** An empty list can wrap to 255 entries. A missing species terminator can shift unrelated data. Removing the final physical slot also writes a species terminator into an Original Trainer name.

**After** Party and PC removals reject invalid counts and indices, shift only the remaining species and write the correct terminator for each field.

#### Developer mistake

[Removal](../engine/pokemon/remove_mon.asm#L1) decremented the count before checking the index and relied on finding a sentinel. The historical comment identifies the name terminator mix-up. The overrun test uses deliberately malformed data. Tests with valid lists also check species, records, nicknames and trainer names after removal.

### 261 · Three predefined calls select unrelated ROM banks

**Protected** · [CWE-684] · `0a62d48d` · [Medium · 4.15/10](owasp.md#issue-261)

**Before** Looking up `JumpMoveEffect`, `_LeaveMapAnim` or `EnterMapAnim` through the predefined routine table yields the right address in the wrong bank.

**After** All three entries resolve to the linked bank and address of the named routine. No regular gameplay caller using these three table entries was found.

#### Developer mistake

[The table](../data/predef_pointers.asm#L19) hard-coded bank $03 for the move effect and $1E for the map animations. The test uses the real lookup routine and compares each result with the linker symbols.

### 277 · Invalid wild species reach battle setup

**Protected** · [CWE-129] · [C89] · [Medium · 3.80/10](owasp.md#issue-277)

**Before** A malformed grass or water slot can pass an invalid internal species to battle setup. All shipped slots tested were valid.

**After** The [encounter check](../engine/battle/wild_encounters.asm#L81) rejects the slot before changing either species field or the level.

#### Developer mistake

The slot reader trusted raw bytes. The later seen-bit guard ran after the header lookup. Wild encounters and stored rosters now share [species validation](../engine/integrity.asm#L401).

### Further leads on data integrity

- **Text** · [Statue text][GC31], [recursive names][GC59], [Silph PC][GC61]. A name can expand itself repeatedly. The PC report adds a map display failure after Hall of Fame damage (155, 193). These effects need separate checks from dialogue dispatch (200).

## Gameplay and presentation choices

### 216 · A second Repel replaces the first

**Choice** · [W10] · [Comparison · Medium · 4.30/10](owasp.md#issue-216)

**Before** Using another Repel replaces the steps still available.

**Decision** Replacement remains in effect. Extending protection or refusing a second use would change the item rule.

#### Developer mistake

The item writes its duration directly. No stacking rule is specified.

| Local | Archive | Red/Blue | TCRF | Bulbapedia | Serebii | Smogon | Glitch City | Static Yellow |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| No | No | No | No | [Yes][W10] | No | No | No | No |

### 217 · Elevator moves on the same floor

**Choice** · [W36], [SY217] · [Comparison · Medium · 3.60/10](owasp.md#issue-217)

**Before** Selecting the current floor still plays the ride sequence.

**Decision** The sequence remains available. Skipping it would shorten the interaction.

#### Developer mistake

The menu shares a path for all destinations and the resulting floor is correct.

| Local | Archive | Red/Blue | TCRF | Bulbapedia | Serebii | Smogon | Glitch City | Static Yellow |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| No | No | No | No | [Yes][W36] | No | No | No | [Yes][SY217] |

### 218 · Stationary characters lack turning art

**Choice** · [W41] · [Comparison · Note · 3.15/10](owasp.md#issue-218)

**Before** Some stationary characters never show unused facing directions.

**Decision** Stationary characters retain the existing art and facing rules.

#### Developer mistake

Unused graphics alone establish no missing movement.

| Local | Archive | Red/Blue | TCRF | Bulbapedia | Serebii | Smogon | Glitch City | Static Yellow |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| No | No | No | No | [Yes][W41] | No | No | No | No |

### 219 · Marowak changes between attempts

**Choice** · [B12] · [Comparison · Low · 2.80/10](owasp.md#issue-219)

**Before** Retrying the story encounter can produce different individual values.

**Decision** Each attempt still generates its own values.

#### Developer mistake

The encounter shares the normal generation path. A fixed individual would require a new rule.

| Local | Archive | Red/Blue | TCRF | Bulbapedia | Serebii | Smogon | Glitch City | Static Yellow |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| No | No | No | No | [Yes][B12] | No | No | No | No |

### 220 · Low-health alarm interrupts sound

**Changed** · [CWE-696] · [B25] · [Low · 2.80/10](owasp.md#issue-220)

**Before** In trainer battles, the red HP alarm can interrupt the faint, level-up and move-learning sounds. Victory music can start before the last cue finishes.

**After** The alarm pauses when the opponent faints and stays off through victory. If the trainer sends out another Pokémon, the warning resumes only if the active Pokémon still has red HP. Wild and link battle behavior stays unchanged.

#### Developer mistake

[Trainer victory](../engine/battle/core.asm#L1038) stops the warning after experience is awarded. Until then, the alarm occupies sound channel 5 and [WaitForSoundToFinish](../home/delay.asm#L15) returns immediately. [The faint handler](../engine/battle/core.asm#L860) now releases the channel before rewards and blocks HUD redraws from restarting the warning.

| Local | Archive | Red/Blue | TCRF | Bulbapedia | Serebii | Smogon | Glitch City | Static Yellow |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| No | No | No | No | [Yes][B25] | No | No | No | No |

### 221 · Different switch sequences

**Choice** · [B57] · [Comparison · Low · 3.05/10](owasp.md#issue-221)

**Before** A switch can look different from the two players’ perspectives.

**Decision** Both views keep their existing recall and send-out sequences.

#### Developer mistake

The two presentation paths differ. A battle-state disagreement has not been demonstrated.

| Local | Archive | Red/Blue | TCRF | Bulbapedia | Serebii | Smogon | Glitch City | Static Yellow |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| No | No | No | No | [Yes][B57] | No | No | No | No |

## Reports specific to other versions

### 222 · Empty party menu

**Other** · [G13], [GC01] · [Comparison · Medium · 4.55/10](owasp.md#issue-222)

**Before** Early Japanese games can open a Pokémon list without any members.

**Expected behavior** An empty party should offer no selectable slot.

#### Developer mistake

The report concerns a menu that assumes at least one entry.

| Local | Archive | Red/Blue | TCRF | Bulbapedia | Serebii | Smogon | Glitch City | Static Yellow |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| No | No | No | No | [Yes][G13] | No | No | [Yes][GC01] | No |

### 223 · Catch into a full box

**Other** · [G14] · [Comparison · High · 6.85/10](owasp.md#issue-223)

**Before** Early Japanese games can process a capture without space in the destination box.

**Expected behavior** A capture should require room in the party or storage.

#### Developer mistake

The reported path lacks an effective capacity check.

| Local | Archive | Red/Blue | TCRF | Bulbapedia | Serebii | Smogon | Glitch City | Static Yellow |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| No | No | No | No | [Yes][G14] | No | No | No | No |

### 224 · Select carries between lists

**Other** · [G15], [GC01] · [Comparison · Critical · 7.05/10](owasp.md#issue-224)

**Before** A selection from one list can affect a different menu in early Japanese games.

**Expected behavior** Each menu should start with its own selection state.

#### Developer mistake

The earlier interface reused a pending position across contexts.

| Local | Archive | Red/Blue | TCRF | Bulbapedia | Serebii | Smogon | Glitch City | Static Yellow |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| No | No | No | No | [Yes][G15] | No | No | [Yes][GC01] | No |

### 225 · Transfer changes species 255

**Other** · [G19], [GC49] · [Comparison · Medium · 5.30/10](owasp.md#issue-225)

**Before** [Glitch City][GC49] reports that sending a full box containing species zero through Poké Transporter can leave a hybrid with index $FF.

**Expected behavior** The transfer service should reject an unsupported identity.

#### Developer mistake

The conversion belongs to an external service. Its implementation was not inspected.

| Local | Archive | Red/Blue | TCRF | Bulbapedia | Serebii | Smogon | Glitch City | Static Yellow |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| No | No | No | No | [Yes][G19] | No | No | [Yes][GC49] | No |

### 226 · Title screen shows through the player

**Other** · [G22] · [Comparison · Medium · 3.80/10](owasp.md#issue-226)

**Before** Parts of the Red or Blue title background show through the protagonist.

**Expected behavior** The figure should cover the background where intended.

#### Developer mistake

The report concerns title art or layering in another release. The exact cause was not established.

| Local | Archive | Red/Blue | TCRF | Bulbapedia | Serebii | Smogon | Glitch City | Static Yellow |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| No | No | No | No | [Yes][G22] | No | No | No | No |

### 227 · Trade palette persists

**Base** · [G24] · [Comparison · Low · 2.90/10](owasp.md#issue-227)

**Before** Inspecting a Pokémon can leave trade colors on a later screen.

**In Yellow** The source records a correction in Yellow.

#### Developer mistake

The earlier screen transition failed to restore the intended palette.

| Local | Archive | Red/Blue | TCRF | Bulbapedia | Serebii | Smogon | Glitch City | Static Yellow |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| No | No | No | No | [Yes][G24] | No | No | No | No |

### 228 · Jigglypuff has the wrong colors

**Other** · [G26] · [Comparison · Medium · 3.70/10](owasp.md#issue-228)

**Before** Blue displays Jigglypuff in an unexpected palette.

**Expected behavior** Its colors should match the intended sprite.

#### Developer mistake

The reported palette choice belongs to Blue.

| Local | Archive | Red/Blue | TCRF | Bulbapedia | Serebii | Smogon | Glitch City | Static Yellow |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| No | No | No | No | [Yes][G26] | No | No | No | No |

### 229 · Fishing produces Dragonite

**Other** · [W18] · [Comparison · Medium · 6.30/10](owasp.md#issue-229)

**Before** An earlier game can return Dragonite in place of the expected fishing result.

**Expected behavior** Fishing should draw from the local species list.

#### Developer mistake

The incorrect selection is version-specific. The exact instruction was not verified.

| Local | Archive | Red/Blue | TCRF | Bulbapedia | Serebii | Smogon | Glitch City | Static Yellow |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| No | No | No | No | [Yes][W18] | No | No | No | No |

### 230 · Pewter escort bypass

**Other** · [W20], [GC01], [GC17] · [Comparison · High · 6.70/10](owasp.md#issue-230)

**Before** Earlier games can let the player leave without completing the intended escort.

**Expected behavior** The guide should enforce the same exit condition on every approach.

#### Developer mistake

The old event can be interrupted before movement finishes.

| Local | Archive | Red/Blue | TCRF | Bulbapedia | Serebii | Smogon | Glitch City | Static Yellow |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| No | No | No | No | [Yes][W20] | No | No | [Yes][GC17] | No |

### 231 · Two rivals on screen

**Other** · [W21], [GC17] · [Comparison · Low · 2.95/10](owasp.md#issue-231)

**Before** Two versions of the rival can appear simultaneously in earlier games.

**Expected behavior** Only the active rival should be visible.

#### Developer mistake

The earlier scene fails to keep the two appearances mutually exclusive.

| Local | Archive | Red/Blue | TCRF | Bulbapedia | Serebii | Smogon | Glitch City | Static Yellow |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| No | No | No | No | [Yes][W21] | No | No | [Yes][GC17] | No |

### 232 · Unintended eastward jump

**Other** · [W24] · [Comparison · Medium · 4.95/10](owasp.md#issue-232)

**Before** A Japanese release can permit an eastward jump over a boundary.

**Expected behavior** Only a matching ledge should start a jump.

#### Developer mistake

The report concerns a version-specific jump check. The precise cause is unverified.

| Local | Archive | Red/Blue | TCRF | Bulbapedia | Serebii | Smogon | Glitch City | Static Yellow |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| No | No | No | No | [Yes][W24] | No | No | No | No |

### 233 · Silph elevator destinations exchange places

**Other** · [W25] · [Comparison · Medium · 5.20/10](owasp.md#issue-233)

**Before** Early Japanese games allow a selection to alter the destination list.

**Expected behavior** The floor order should remain fixed.

#### Developer mistake

The earlier list permits a rearrangement operation on fixed data.

| Local | Archive | Red/Blue | TCRF | Bulbapedia | Serebii | Smogon | Glitch City | Static Yellow |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| No | No | No | No | [Yes][W25] | No | No | No | No |

### 234 · One hidden pickup removes several

**Other** · [W26], [GC01] · [Comparison · High · 5.65/10](owasp.md#issue-234)

**Before** Taking one item in Japanese Red or Green can make other pickups disappear.

**Expected behavior** Each pickup should change only its own flag.

#### Developer mistake

Collection state was shared between unrelated locations.

| Local | Archive | Red/Blue | TCRF | Bulbapedia | Serebii | Smogon | Glitch City | Static Yellow |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| No | No | No | No | [Yes][W26] | No | No | [Yes][GC01] | No |

### 235 · Starter sequence freezes

**Other** · [W43] · [Comparison · Medium · 5.75/10](owasp.md#issue-235)

**Before** The earlier lab sequence can stall during starter selection.

**Expected behavior** The script should finish selection and return control.

#### Developer mistake

Yellow uses a different starter script. The earlier stall was not traced here.

| Local | Archive | Red/Blue | TCRF | Bulbapedia | Serebii | Smogon | Glitch City | Static Yellow |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| No | No | No | No | [Yes][W43] | No | No | No | No |

### 236 · Pewter tips sign typo

**Other** · [W46] · [Comparison · Medium · 3.70/10](owasp.md#issue-236)

**Before** The sign contains a spelling error in earlier releases.

**Expected behavior** The intended word should be spelled correctly.

#### Developer mistake

The error is in the older text asset.

| Local | Archive | Red/Blue | TCRF | Bulbapedia | Serebii | Smogon | Glitch City | Static Yellow |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| No | No | No | No | [Yes][W46] | No | No | No | No |

### 237 · Overworld sprites appear at the wrong coordinates

**Other** · [W47] · [Comparison · Low · 3.40/10](owasp.md#issue-237)

**Before** Earlier games can place people away from their map positions.

**Expected behavior** Sprites should appear at their assigned coordinates.

#### Developer mistake

The source describes an earlier placement issue. Its relationship to interrupted initialization remains unconfirmed.

| Local | Archive | Red/Blue | TCRF | Bulbapedia | Serebii | Smogon | Glitch City | Static Yellow |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| No | No | No | No | [Yes][W47] | No | No | No | No |

### 239 · Swift performs an accuracy check

**Other** · [B37], [GC01], [SY239] · [Comparison · Low · 3.85/10](owasp.md#issue-239)

**Before** Swift can miss under certain conditions in Japanese releases.

**Expected behavior** International Yellow skips the ordinary accuracy check for Swift.

#### Developer mistake

The older move path conditionally used normal accuracy logic.

| Local | Archive | Red/Blue | TCRF | Bulbapedia | Serebii | Smogon | Glitch City | Static Yellow |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| No | No | No | No | [Yes][B37] | No | No | [Yes][GC01] | [Yes][SY239] |

### 240 · Wrong side faints during binding

**Other** · [B39], [GC01] · [Comparison · Medium · 5.30/10](owasp.md#issue-240)

**Before** Partial trapping can resolve a knockout against the wrong side in Japanese Red or Green.

**Expected behavior** Only the combatant at zero HP should faint.

#### Developer mistake

The reported sequence loses track of the affected side.

| Local | Archive | Red/Blue | TCRF | Bulbapedia | Serebii | Smogon | Glitch City | Static Yellow |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| No | No | No | No | [Yes][B39] | No | No | [Yes][GC01] | No |

### 241 · A fainted lead gains experience

**Other** · [B40] · [Comparison · High · 5.45/10](owasp.md#issue-241)

**Before** A knocked-out lead can share the reward in Japanese Red or Green.

**Expected behavior** Only eligible conscious participants should receive that share.

#### Developer mistake

The old eligibility check admitted a fainted participant.

| Local | Archive | Red/Blue | TCRF | Bulbapedia | Serebii | Smogon | Glitch City | Static Yellow |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| No | No | No | No | [Yes][B40] | No | No | No | No |

### 242 · Saffron Gym battle anomalies

**Other** · [B41], [GC01], [GC01m] · [Comparison · Medium · 4.70/10](owasp.md#issue-242)

**Before** Japanese Red and Green can enter inconsistent battle states in the Gym.

**Expected behavior** Each encounter should use the appropriate trainer and finish normally.

#### Developer mistake

The report groups older battle scripts. A shared root cause was not established.

| Local | Archive | Red/Blue | TCRF | Bulbapedia | Serebii | Smogon | Glitch City | Static Yellow |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| No | No | No | No | [Yes][B41] | No | No | [Yes][GC01m] | No |

### 243 · Stadium seed and poison interaction

**Other** · [B44] · [Comparison · High · 4.85/10](owasp.md#issue-243)

**Before** Stadium has its own Leech Seed and Toxic interaction.

**Expected behavior** The two effects should calculate their damage independently.

#### Developer mistake

The console battle implementation is separate. The handheld correction only applies to Yellow.

| Local | Archive | Red/Blue | TCRF | Bulbapedia | Serebii | Smogon | Glitch City | Static Yellow |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| No | No | No | No | [Yes][B44] | No | No | No | No |

### 244 · Stadium sleep and recharge

**Other** · [B45] · [Comparison · Low · 4.45/10](owasp.md#issue-244)

**Before** Sleep can disrupt recharge in Stadium.

**Expected behavior** Recharge and sleep should both resolve consistently.

#### Developer mistake

This is a console battle-state report. Its code was not inspected.

| Local | Archive | Red/Blue | TCRF | Bulbapedia | Serebii | Smogon | Glitch City | Static Yellow |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| No | No | No | No | [Yes][B45] | No | No | No | No |

### 245 · Status effect recolors the attacker

**Base** · [B55] · [Comparison · Low · 3.05/10](owasp.md#issue-245)

**Before** The wrong side can briefly change color when a condition is inflicted.

**In Yellow** The source exempts international Yellow.

#### Developer mistake

The earlier animation applies a palette to the wrong combatant.

| Local | Archive | Red/Blue | TCRF | Bulbapedia | Serebii | Smogon | Glitch City | Static Yellow |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| No | No | No | No | [Yes][B55] | No | No | No | No |

### 246 · Whirlwind text leaves the box

**Other** · [B59] · [Comparison · Medium · 3.30/10](owasp.md#issue-246)

**Before** The Japanese message can extend beyond its dialogue border.

**Expected behavior** The line should fit the text window.

#### Developer mistake

The affected message layout is specific to the earlier Japanese releases.

| Local | Archive | Red/Blue | TCRF | Bulbapedia | Serebii | Smogon | Glitch City | Static Yellow |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| No | No | No | No | [Yes][B59] | No | No | No | No |

### Further leads for other versions

- **Surf encounters** · [Glitch item encounters][GC03], [submerge][GC63]. Both reproduce effects of localized Red and Blue terrain behavior through altered state. Neither demonstrates an ordinary Yellow Surf route.
- **Other games** · [Japanese and international trading][GC35], [duplicate key items][GC18]. Incompatible link formats can change species. The key item swap takes place in Generation II even when the setup uses Generation I.
- In the Japanese [full-box tutorial loop][GC01l], the old man repeatedly fails to catch Weedle. Entry 223 concerns a capture that goes ahead despite a full box.

## Map data, elevators and interactions

### 247 · North–South Underground Path reads into the next map

**Changed** · [CWE-126] · [SY247] · [Low · 3.05/10](owasp.md#issue-247)

**Before** The map loader reads four blocks from the East–West Underground Path as an extra row at the south end of the tunnel.

**After** The loader reads exactly the 92 blocks in the North–South map.

#### Developer mistake

The map header declared 24 rows of four blocks. The [block file](../maps/UndergroundPathNorthSouth.blk) contains only 23 rows. [Yellow++](https://github.com/mirko93s/yellowplusplus/commit/16f8e15afa79e23cae938f9e33c7248546a63831) also records this mismatch.

[map_constants.asm L199](../constants/map_constants.asm#L199)

| Local | Archive | Red/Blue | TCRF | Bulbapedia | Serebii | Smogon | Glitch City | Static Yellow |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| No | No | No | No | No | No | No | No | [Yes][SY247] |

### 248 · Continue forgets the elevator destination

**Changed** · [CWE-665] · [SY248] · [Medium · 4.45/10](owasp.md#issue-248)

**Before** If the player saves after a ride but before leaving the elevator, both exits lead back to the boarding floor after Continue.

**After** Both doors lead to the selected floor after Continue in Celadon Department Store, the Rocket Hideout and Silph Co. Cancelling the menu leaves the destination unchanged.

#### Developer mistake

The menu updated both live exits but left the saved map and warp number pointing to the boarding floor. On load, the elevator script rebuilt both exits from that stale pair.

[elevator.asm L40](../engine/events/elevator.asm#L40)

| Local | Archive | Red/Blue | TCRF | Bulbapedia | Serebii | Smogon | Glitch City | Static Yellow |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| No | No | No | No | No | No | No | No | [Yes][SY248] |

### 249 · Elevator shake overwrites the top visible row

**Changed** · [CWE-193] · [SY249] · [Medium · 3.25/10](owasp.md#issue-249)

**Before** Preparing the elevator shake can replace the top row of the screen with tiles from the row below.

**After** The animation prepares two rows above the screen and two below, leaving the visible rows intact.

#### Developer mistake

The redraw routine copies two rows at a time. Starting one row above the viewport put the second copy inside it.

[elevator.asm L2](../engine/overworld/elevator.asm#L2)

| Local | Archive | Red/Blue | TCRF | Bulbapedia | Serebii | Smogon | Glitch City | Static Yellow |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| No | No | No | No | No | No | No | No | [Yes][SY249] |

### 250 · Rocket Hideout door sound repeats

**Changed** · [CWE-665] · [SY250] · [Medium · 3.45/10](owasp.md#issue-250)

**Before** After the guard is defeated, the door on B1F plays its opening sound each time the player returns.

**After** The sound plays when the door first opens. Later visits keep the door open and silent.

#### Developer mistake

The script checked the event flag a second time after playing the sound and never set it.

[RocketHideoutB1F.asm L25](../scripts/RocketHideoutB1F.asm#L25)

| Local | Archive | Red/Blue | TCRF | Bulbapedia | Serebii | Smogon | Glitch City | Static Yellow |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| No | No | No | No | No | No | No | No | [Yes][SY250] |

### 251 · Mimic leaves old battle text under its prompt

**Changed** · [CWE-459] · [SY251] · [Medium · 3.15/10](owasp.md#issue-251)

**Before** The last line of the preceding battle message can remain visible under “Which technique?” when the player chooses a move to copy.

**After** The menu clears the message area before drawing the prompt. The text box border stays intact.

#### Developer mistake

The one-line prompt overwrote only the first line of a two-line message. The menu reused the remaining tiles without clearing them.

[core.asm L2741](../engine/battle/core.asm#L2741)

| Local | Archive | Red/Blue | TCRF | Bulbapedia | Serebii | Smogon | Glitch City | Static Yellow |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| No | No | No | No | No | No | No | No | [Yes][SY251] |

### 252 · Healing an empty party overruns party and sprite data

**Changed** · [CWE-191] · [SY252] · [High · 6.25/10](owasp.md#issue-252)

**Before** If the party count is zero, the healing machine and PP restoration loops can each run 256 times and write beyond their allocated data.

**After** The nurse says goodbye without starting treatment. The animation and party healing routines also return immediately if another caller supplies an empty party.

#### Developer mistake

Both loops processed a member before decrementing an eight-bit counter. Starting at zero wrapped the counter to 255. [Yellow Legacy](https://github.com/cRz-Shadows/Pokemon_Yellow_Legacy/commit/479c3c7478da275fb4d9cf3bb5e2a41e8c47b817) and Static Yellow also check for an empty party at the nurse.

[pokecenter.asm L2](../engine/events/pokecenter.asm#L2) · [heal_party.asm L3](../engine/events/heal_party.asm#L3) · [healing_machine.asm L2](../engine/overworld/healing_machine.asm#L2)

| Local | Archive | Red/Blue | TCRF | Bulbapedia | Serebii | Smogon | Glitch City | Static Yellow |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| No | No | No | No | No | No | No | No | [Yes][SY252] |

### 253 · Celadon shopper sends players to the wrong city

**Changed** · [CWE-684] · [SY253] · [Medium · 4.10/10](owasp.md#issue-253)

**Before** A shopper looking for a Poké Doll on the fourth floor of Celadon Department Store says Copycat lives in Cerulean City.

**After** The shopper correctly names Saffron City.

#### Developer mistake

The dialogue hard-coded the wrong city for Copycat’s house.

[CeladonMart4F.asm L4](../text/CeladonMart4F.asm#L4)

| Local | Archive | Red/Blue | TCRF | Bulbapedia | Serebii | Smogon | Glitch City | Static Yellow |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| No | No | No | No | No | No | No | No | [Yes][SY253] |

### 256 · Viridian Forest repeats Trainer Tips at the exit

**Changed** · [CWE-684] · `298e99d3` · [Medium · 3.80/10](owasp.md#issue-256)

**Before** The sign at (2, 1) repeats the first Trainer Tips sign at (24, 40).

**After** The north exit sign points toward Pewter City. The first sign keeps its original tips.

#### Developer mistake

The first parent of `298e99d3` sends both `ViridianForestText11` and `ViridianForestText16` to `Func_f2528`. The later names reveal the duplicate. The [exit handler](../scripts/ViridianForest.asm#L169) now selects the [existing exit text](../scripts/ViridianForest_2.asm#L46).

### 260 · Bench dialogue scans past the table

**Protected** · [CWE-125] · `126c3f33` · [Low · 3.20/10](owasp.md#issue-260)

**Before** Matching a map while facing away from the seated character starts the next lookup on a text ID. The scan can miss the terminator. Yellow’s normal Pokémon Center layout prevents the original approach from above.

**After** A facing mismatch skips the entire record. A match still selects the same dialogue.

#### Developer mistake

[The lookup](../engine/events/hidden_events/bench_guys.asm#L1) consumed the direction byte and reused the map register for the direction. It now retains the map and skips both remaining fields together. The test supplies all four directions for every row.

### 264 · Turning while using a PC

**Changed** · [CWE-696] · [GC01], [GC04] · [Low · 2.60/10](owasp.md#issue-264)

**Before** Pressing A and a direction together can open a PC as the player turns away. With an NPC, the person may turn without starting a conversation.

**After** When a turn is pending, the player finishes turning before another press of A can interact with a PC or person. A stationary player can still open the PC.

#### Developer mistake

The [overworld loop](../home/overworld.asm#L92) checked for a turn only after hidden events could run and NPCs could turn toward the player. The earlier check prevents both side effects. The test supplies a pending left turn at the Viridian Pokémon Center PC and near an NPC.

| Local | Archive | Red/Blue | TCRF | Bulbapedia | Serebii | Smogon | Glitch City | Static Yellow |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| — | — | — | — | — | — | — | [Yes][GC04] | — |

### 268 · Locked Cinnabar Gym door repeats its message

**Protected** · [CWE-835] · [GC01], [GC32] · [Low · 3.25/10](owasp.md#issue-268)

**Before** Without the Secret Key, a walker directly south of the player can block the forced retreat. The locked-door message may repeat until the walker moves.

**After** The normal retreat still goes south. If the player remains at (18, 4), the [island script](../scripts/CinnabarIsland.asm#L58) tries the clear tile to the left once. The Secret Key still bypasses the lock.

#### Developer mistake

The script treated the end of the simulated input as a successful step. With the [walker](../data/maps/objects/CinnabarIsland.asm#L23) held at (18, 5) in PyBoy, the first v1.1 build displayed the message three times during the replay. The revised script displayed it once and returned control at (17, 4).

| Local | Archive | Red/Blue | TCRF | Bulbapedia | Serebii | Smogon | Glitch City | Static Yellow |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| — | — | — | — | — | — | — | [Yes][GC32] | — |

### 274 · Fishing on an occupied water tile

**Changed** · [CWE-697] · [C53] · [Medium · 3.20/10](owasp.md#issue-274)

**Before** The player can cast a rod onto the swimmer in Cerulean Gym.

**After** All three rods reject occupied water, even when a menu hides the sprite. Casting on empty water still works from land.

#### Developer mistake

[FishingInit](../engine/items/item_effects.asm#L2367) checked terrain and Surf state but ignored map objects. It now uses [the Surf landing check](../engine/items/item_effects.asm#L827).

### 278 · Map objects can occupy the follower slot

**Protected** · [CWE-787] · [C92] · [Low · 2.95/10](owasp.md#issue-278)

**Before** A custom map with 15 objects can overwrite Pikachu’s sprite state. A sixteenth exceeds the sprite array. Current maps use at most 14.

**After** The [assembly check](../macros/scripts/maps.asm#L81) rejects more than 14 regular objects in a patched build. The original layout is unchanged.

#### Developer mistake

The previous limit used the size of the metadata table. Sprite slot zero holds the player and slot 15 holds Pikachu.

### Further leads on map interactions

- **Borders and maps** · [Cycling Road shoreline][GC10], [unlinked Cable Club rooms][GC08], [unused League maps][GC50]. Check the border as the map scrolls back north. Distinguish forced map loads from the ordinary Trade Center transition in 265. The League freeze report concerns Red and Blue.
- **Warps and scripts** · [Silph tenth warp][GC60], [Viridian Forest script][GC69], [party terminator][GC34]. Check the unused warp separately from the elevator (063). The Forest report targets Red and Blue. A missing party terminator reportedly changes the south map connection in Yellow.

[C04]: https://github.com/pret/pokecrystal/blob/cd787f948bdf0d9b3ecf63912e98511fe5c96d66/docs/bugs_and_glitches.md?plain=1#L287
[C10]: https://github.com/pret/pokecrystal/blob/cd787f948bdf0d9b3ecf63912e98511fe5c96d66/docs/bugs_and_glitches.md?plain=1#L542
[C11]: https://github.com/pret/pokecrystal/blob/cd787f948bdf0d9b3ecf63912e98511fe5c96d66/docs/bugs_and_glitches.md?plain=1#L568
[C20]: https://github.com/pret/pokecrystal/blob/cd787f948bdf0d9b3ecf63912e98511fe5c96d66/docs/bugs_and_glitches.md?plain=1#L818
[C23]: https://github.com/pret/pokecrystal/blob/cd787f948bdf0d9b3ecf63912e98511fe5c96d66/docs/bugs_and_glitches.md?plain=1#L978
[C24]: https://github.com/pret/pokecrystal/blob/cd787f948bdf0d9b3ecf63912e98511fe5c96d66/docs/bugs_and_glitches.md?plain=1#L1019
[C32]: https://github.com/pret/pokecrystal/blob/cd787f948bdf0d9b3ecf63912e98511fe5c96d66/docs/bugs_and_glitches.md?plain=1#L1239
[C44]: https://github.com/pret/pokecrystal/blob/cd787f948bdf0d9b3ecf63912e98511fe5c96d66/docs/bugs_and_glitches.md?plain=1#L1510
[C53]: https://github.com/pret/pokecrystal/blob/cd787f948bdf0d9b3ecf63912e98511fe5c96d66/docs/bugs_and_glitches.md?plain=1#L1785
[C64]: https://github.com/pret/pokecrystal/blob/cd787f948bdf0d9b3ecf63912e98511fe5c96d66/docs/bugs_and_glitches.md?plain=1#L2039
[C67]: https://github.com/pret/pokecrystal/blob/cd787f948bdf0d9b3ecf63912e98511fe5c96d66/docs/bugs_and_glitches.md?plain=1#L2241
[C82]: https://github.com/pret/pokecrystal/blob/cd787f948bdf0d9b3ecf63912e98511fe5c96d66/docs/bugs_and_glitches.md?plain=1#L2629
[C86]: https://github.com/pret/pokecrystal/blob/cd787f948bdf0d9b3ecf63912e98511fe5c96d66/docs/bugs_and_glitches.md?plain=1#L2724
[C89]: https://github.com/pret/pokecrystal/blob/cd787f948bdf0d9b3ecf63912e98511fe5c96d66/docs/bugs_and_glitches.md?plain=1#L2803
[C92]: https://github.com/pret/pokecrystal/blob/cd787f948bdf0d9b3ecf63912e98511fe5c96d66/docs/bugs_and_glitches.md?plain=1#L2870
[C95]: https://github.com/pret/pokecrystal/blob/cd787f948bdf0d9b3ecf63912e98511fe5c96d66/docs/bugs_and_glitches.md?plain=1#L2947

[B01]: https://bulbapedia.bulbagarden.net/wiki/List_of_battle_glitches_in_Generation_I#0_damage_glitch
[B02]: https://bulbapedia.bulbagarden.net/wiki/List_of_battle_glitches_in_Generation_I#1%2F256_miss_glitch
[B03]: https://bulbapedia.bulbagarden.net/wiki/List_of_battle_glitches_in_Generation_I#Bide_errors
[B04]: https://bulbapedia.bulbagarden.net/wiki/List_of_battle_glitches_in_Generation_I#Catch_rate_RNG_oversight
[B05]: https://bulbapedia.bulbagarden.net/wiki/List_of_battle_glitches_in_Generation_I#Counter_glitches
[B06]: https://bulbapedia.bulbagarden.net/wiki/List_of_battle_glitches_in_Generation_I#Critical_hit_ratio_error
[B07]: https://bulbapedia.bulbagarden.net/wiki/List_of_battle_glitches_in_Generation_I#Defrost_move_forcing
[B08]: https://bulbapedia.bulbagarden.net/wiki/List_of_battle_glitches_in_Generation_I#Division_by_0
[B09]: https://bulbapedia.bulbagarden.net/wiki/List_of_battle_glitches_in_Generation_I#Exp._All_oversight
[B10]: https://bulbapedia.bulbagarden.net/wiki/List_of_battle_glitches_in_Generation_I#Experience_underflow
[B11]: https://bulbapedia.bulbagarden.net/wiki/List_of_battle_glitches_in_Generation_I#Ghost_Marowak_bypassing
[B12]: https://bulbapedia.bulbagarden.net/wiki/List_of_battle_glitches_in_Generation_I#Ghost_Marowak_stats
[B13]: https://bulbapedia.bulbagarden.net/wiki/List_of_battle_glitches_in_Generation_I#HP_recovery_move_failure
[B14]: https://bulbapedia.bulbagarden.net/wiki/List_of_battle_glitches_in_Generation_I#Hyper_Beam_%2B_Freeze_permanent_helplessness
[B15]: https://bulbapedia.bulbagarden.net/wiki/List_of_battle_glitches_in_Generation_I#Hyper_Beam_%2B_Sleep_move_glitch
[B16]: https://bulbapedia.bulbagarden.net/wiki/List_of_battle_glitches_in_Generation_I#Index_%23000_post-capture
[B17]: https://bulbapedia.bulbagarden.net/wiki/List_of_battle_glitches_in_Generation_I#Invulnerability_glitch
[B18]: https://bulbapedia.bulbagarden.net/wiki/List_of_battle_glitches_in_Generation_I#Jump_Kick_and_Hi_Jump_Kick%27s_crash_damage
[B19]: https://bulbapedia.bulbagarden.net/wiki/List_of_battle_glitches_in_Generation_I#Level-up_learnset_skipping
[B20]: https://bulbapedia.bulbagarden.net/wiki/List_of_battle_glitches_in_Generation_I#Mew_glitch
[B21]: https://bulbapedia.bulbagarden.net/wiki/List_of_battle_glitches_in_Generation_I#Mimic_level_up_glitch
[B22]: https://bulbapedia.bulbagarden.net/wiki/List_of_battle_glitches_in_Generation_I#Mirror_Move_glitch
[B23]: https://bulbapedia.bulbagarden.net/wiki/List_of_battle_glitches_in_Generation_I#Psywave_desynchronization
[B24]: https://bulbapedia.bulbagarden.net/wiki/List_of_battle_glitches_in_Generation_I#Psywave_infinite_loop
[B25]: https://bulbapedia.bulbagarden.net/wiki/List_of_battle_glitches_in_Generation_I#Red_bar_glitch
[B26]: https://bulbapedia.bulbagarden.net/wiki/List_of_battle_glitches_in_Generation_I#Rematching_Trainers
[B27]: https://bulbapedia.bulbagarden.net/wiki/List_of_battle_glitches_in_Generation_I#Rest_remainder_oversight
[B28]: https://bulbapedia.bulbagarden.net/wiki/List_of_battle_glitches_in_Generation_I#Stat_modification_errors
[B29]: https://bulbapedia.bulbagarden.net/wiki/List_of_battle_glitches_in_Generation_I#Struggle_bypassing
[B30]: https://bulbapedia.bulbagarden.net/wiki/List_of_battle_glitches_in_Generation_I#Substitute_HP_drain_bug
[B31]: https://bulbapedia.bulbagarden.net/wiki/List_of_battle_glitches_in_Generation_I#Substitute_%2B_Confusion_glitch
[B32]: https://bulbapedia.bulbagarden.net/wiki/List_of_battle_glitches_in_Generation_I#Super_Glitch
[B33]: https://bulbapedia.bulbagarden.net/wiki/List_of_battle_glitches_in_Generation_I#Toxic_counter_glitches
[B34]: https://bulbapedia.bulbagarden.net/wiki/List_of_battle_glitches_in_Generation_I#Transform_glitches
[B35]: https://bulbapedia.bulbagarden.net/wiki/List_of_battle_glitches_in_Generation_I#Trapping_sleep_glitch
[B36]: https://bulbapedia.bulbagarden.net/wiki/List_of_battle_glitches_in_Generation_I#ZZAZZ
[B37]: https://bulbapedia.bulbagarden.net/wiki/List_of_battle_glitches_in_Generation_I#Swift_effect_glitch
[B38]: https://bulbapedia.bulbagarden.net/wiki/List_of_battle_glitches_in_Generation_I#Evolution_stone_bypassing
[B39]: https://bulbapedia.bulbagarden.net/wiki/List_of_battle_glitches_in_Generation_I#Binding_move_wrong_side_fainting_glitch
[B40]: https://bulbapedia.bulbagarden.net/wiki/List_of_battle_glitches_in_Generation_I#Fainted_lead_experience_oversight
[B41]: https://bulbapedia.bulbagarden.net/wiki/List_of_battle_glitches_in_Generation_I#Saffron_Gym_glitches
[B42]: https://bulbapedia.bulbagarden.net/wiki/List_of_battle_glitches_in_Generation_I#Fight_Safari_Zone_Pok%C3%A9mon_trick
[B43]: https://bulbapedia.bulbagarden.net/wiki/List_of_battle_glitches_in_Generation_I#Old_man_glitch
[B44]: https://bulbapedia.bulbagarden.net/wiki/List_of_battle_glitches_in_Generation_I#Leech_Seed_%2B_Toxic
[B45]: https://bulbapedia.bulbagarden.net/wiki/List_of_battle_glitches_in_Generation_I#Sleep_and_Hyper_Beam_recharge_glitch
[B46]: https://bulbapedia.bulbagarden.net/wiki/List_of_battle_glitches_in_Generation_I#Battle_draw_theme_oversight
[B47]: https://bulbapedia.bulbagarden.net/wiki/List_of_battle_glitches_in_Generation_I#Silent_Indigo_Plateau
[B48]: https://bulbapedia.bulbagarden.net/wiki/List_of_battle_glitches_in_Generation_I#Pikachu_cry_in_link_battles
[B49]: https://bulbapedia.bulbagarden.net/wiki/List_of_battle_glitches_in_Generation_I#Dual-type_damage_misinformation
[B50]: https://bulbapedia.bulbagarden.net/wiki/List_of_battle_glitches_in_Generation_I#Ghost_identity_unveiling
[B51]: https://bulbapedia.bulbagarden.net/wiki/List_of_battle_glitches_in_Generation_I#Inverted_sprites
[B52]: https://bulbapedia.bulbagarden.net/wiki/List_of_battle_glitches_in_Generation_I#Link_battle_animation_oversight
[B53]: https://bulbapedia.bulbagarden.net/wiki/List_of_battle_glitches_in_Generation_I#Mimic_PP_glitch
[B54]: https://bulbapedia.bulbagarden.net/wiki/List_of_battle_glitches_in_Generation_I#Poison%2FBurn_animation_with_0_HP
[B55]: https://bulbapedia.bulbagarden.net/wiki/List_of_battle_glitches_in_Generation_I#Status_condition_color_oversight
[B56]: https://bulbapedia.bulbagarden.net/wiki/List_of_battle_glitches_in_Generation_I#Substitute_and_Minimize_glitch
[B57]: https://bulbapedia.bulbagarden.net/wiki/List_of_battle_glitches_in_Generation_I#Switching_animation_oversight
[B58]: https://bulbapedia.bulbagarden.net/wiki/List_of_battle_glitches_in_Generation_I#Substitute_sprite_vanishing
[B59]: https://bulbapedia.bulbagarden.net/wiki/List_of_battle_glitches_in_Generation_I#Whirlwind_text_box_overflow
[B60]: https://bulbapedia.bulbagarden.net/wiki/List_of_battle_glitches_in_Generation_I#Entering_the_first_battle_against_the_rival
[B61]: https://bulbapedia.bulbagarden.net/wiki/List_of_battle_glitches_in_Generation_I#Pikachu_entering_link_battles
[D18]: bugfix-hardening.md#L18
[D19]: bugfix-hardening.md#L19
[D20]: bugfix-hardening.md#L20
[D21]: bugfix-hardening.md#L21
[D22]: bugfix-hardening.md#L22
[D23]: bugfix-hardening.md#L23
[D24]: bugfix-hardening.md#L24
[D25]: bugfix-hardening.md#L25
[D27]: bugfix-hardening.md#L27
[D28]: bugfix-hardening.md#L28
[D32]: bugfix-hardening.md#L32
[D43]: bugfix-hardening.md#L43
[D44]: bugfix-hardening.md#L44
[D45]: bugfix-hardening.md#L45
[D46]: bugfix-hardening.md#L46
[D55]: bugfix-hardening.md#L55
[F]: https://forums.serebii.net/threads/the-1st-2nd-generation-games-rules-faq-and-help-thread.645294/
[G01]: https://bulbapedia.bulbagarden.net/wiki/List_of_glitches_in_Generation_I#Experience_PC_withdrawing_glitch
[G02]: https://bulbapedia.bulbagarden.net/wiki/List_of_glitches_in_Generation_I#Hall_of_Fame_corruption
[G03]: https://bulbapedia.bulbagarden.net/wiki/List_of_glitches_in_Generation_I#Item_duplication_glitch
[G04]: https://bulbapedia.bulbagarden.net/wiki/List_of_glitches_in_Generation_I#Item_underflow_glitch
[G05]: https://bulbapedia.bulbagarden.net/wiki/List_of_glitches_in_Generation_I#Leveling_past_100
[G06]: https://bulbapedia.bulbagarden.net/wiki/List_of_glitches_in_Generation_I#Pok%C3%A9mon_merging
[G07]: https://bulbapedia.bulbagarden.net/wiki/List_of_glitches_in_Generation_I#Pok%C3%A9mon_Storage_System_cloning
[G08]: https://bulbapedia.bulbagarden.net/wiki/List_of_glitches_in_Generation_I#Pok%C3%A9mon_Storage_System_healthy_party_deposit
[G09]: https://bulbapedia.bulbagarden.net/wiki/List_of_glitches_in_Generation_I#Rhydon_glitch
[G10]: https://bulbapedia.bulbagarden.net/wiki/List_of_glitches_in_Generation_I#Save_corruption
[G11]: https://bulbapedia.bulbagarden.net/wiki/List_of_glitches_in_Generation_I#Save_data_carryover
[G12]: https://bulbapedia.bulbagarden.net/wiki/List_of_glitches_in_Generation_I#Trade_cloning
[G13]: https://bulbapedia.bulbagarden.net/wiki/List_of_glitches_in_Generation_I#Empty_Pok%C3%A9mon_List
[G14]: https://bulbapedia.bulbagarden.net/wiki/List_of_glitches_in_Generation_I#Full_Box_glitch
[G15]: https://bulbapedia.bulbagarden.net/wiki/List_of_glitches_in_Generation_I#Select_glitches
[G16]: https://bulbapedia.bulbagarden.net/wiki/List_of_glitches_in_Generation_I#Friendship_item_effect
[G17]: https://bulbapedia.bulbagarden.net/wiki/List_of_glitches_in_Generation_I#Time_Capsule_exploit
[G18]: https://bulbapedia.bulbagarden.net/wiki/List_of_glitches_in_Generation_I#Trade_Evolution_learnset_oversight
[G19]: https://bulbapedia.bulbagarden.net/wiki/List_of_glitches_in_Generation_I#Pok%C3%A9mon_Bank_hex%3AFF_glitch_Pok%C3%A9mon_glitch
[G20]: https://bulbapedia.bulbagarden.net/wiki/List_of_glitches_in_Generation_I#New-game_Nidorino_cry_oversight
[G21]: https://bulbapedia.bulbagarden.net/wiki/List_of_glitches_in_Generation_I#Menu_glitch
[G22]: https://bulbapedia.bulbagarden.net/wiki/List_of_glitches_in_Generation_I#Red%27s_transparent_white_pixels
[G23]: https://bulbapedia.bulbagarden.net/wiki/List_of_glitches_in_Generation_I#Town_Map_selection_oversight
[G24]: https://bulbapedia.bulbagarden.net/wiki/List_of_glitches_in_Generation_I#Trade_menu_palette_glitch
[G25]: https://bulbapedia.bulbagarden.net/wiki/List_of_glitches_in_Generation_I#Instant_Text_trick
[G26]: https://bulbapedia.bulbagarden.net/wiki/List_of_glitches_in_Generation_I#Purple_Jigglypuff_oversight
[H1]: https://github.com/pret/pokered/wiki/%5BARCHIVED%5D-Bugs-and-Glitches#moves-that-have-100-accuracy-will-miss-in-1256-uses
[H10]: https://github.com/pret/pokered/wiki/%5BARCHIVED%5D-Bugs-and-Glitches#struggle-may-not-function-correctly-if-any-move-has-at-least-one-pp-up
[H11]: https://github.com/pret/pokered/wiki/%5BARCHIVED%5D-Bugs-and-Glitches#psychicpsywavenight-shades-animation-doesnt-wiggle-the-top-3-screen-lines
[H12]: https://github.com/pret/pokered/wiki/%5BARCHIVED%5D-Bugs-and-Glitches#psywave-can-desync-a-link-battle
[H13]: https://github.com/pret/pokered/wiki/%5BARCHIVED%5D-Bugs-and-Glitches#fly-and-dig-do-not-remove-the-invulnerable-status-when-prevented-from-reaching-their-second-stage-by-paralysis-or-confusion-damage
[H14]: https://github.com/pret/pokered/wiki/%5BARCHIVED%5D-Bugs-and-Glitches#healing-moves-will-fail-if-max-hp-is-255-or-511-points-higher-than-current-hp
[H15]: https://github.com/pret/pokered/wiki/%5BARCHIVED%5D-Bugs-and-Glitches#switch-out-messages-do-not-account-for-underflow
[H16]: https://github.com/pret/pokered/wiki/%5BARCHIVED%5D-Bugs-and-Glitches#haze-can-prevent-a-pok%C3%A9mon-from-attacking-after-curing-freeze
[H17]: https://github.com/pret/pokered/wiki/%5BARCHIVED%5D-Bugs-and-Glitches#cooltrainerfai-switches-all-the-time-at-10-20%-health-instead-of-25
[H18]: https://github.com/pret/pokered/wiki/%5BARCHIVED%5D-Bugs-and-Glitches#blaine-uses-super-potion-even-when-his-pok%C3%A9mon-arent-below-10-health
[H19]: https://github.com/pret/pokered/wiki/%5BARCHIVED%5D-Bugs-and-Glitches#transformed-pok%C3%A9mon-are-assumed-to-be-ditto
[H2]: https://github.com/pret/pokered/wiki/%5BARCHIVED%5D-Bugs-and-Glitches#moves-that-have-a-100-chance-to-critical-hit-will-not-crit-in-1256-uses
[H20]: https://github.com/pret/pokered/wiki/%5BARCHIVED%5D-Bugs-and-Glitches#the-pok%C3%A9mon-behind-the-ghost-is-identified-as-seen-in-the-pok%C3%A9dex-even-if-you-didnt-use-the-silph-scope-on-it
[H21]: https://github.com/pret/pokered/wiki/%5BARCHIVED%5D-Bugs-and-Glitches#ghost-pok%C3%A9mon-can-be-identified-without-the-silph-scope
[H22]: https://github.com/pret/pokered/wiki/%5BARCHIVED%5D-Bugs-and-Glitches#move-swap-sound-is-played-in-the-wrong-bank
[H23]: https://github.com/pret/pokered/wiki/%5BARCHIVED%5D-Bugs-and-Glitches#exp-all-gives-half-of-the-exp-of-one-participant-instead-of-all-participants
[H24]: https://github.com/pret/pokered/wiki/%5BARCHIVED%5D-Bugs-and-Glitches#status-curing-items-remove-stat-modifiers
[H25]: https://github.com/pret/pokered/wiki/%5BARCHIVED%5D-Bugs-and-Glitches#ai-trainer-hud-does-not-update-when-it-uses-healing-items
[H26]: https://github.com/pret/pokered/wiki/%5BARCHIVED%5D-Bugs-and-Glitches#Move-swaps-disallowed-while-transformed
[H27]: https://github.com/pret/pokered/wiki/%5BARCHIVED%5D-Bugs-and-Glitches#cinnabar-islands-left-facing-shore-tiles-point-to-invalid-pok%C3%A9mon
[H28]: https://github.com/pret/pokered/wiki/%5BARCHIVED%5D-Bugs-and-Glitches#star-grass-tiles-dont-yield-any-pok%C3%A9mon-encounters
[H29]: https://github.com/pret/pokered/wiki/%5BARCHIVED%5D-Bugs-and-Glitches#lt-surges-gym-trash-cans-do-not-use-the-proper-trash-cans-for-the-locks
[H3]: https://github.com/pret/pokered/wiki/%5BARCHIVED%5D-Bugs-and-Glitches#focus-energy-quarters-the-critical-hit-chance-instead-of-quadrupling-it-when-used
[H30]: https://github.com/pret/pokered/wiki/%5BARCHIVED%5D-Bugs-and-Glitches#having-a-stack-of-99-items-and-adding-more-can-cause-memory-corruption
[H31]: https://github.com/pret/pokered/wiki/%5BARCHIVED%5D-Bugs-and-Glitches#bicycle-clerk-causes-text-to-appear-instantly
[H32]: https://github.com/pret/pokered/wiki/%5BARCHIVED%5D-Bugs-and-Glitches#a-sign-in-route-16-isnt-readable-at-its-front
[H33]: https://github.com/pret/pokered/wiki/%5BARCHIVED%5D-Bugs-and-Glitches#a-cuttable-tree-can-return-and-block-the-player-like-it-was-never-cut
[H34]: https://github.com/pret/pokered/wiki/%5BARCHIVED%5D-Bugs-and-Glitches#invisible-pcs-and-bench-dudes-exist-at-the-celadon-hotel-and-most-of-the-safari-zone-rest-houses
[H35]: https://github.com/pret/pokered/wiki/%5BARCHIVED%5D-Bugs-and-Glitches#the-player-can-jump-a-ledge-to-land-on-top-of-an-npc
[H36]: https://github.com/pret/pokered/wiki/%5BARCHIVED%5D-Bugs-and-Glitches#falling-through-a-hole-on-the-bicycle-doesnt-reset-the-music
[H37]: https://github.com/pret/pokered/wiki/%5BARCHIVED%5D-Bugs-and-Glitches#using-the-escape-rope-shows-letters-or-jp-characters-instead-of-the-proper-sprite-on-dmg-and-doesnt-spin-correctly-on-sgb
[H38]: https://github.com/pret/pokered/wiki/%5BARCHIVED%5D-Bugs-and-Glitches#the-item-finder-wont-detect-items-at-x-or-y-coordinate-0
[H39]: https://github.com/pret/pokered/wiki/%5BARCHIVED%5D-Bugs-and-Glitches#npcs-on-the-overworld-arent-restricted-correctly
[H4]: https://github.com/pret/pokered/wiki/%5BARCHIVED%5D-Bugs-and-Glitches#substitute-may-leave-the-user-with-0-hp-after-its-used
[H40]: https://github.com/pret/pokered/wiki/%5BARCHIVED%5D-Bugs-and-Glitches#npcs-can-treat-the-bottom-row-or-the-rightmost-column-of-a-map-as-offscreen
[H41]: https://github.com/pret/pokered/wiki/%5BARCHIVED%5D-Bugs-and-Glitches#npc-movement-delay-can-be-higher-than-it-should-be
[H42]: https://github.com/pret/pokered/wiki/%5BARCHIVED%5D-Bugs-and-Glitches#npcs-can-randomly-load-at-the-corner-of-the-screen-when-you-first-enter-an-area
[H43]: https://github.com/pret/pokered/wiki/%5BARCHIVED%5D-Bugs-and-Glitches#npcs-can-be-stopped-by-holding-down-a-at-the-left-side-of-the-route-12-gate-binoculars
[H44]: https://github.com/pret/pokered/wiki/%5BARCHIVED%5D-Bugs-and-Glitches#trainers-end-battle-text-2-isnt-read-correctly
[H45]: https://github.com/pret/pokered/wiki/%5BARCHIVED%5D-Bugs-and-Glitches#random-items-can-cause-pok%C3%A9mon-to-evolve
[H46]: https://github.com/pret/pokered/wiki/%5BARCHIVED%5D-Bugs-and-Glitches#erroneous-stone-evolutions-can-cause-pok%C3%A9mon-to-evolve
[H47]: https://github.com/pret/pokered/wiki/%5BARCHIVED%5D-Bugs-and-Glitches#using-the-pok%C3%A9doll-on-the-ghost-marowak-can-allow-you-to-sequence-break
[H48]: https://github.com/pret/pokered/wiki/%5BARCHIVED%5D-Bugs-and-Glitches#glitch-pok%C3%A9mon-can-corrupt-sram
[H49]: https://github.com/pret/pokered/wiki/%5BARCHIVED%5D-Bugs-and-Glitches#glitch-moves-can-have-variable-pp
[H5]: https://github.com/pret/pokered/wiki/%5BARCHIVED%5D-Bugs-and-Glitches#dual-type-move-effectiveness-may-be-misreported
[H50]: https://github.com/pret/pokered/wiki/%5BARCHIVED%5D-Bugs-and-Glitches#smoke-puffs-from-strength-boulders-dont-show-up-correctly
[H51]: https://github.com/pret/pokered/wiki/%5BARCHIVED%5D-Bugs-and-Glitches#fainted-parties-can-be-walked-around-with-through-resets-if-poisoned
[H52]: https://github.com/pret/pokered/wiki/%5BARCHIVED%5D-Bugs-and-Glitches#collisioncheckonwater-doesnt-properly-check-for-whether-to-surf-or-not
[H53]: https://github.com/pret/pokered/wiki/%5BARCHIVED%5D-Bugs-and-Glitches#getbattletransitionid_isdungeonmap-fails-to-recognize-some-maps-as-dungeon-maps
[H54]: https://github.com/pret/pokered/wiki/%5BARCHIVED%5D-Bugs-and-Glitches#the-slot-machines-tile-loading-routine-loads-too-many-tiles
[H55]: https://github.com/pret/pokered/wiki/%5BARCHIVED%5D-Bugs-and-Glitches#the-lucky-slot-machine-in-the-game-corner-doesnt-stop-when-it-should-if-you-get-a-7
[H56]: https://github.com/pret/pokered/wiki/%5BARCHIVED%5D-Bugs-and-Glitches#the-lucky-slot-machine-in-the-game-corner-doesnt-stop-when-it-should-if-there-are-two-7s-or-bars-on-the-middle-or-bottom-of-the-wheel
[H57]: https://github.com/pret/pokered/wiki/%5BARCHIVED%5D-Bugs-and-Glitches#the-hidden-40-coin-stash-in-the-game-corner-only-gives-half
[H58]: https://github.com/pret/pokered/wiki/%5BARCHIVED%5D-Bugs-and-Glitches#the-splash-screen-adds-2-more-stars-than-it-should
[H59]: https://github.com/pret/pokered/wiki/%5BARCHIVED%5D-Bugs-and-Glitches#the-pc-screen-in-the-healing-machine-doesnt-flash-correctly
[H6]: https://github.com/pret/pokered/wiki/%5BARCHIVED%5D-Bugs-and-Glitches#hp-draining-moves-and-dream-eater-may-hit-when-they-shouldnt
[H60]: https://github.com/pret/pokered/wiki/%5BARCHIVED%5D-Bugs-and-Glitches#getname-applies-to-all-names-rather-than-only-item-names
[H61]: https://github.com/pret/pokered/wiki/%5BARCHIVED%5D-Bugs-and-Glitches#wd732-isnt-cleared-when-starting-a-new-game-at-the-cycling-road
[H62]: https://github.com/pret/pokered/wiki/%5BARCHIVED%5D-Bugs-and-Glitches#bad-emulators-cause-the-ed-tile-to-not-display-correctly
[H63]: https://github.com/pret/pokered/wiki/%5BARCHIVED%5D-Bugs-and-Glitches#the-player-can-escape-from-the-safari-zone-by-resetting-the-game-or-via-poison-damage
[H64]: https://github.com/pret/pokered/wiki/%5BARCHIVED%5D-Bugs-and-Glitches#NPCs-can-receive-the-wrong-movement-byte-and-behave-incorrectly
[H65]: https://github.com/pret/pokered/wiki/%5BARCHIVED%5D-Bugs-and-Glitches#Tile-collision-detection-while-on-certain-tiles-causes-bad-performance-and-strange-behaviour-if-more-tiles-are-added-to-collision-arrays
[H66]: https://github.com/pret/pokered/wiki/%5BARCHIVED%5D-Bugs-and-Glitches#Fix-Trainer-Fly-Glitch
[H67]: https://github.com/pret/pokered/wiki/%5BARCHIVED%5D-Bugs-and-Glitches#Disable-fishing-and-surfing-in-statues
[H68]: https://github.com/pret/pokered/wiki/%5BARCHIVED%5D-Bugs-and-Glitches#Stuck-in-the-wall-when-following-Oak-to-his-Lab
[H69]: https://github.com/pret/pokered/wiki/%5BARCHIVED%5D-Bugs-and-Glitches#sliding-of-trainer-and-pok%C3%A9mon-graphics-can-cause-tearing
[H7]: https://github.com/pret/pokered/wiki/%5BARCHIVED%5D-Bugs-and-Glitches#pp-restoring-items-do-not-account-for-pp-ups-when-used
[H70]: https://github.com/pret/pokered/wiki/%5BARCHIVED%5D-Bugs-and-Glitches#the-lower---right-tile-of-pok%C3%A9mon-backsprites-are-deleted-when-sliding-offscreen
[H71]: https://github.com/pret/pokered/wiki/%5BARCHIVED%5D-Bugs-and-Glitches#minimize-and-substitute-can-cause-sprite-glitches-with-enemy-pok%C3%A9mon
[H72]: https://github.com/pret/pokered/wiki/%5BARCHIVED%5D-Bugs-and-Glitches#oam-updates-can-be-interrupted-by-v-blank
[H73]: https://github.com/pret/pokered/wiki/%5BARCHIVED%5D-Bugs-and-Glitches#trainer-card-transition-screens-can-show-brief-garbage-on-dmg
[H74]: https://github.com/pret/pokered/wiki/%5BARCHIVED%5D-Bugs-and-Glitches#Double-Edge-looks-weird-when-the-opponent-uses-it
[H75]: https://github.com/pret/pokered/wiki/%5BARCHIVED%5D-Bugs-and-Glitches#the-15th-sprite-on-a-map-can-be-rendered-in-the-wrong-position-when-it-first-shows-onscreen
[H76]: https://github.com/pret/pokered/wiki/%5BARCHIVED%5D-Bugs-and-Glitches#pewter-gym-youngster-sprite-glitch
[H77]: https://github.com/pret/pokered/wiki/%5BARCHIVED%5D-Bugs-and-Glitches#the-battle-victory-music-can-sometimes-play-at-the-wrong-time
[H78]: https://github.com/pret/pokered/wiki/%5BARCHIVED%5D-Bugs-and-Glitches#prof-oaks-lab-music-can-sometimes-play-with-a-channel-cut-off
[H79]: https://github.com/pret/pokered/wiki/%5BARCHIVED%5D-Bugs-and-Glitches#the-acquired-an-item-jingle-can-sometimes-be-cut-off
[H8]: https://github.com/pret/pokered/wiki/%5BARCHIVED%5D-Bugs-and-Glitches#unexpected-counter-damage
[H80]: https://github.com/pret/pokered/wiki/%5BARCHIVED%5D-Bugs-and-Glitches#the-audio-engine-may-borrow-from-the-high-byte-of-the-wrong-frequency
[H81]: https://github.com/pret/pokered/wiki/%5BARCHIVED%5D-Bugs-and-Glitches#articunos-cry-may-get-distorted-when-you-see-it-in-the-binoculars-on-route-15fossils-play-their-pok%C3%A9mons-cry-when-they-shouldnt-in-pewter-museum
[H82]: https://github.com/pret/pokered/wiki/%5BARCHIVED%5D-Bugs-and-Glitches#the-prof-oak-introduction-uses-nidorinas-cry-instead-of-nidorinos
[H83]: https://github.com/pret/pokered/wiki/%5BARCHIVED%5D-Bugs-and-Glitches#the-text-used-by-prof-oak-when-he-gives-you-5-pok%C3%A9balls-overwrites-the-second-line-with-the-last-line
[H84]: https://github.com/pret/pokered/wiki/%5BARCHIVED%5D-Bugs-and-Glitches#an-in-game-trade-npc-talks-about-an-evolving-raichu
[H85]: https://github.com/pret/pokered/wiki/%5BARCHIVED%5D-Bugs-and-Glitches#the-text-used-by-one-of-the-route-8-battles-has-text-cut-off
[H86]: https://github.com/pret/pokered/wiki/%5BARCHIVED%5D-Bugs-and-Glitches#the-lucky-slot-machine-in-the-game-corner-can-be-the-nonexistent-slot-machine-255--1
[H87]: https://github.com/pret/pokered/wiki/%5BARCHIVED%5D-Bugs-and-Glitches#The-player-doesnt-face-the-guard-in-the-route-8-gate-when-stopped-by-him
[H88]: https://github.com/pret/pokered/wiki/%5BARCHIVED%5D-Bugs-and-Glitches#the-lift-key-can-be-immediately-grabbed-after-the-rocket-grunt-drops-it
[H89]: https://github.com/pret/pokered/wiki/%5BARCHIVED%5D-Bugs-and-Glitches#the-silph-co-elevator-can-exhibit-strange-behavior-on-the-11th-floor
[H9]: https://github.com/pret/pokered/wiki/%5BARCHIVED%5D-Bugs-and-Glitches#bide-damage-doesnt-get-cleared-properly-in-link-battles-if-you-are-the-host
[H90]: https://github.com/pret/pokered/wiki/%5BARCHIVED%5D-Bugs-and-Glitches#saving-mr-fuji-and-warping-to-his-house-doesnt-let-you-immediately-leave
[H91]: https://github.com/pret/pokered/wiki/%5BARCHIVED%5D-Bugs-and-Glitches#PokemonTower2FRivalEncounterEventCoords-doesnt-have-a-proper-ending-terminator
[H92]: https://github.com/pret/pokered/wiki/%5BARCHIVED%5D-Bugs-and-Glitches#battles-can-get-stuck-in-a-disabled-state-causing-softlocks
[H93]: https://github.com/pret/pokered/wiki/%5BARCHIVED%5D-Bugs-and-Glitches#saves-corrupted-by-mid-save-shutoff-are-not-handled
[H94]: https://github.com/pret/pokered/wiki/%5BARCHIVED%5D-Bugs-and-Glitches#multiple-dialogs-are-able-to-be-held-on-screen-with-the-A-button
[GC01]: https://glitchcity.wiki/wiki/List_of_natural_glitches_in_Generation_I?oldid=54698
[GC02]: https://glitchcity.wiki/wiki/Master_glitch_directory_%28Generation_I%29?oldid=28142
[GC03]: https://glitchcity.wiki/wiki/8_8_%280x7C%29_grass_and_rock_surfing_glitch?oldid=54708
[GC04]: https://glitchcity.wiki/wiki/Activating_events_while_facing_the_wrong_way?oldid=50709
[GC05]: https://glitchcity.wiki/wiki/Bicycle_music_hole_glitch?oldid=50923
[GC06]: https://glitchcity.wiki/wiki/Cable_Club_escape_glitch?oldid=50713
[GC07]: https://glitchcity.wiki/wiki/Cable_Club_Glitch_City_transition?oldid=50916
[GC08]: https://glitchcity.wiki/wiki/Cable_Club_unlinked_maps?oldid=50714
[GC09]: https://glitchcity.wiki/wiki/Celadon_looping_map_trick?oldid=50715
[GC10]: https://glitchcity.wiki/wiki/Coastal_flooding?oldid=56694
[GC11]: https://glitchcity.wiki/wiki/Cycling_Road_sign_glitch?oldid=50924
[GC12]: https://glitchcity.wiki/wiki/Cycling_Road_with_no_Bicycle?oldid=50722
[GC13]: https://glitchcity.wiki/wiki/D09B_sprite_animation_glitches?oldid=56696
[GC14]: https://glitchcity.wiki/wiki/Dig_Rocket_battle_skip?oldid=50728
[GC15]: https://glitchcity.wiki/wiki/Disabling_NPC_animations_glitch?oldid=50920
[GC16]: https://glitchcity.wiki/wiki/Ditto_DV_manipulation?oldid=50729
[GC17]: https://glitchcity.wiki/wiki/Double_rival_at_the_league_gate?oldid=56699
[GC18]: https://glitchcity.wiki/wiki/Duplicate_key_items_glitch?oldid=50732
[GC19]: https://glitchcity.wiki/wiki/Escape_sprite_handling_glitch?oldid=50922
[GC20]: https://glitchcity.wiki/wiki/Evolving_Raichu_localization_error?oldid=50925
[GC21]: https://glitchcity.wiki/wiki/Expanded_PC_item_documentation_%28Generation_I%29?oldid=45256
[GC22]: https://glitchcity.wiki/wiki/Expanded_Pok%C3%A9dex?oldid=50995
[GC23]: https://glitchcity.wiki/wiki/Expanded_Pok%C3%A9mon_Storage_System?oldid=50737
[GC24]: https://glitchcity.wiki/wiki/Frame_block_copier?oldid=50740
[GC25]: https://glitchcity.wiki/wiki/Game_Freak_logo_artifacts?oldid=56705
[GC26]: https://glitchcity.wiki/wiki/Get_Master_Ball_without_fighting_Giovanni?oldid=56708
[GC27]: https://glitchcity.wiki/wiki/Ghost_Bicycle_glitch?oldid=50743
[GC28]: https://glitchcity.wiki/wiki/Glitch_Dimension?oldid=48979
[GC29]: https://glitchcity.wiki/wiki/Glitch_encounter_systems_%280xD057_%26_0xD056%29?oldid=54712
[GC30]: https://glitchcity.wiki/wiki/Go_to_Agatha_from_Lance_glitch?oldid=56738
[GC31]: https://glitchcity.wiki/wiki/Gym_statue_text_manipulation?oldid=50749
[GC32]: https://glitchcity.wiki/wiki/Infinite_Blaine_door?oldid=56727
[GC33]: https://glitchcity.wiki/wiki/Instant_victory_%28Generation_I%29?oldid=56730
[GC34]: https://glitchcity.wiki/wiki/International_%27dokokashira_door_glitch%27?oldid=50997
[GC35]: https://glitchcity.wiki/wiki/International_trades_involving_Japanese_games?oldid=25463
[GC36]: https://glitchcity.wiki/wiki/Item_stack_duplication_glitch?oldid=50755
[GC37]: https://glitchcity.wiki/wiki/Item_underflow_glitch_%28event_method%29?oldid=50756
[GC38]: https://glitchcity.wiki/wiki/Landing_on_an_NPC?oldid=50938
[GC39]: https://glitchcity.wiki/wiki/Maximum_stat_glitch?oldid=56706
[GC40]: https://glitchcity.wiki/wiki/Meta-map_script_activation?oldid=56676
[GC41]: https://glitchcity.wiki/wiki/Move_0x00_corruption_%28Generation_I%29?oldid=57173
[GC42]: https://glitchcity.wiki/wiki/Mr._Fuji%27s_house_door_glitch?oldid=50941
[GC43]: https://glitchcity.wiki/wiki/Multi-hit_Pay_Day_earnings_glitch?oldid=50761
[GC44]: https://glitchcity.wiki/wiki/NPC_binoculars_glitch?oldid=56736
[GC45]: https://glitchcity.wiki/wiki/Partial_trapping_move_Mirror_Move_link_battle_glitch?oldid=50769
[GC46]: https://glitchcity.wiki/wiki/Participants_glitch_%28Generation_I%29?oldid=50770
[GC47]: https://glitchcity.wiki/wiki/Party_scrolling_memory_corruption?oldid=50771
[GC48]: https://glitchcity.wiki/wiki/Poison_step_avoidance?oldid=56447
[GC49]: https://glitchcity.wiki/wiki/Pok%C3%A9mon_Bank_0xFF_Pok%C3%A9mon_glitch?oldid=55535
[GC50]: https://glitchcity.wiki/wiki/Pok%C3%A9mon_League_glitch_maps_0xED-0xEE,_0xF1-0xF4_%28Red_%26_Blue%29?oldid=54710
[GC51]: https://glitchcity.wiki/wiki/Pok%C3%A9mon_merge_glitch?oldid=57207
[GC52]: https://glitchcity.wiki/wiki/Pok%C3%A9mon_No._152?oldid=49749
[GC53]: https://glitchcity.wiki/wiki/PP_restore_glitch?oldid=50946
[GC54]: https://glitchcity.wiki/wiki/Professor_Oak_Trainer_glitch?oldid=50776
[GC55]: https://glitchcity.wiki/wiki/Professor_Oak%27s_lab_music_glitch?oldid=50947
[GC56]: https://glitchcity.wiki/wiki/Professor_Oak%27s_lab_tilemap_corruption_glitch?oldid=50948
[GC57]: https://glitchcity.wiki/wiki/Guides:Removing_Snorlax?oldid=46936
[GC58]: https://glitchcity.wiki/wiki/Safari_Zone_trainer_item_toss_glitch?oldid=49739
[GC59]: https://glitchcity.wiki/wiki/Self-referential_control_character_abuse?oldid=51709
[GC60]: https://glitchcity.wiki/wiki/Silph_Co._11F_tenth_warp_glitch?oldid=50789
[GC61]: https://glitchcity.wiki/wiki/Silph_Co._PC_glitch?oldid=50790
[GC62]: https://glitchcity.wiki/wiki/Stand_on_a_tree?oldid=50791
[GC63]: https://glitchcity.wiki/wiki/Submerge_glitch?oldid=48669
[GC64]: https://glitchcity.wiki/wiki/Substitute_glitch_%28disambiguation%29?oldid=49717
[GC65]: https://glitchcity.wiki/wiki/Surf_down_glitch?oldid=50712
[GC66]: https://glitchcity.wiki/wiki/Trainer_Card_transition_screens?oldid=50955
[GC67]: https://glitchcity.wiki/wiki/Unidentified_ghost_still_registers_seen?oldid=54693
[GC68]: https://glitchcity.wiki/wiki/Vending_machine_purchase_glitch?oldid=50959
[GC69]: https://glitchcity.wiki/wiki/Viridian_Forest_0xF8FF_glitch?oldid=50817
[GC70]: https://glitchcity.wiki/wiki/Walk_on_water_through_Surf?oldid=50818
[GC71]: https://glitchcity.wiki/wiki/Walk_through_walls_%28disambiguation%29?oldid=49429
[GC72]: https://glitchcity.wiki/wiki/Yami_Shop_glitch?oldid=56776
[GC73]: https://glitchcity.wiki/wiki/Zero_maximum_HP_glitch?oldid=56396
[GC01a]: https://glitchcity.wiki/wiki/Freeze_top_move_selection_glitch?oldid=50998
[GC01b]: https://glitchcity.wiki/wiki/Hyper_Beam_automatic_selection_glitch?oldid=50999
[GC01c]: https://glitchcity.wiki/wiki/Mute_Fuchsia_City_or_Cerulean_City?oldid=56405
[GC01d]: https://glitchcity.wiki/wiki/Revived_Pikachu_desync?oldid=54440
[GC01e]: https://glitchcity.wiki/wiki/Pok%C3%A9mon_cloning_%28Generation_I%29?oldid=49458
[GC01f]: https://glitchcity.wiki/wiki/Stat_modification_glitches?oldid=54626
[GC01g]: https://glitchcity.wiki/wiki/Screen_move_stat_overflow_glitch?oldid=54673
[GC01h]: https://glitchcity.wiki/wiki/Trainer_AI_quirks_%28Generation_I%29?oldid=56815
[GC01i]: https://glitchcity.wiki/wiki/Stuck_in_the_lab_wall?oldid=49419
[GC01j]: https://glitchcity.wiki/wiki/Defeat_Marowak_with_a_Poke_Doll?oldid=56453
[GC01k]: https://glitchcity.wiki/wiki/NPC_walking_behavior_glitches?oldid=56429
[GC01l]: https://glitchcity.wiki/wiki/Old_man_full_box_glitch?oldid=49773
[GC01m]: https://glitchcity.wiki/wiki/Saffron_Gym_glitch?oldid=48781
[GC01n]: https://glitchcity.wiki/wiki/See_a_Ghost_without_a_Silph_Scope?oldid=54692
[L]: https://archives.glitchcity.info/forums/board-107/thread-7130/page-0.html
[M]: https://www.smogon.com/resources/competitive/rb/rby_mechanics_guide
[P23]: https://github.com/TiKevin83/pokeyellow/blob/75d4704f5f656609b99c0dc4fdbce32bfec801f0/docs/bugs_and_glitches.md#L23
[P38]: https://github.com/TiKevin83/pokeyellow/blob/75d4704f5f656609b99c0dc4fdbce32bfec801f0/docs/bugs_and_glitches.md#L38
[P56]: https://github.com/TiKevin83/pokeyellow/blob/75d4704f5f656609b99c0dc4fdbce32bfec801f0/docs/bugs_and_glitches.md#L56
[S]: https://forums.serebii.net/threads/missingno-and-glitches-talk-about-them-here.76413/page-109
[SY011]: https://github.com/CreamElDudJafar/StaticYellow/commit/0dd0c357aebca680fe52ae8c1e4668990c19d05e
[SY014]: https://github.com/CreamElDudJafar/StaticYellow/commit/e7c9ba3ce4179f4a24a86e833129f39f8fa86f6b
[SY016]: https://github.com/CreamElDudJafar/StaticYellow/commit/54ad7d8b645ba288155a545c6e33aa2d4702377f
[SY027]: https://github.com/CreamElDudJafar/StaticYellow/blob/eee46f5e2b7466ae3c9da447552879f074741a6e/engine/battle/core.asm#L5621-L5622
[SY034]: https://github.com/CreamElDudJafar/StaticYellow/blob/eee46f5e2b7466ae3c9da447552879f074741a6e/docs/bugs_and_glitches.md#L22
[SY035]: https://github.com/CreamElDudJafar/StaticYellow/blob/eee46f5e2b7466ae3c9da447552879f074741a6e/docs/bugs_and_glitches.md#L37
[SY036]: https://github.com/CreamElDudJafar/StaticYellow/commit/59088474a43f85dc4cf65a90f6ca92c1b104c4ee
[SY048]: https://github.com/CreamElDudJafar/StaticYellow/commit/e9506702f380eaa083bcd23faecb45a39b79ae72
[SY049]: https://github.com/CreamElDudJafar/StaticYellow/commit/eb5d140591429e7e66a9aa8ea36a8d0b21102deb
[SY052]: https://github.com/CreamElDudJafar/StaticYellow/commit/678ed3ca2ab6a61c603ffec9eed97831b5d53868
[SY069]: https://github.com/CreamElDudJafar/StaticYellow/blob/eee46f5e2b7466ae3c9da447552879f074741a6e/engine/pokemon/evos_moves.asm#L12
[SY071]: https://github.com/CreamElDudJafar/StaticYellow/commit/99ec3a47560432166e86d9114c77088bcb6570c8
[SY072]: https://github.com/CreamElDudJafar/StaticYellow/commit/f6db3bd022f70c5148f10b671c1ce632524a3b64
[SY073]: https://github.com/CreamElDudJafar/StaticYellow/commit/8323a863fd924b6d25f164db413ec41d182f6b0e
[SY074]: https://github.com/CreamElDudJafar/StaticYellow/commit/981cf3ed1808f4a86c220125cef1acf86499d5fb
[SY076]: https://github.com/CreamElDudJafar/StaticYellow/commit/b9749c1ba46ed67783f0b5d072c915ada83f5e66
[SY077]: https://github.com/CreamElDudJafar/StaticYellow/commit/fdf86ce0c0ecee6aa38a659f0b275c810163d443
[SY080]: https://github.com/CreamElDudJafar/StaticYellow/commit/3e540c64456b0f5bfbd38f3602f9f0a64d143c4d
[SY081]: https://github.com/CreamElDudJafar/StaticYellow/blob/eee46f5e2b7466ae3c9da447552879f074741a6e/engine/battle/move_effects/heal.asm#L14-L16
[SY082]: https://github.com/CreamElDudJafar/StaticYellow/commit/55667ae649d64c9468349c74e50a9ca8b66b1322
[SY085]: https://github.com/CreamElDudJafar/StaticYellow/blob/eee46f5e2b7466ae3c9da447552879f074741a6e/engine/battle/core.asm#L385
[SY087]: https://github.com/CreamElDudJafar/StaticYellow/commit/f1af379234a23ea2ebc6af1b619bf9f5e3b3e708
[SY095]: https://github.com/CreamElDudJafar/StaticYellow/blob/eee46f5e2b7466ae3c9da447552879f074741a6e/engine/battle/core.asm#L3035
[SY096]: https://github.com/CreamElDudJafar/StaticYellow/commit/6785533ebc0c12efb7c6e91f73d59ae223eb9587
[SY097]: https://github.com/CreamElDudJafar/StaticYellow/commit/70f44fc7fb06d48b24d9574801f8bc4a0f0d1827
[SY098]: https://github.com/CreamElDudJafar/StaticYellow/blob/eee46f5e2b7466ae3c9da447552879f074741a6e/engine/battle/core.asm#L5264-L5269
[SY106]: https://github.com/CreamElDudJafar/StaticYellow/blob/eee46f5e2b7466ae3c9da447552879f074741a6e/engine/battle/core.asm#L598
[SY109]: https://github.com/CreamElDudJafar/StaticYellow/blob/eee46f5e2b7466ae3c9da447552879f074741a6e/engine/battle/trainer_ai.asm#L742-L745
[SY110]: https://github.com/CreamElDudJafar/StaticYellow/blob/eee46f5e2b7466ae3c9da447552879f074741a6e/docs/bugs_and_glitches.md#L58
[SY114]: https://github.com/CreamElDudJafar/StaticYellow/commit/96f6afb9fbd765122f8a8f44e0d1b076f7cb5561
[SY115]: https://github.com/CreamElDudJafar/StaticYellow/commit/9c17042f377eb2aad3445ce750e0ec02404ae47a
[SY117]: https://github.com/CreamElDudJafar/StaticYellow/blob/eee46f5e2b7466ae3c9da447552879f074741a6e/engine/battle/core.asm#L839-L840
[SY118]: https://github.com/CreamElDudJafar/StaticYellow/blob/eee46f5e2b7466ae3c9da447552879f074741a6e/engine/battle/core.asm#L4155-L4156
[SY123]: https://github.com/CreamElDudJafar/StaticYellow/blob/eee46f5e2b7466ae3c9da447552879f074741a6e/engine/battle/effects.asm#L539-L540
[SY124]: https://github.com/CreamElDudJafar/StaticYellow/blob/eee46f5e2b7466ae3c9da447552879f074741a6e/engine/battle/effects.asm#L733-L737
[SY125]: https://github.com/CreamElDudJafar/StaticYellow/commit/28403b175273d77ad7c80c4b09d0fd6842fd5859
[SY128]: https://github.com/CreamElDudJafar/StaticYellow/blob/eee46f5e2b7466ae3c9da447552879f074741a6e/engine/battle/experience.asm#L195
[SY132]: https://github.com/CreamElDudJafar/StaticYellow/commit/7216540e93e76275aea0cf0e3212d37ddefddaef
[SY136]: https://github.com/CreamElDudJafar/StaticYellow/commit/c1ca0591dba1ae98132eee75ed75ffb351f85036
[SY137]: https://github.com/CreamElDudJafar/StaticYellow/commit/005a7c0e6007b8443adc86de570b639b3e7476eb
[SY140]: https://github.com/CreamElDudJafar/StaticYellow/commit/e6142990d2a1bc4094bf326ee5a74688e953a8ab
[SY141]: https://github.com/CreamElDudJafar/StaticYellow/blob/eee46f5e2b7466ae3c9da447552879f074741a6e/engine/battle/core.asm#L2232-L2237
[SY145]: https://github.com/CreamElDudJafar/StaticYellow/commit/15d05f24a222f01adcfe886b6871176d22e258bb
[SY146]: https://github.com/CreamElDudJafar/StaticYellow/commit/de20c5a745c6e87caca17118acc397ac9918904e
[SY147]: https://github.com/CreamElDudJafar/StaticYellow/commit/808caaf2b20a470af34145fafaf024d6b9bc07f0
[SY149]: https://github.com/CreamElDudJafar/StaticYellow/commit/56d4e77ca0626aeec4946fcc7d8d69dba2d545d0
[SY150]: https://github.com/CreamElDudJafar/StaticYellow/blob/eee46f5e2b7466ae3c9da447552879f074741a6e/engine/overworld/movement.asm#L675-L680
[SY152]: https://github.com/CreamElDudJafar/StaticYellow/commit/2a845291d6d8e6ba9e11acc3fa7158e9555537de
[SY154]: https://github.com/CreamElDudJafar/StaticYellow/commit/00b27d58a1b306ebf6522354ee65002eef624b3a
[SY156]: https://github.com/CreamElDudJafar/StaticYellow/commit/9f5abd85557dc6049a4a9dc021a9d563ce4e3ee6
[SY157]: https://github.com/CreamElDudJafar/StaticYellow/blob/eee46f5e2b7466ae3c9da447552879f074741a6e/home/overworld.asm#L1768-L1772
[SY158]: https://github.com/CreamElDudJafar/StaticYellow/commit/087ed9ee1a30f90136c3a745f8e10e02e76e2ed2
[SY159]: https://github.com/CreamElDudJafar/StaticYellow/commit/ff95af9bec81ca26f0e79472835ee539ef078f59
[SY160]: https://github.com/CreamElDudJafar/StaticYellow/commit/71fe93a71c8ff12b0b78f4fd9e92ba416c209749
[SY161]: https://github.com/CreamElDudJafar/StaticYellow/commit/cac3a72f8fbb357ece742a7c1ad760227916a8c2
[SY162]: https://github.com/CreamElDudJafar/StaticYellow/commit/20dec32f9db32b01c3341b8a91ac55f7fcf9daf0
[SY163]: https://github.com/CreamElDudJafar/StaticYellow/commit/86b2c4234ca5b923737b7965a902fc7671b870f4
[SY164]: https://github.com/CreamElDudJafar/StaticYellow/blob/eee46f5e2b7466ae3c9da447552879f074741a6e/home/names2.asm#L21-L29
[SY166]: https://github.com/CreamElDudJafar/StaticYellow/commit/be6b0667a27a2c165cd826882d45051518964fe7
[SY169]: https://github.com/CreamElDudJafar/StaticYellow/blob/eee46f5e2b7466ae3c9da447552879f074741a6e/engine/battle/core.asm#L1358
[SY170]: https://github.com/CreamElDudJafar/StaticYellow/commit/c1d3c9e6e789157eb79d8b5f174828c4474cbb61
[SY175]: https://github.com/CreamElDudJafar/StaticYellow/commit/1b6aba0190f03518c1c5cd427da715ebc15128eb
[SY176]: https://github.com/CreamElDudJafar/StaticYellow/commit/7b596db6a844f8d8b95820b55cf087573aa0b613
[SY177]: https://github.com/CreamElDudJafar/StaticYellow/commit/f873dc0ee1d1bf7c46c3fa410c0a56668713991f
[SY179]: https://github.com/CreamElDudJafar/StaticYellow/commit/8994e749ac6a26cf46f09719cf0285e7467b26ca
[SY181]: https://github.com/CreamElDudJafar/StaticYellow/commit/e162ed46ed7aa3f60c0b039c9d61d968074a3aa8
[SY184]: https://github.com/CreamElDudJafar/StaticYellow/commit/ca85358ff6b80527ec48ff0e6362de431e45f5de
[SY187]: https://github.com/CreamElDudJafar/StaticYellow/commit/96cb476fd20da0b3deced15fa6915e9713a008f3
[SY188]: https://github.com/CreamElDudJafar/StaticYellow/commit/3cc949f442ee2445e4cd13eb7451161475d370d3
[SY189]: https://github.com/CreamElDudJafar/StaticYellow/commit/4a0240abc560f28fa4afbea27d5581c00380bcd6
[SY217]: https://github.com/CreamElDudJafar/StaticYellow/blob/eee46f5e2b7466ae3c9da447552879f074741a6e/engine/events/elevator.asm#L37-L40
[SY239]: https://github.com/CreamElDudJafar/StaticYellow/blob/eee46f5e2b7466ae3c9da447552879f074741a6e/engine/battle/core.asm#L5712
[SY247]: https://github.com/CreamElDudJafar/StaticYellow/commit/ab998498f1ea5ee9f35abc4594b5fd54e11e35df
[SY248]: https://github.com/CreamElDudJafar/StaticYellow/commit/c5960b84e876e1a4d1a1d17de4e4793139713b58
[SY249]: https://github.com/CreamElDudJafar/StaticYellow/commit/ce2e891c495c8b3705b83d07ee53486fe871dacd
[SY250]: https://github.com/CreamElDudJafar/StaticYellow/commit/028cfec4b8f38f2016c99adc1943766aed652a0c
[SY251]: https://github.com/CreamElDudJafar/StaticYellow/commit/75c71cc438794e3cf6931192d24f494dd8b9094c
[SY252]: https://github.com/CreamElDudJafar/StaticYellow/blob/eee46f5e2b7466ae3c9da447552879f074741a6e/engine/events/pokecenter.asm#L16-L18
[SY253]: https://github.com/CreamElDudJafar/StaticYellow/commit/5c31bbdab47708ab92ba2ebeffe6094cd31dc972
[T1]: tcrf-bugs.md#L1
[T109]: tcrf-bugs.md#L109
[T112]: tcrf-bugs.md#L112
[T116]: tcrf-bugs.md#L116
[T119]: tcrf-bugs.md#L119
[T124]: tcrf-bugs.md#L124
[T154]: tcrf-bugs.md#L154
[T176]: tcrf-bugs.md#L176
[T186]: tcrf-bugs.md#L186
[T196]: tcrf-bugs.md#L196
[T200]: tcrf-bugs.md#L200
[T206]: tcrf-bugs.md#L206
[T228]: tcrf-bugs.md#L228
[T235]: tcrf-bugs.md#L235
[T239]: tcrf-bugs.md#L239
[T243]: tcrf-bugs.md#L243
[T248]: tcrf-bugs.md#L248
[T251]: tcrf-bugs.md#L251
[T258]: tcrf-bugs.md#L258
[T267]: tcrf-bugs.md#L267
[T27]: tcrf-bugs.md#L27
[T272]: tcrf-bugs.md#L272
[T279]: tcrf-bugs.md#L279
[T287]: tcrf-bugs.md#L287
[T294]: tcrf-bugs.md#L294
[T308]: tcrf-bugs.md#L308
[T319]: tcrf-bugs.md#L319
[T324]: tcrf-bugs.md#L324
[T33]: tcrf-bugs.md#L33
[T334]: tcrf-bugs.md#L334
[T337]: tcrf-bugs.md#L337
[T340]: tcrf-bugs.md#L340
[T343]: tcrf-bugs.md#L343
[T350]: tcrf-bugs.md#L350
[T358]: tcrf-bugs.md#L358
[T361]: tcrf-bugs.md#L361
[T373]: tcrf-bugs.md#L373
[T389]: tcrf-bugs.md#L389
[T39]: tcrf-bugs.md#L39
[T394]: tcrf-bugs.md#L394
[T399]: tcrf-bugs.md#L399
[T402]: tcrf-bugs.md#L402
[T410]: tcrf-bugs.md#L410
[T413]: tcrf-bugs.md#L413
[T418]: tcrf-bugs.md#L418
[T421]: tcrf-bugs.md#L421
[T424]: tcrf-bugs.md#L424
[T429]: tcrf-bugs.md#L429
[T438]: tcrf-bugs.md#L438
[T441]: tcrf-bugs.md#L441
[T461]: tcrf-bugs.md#L461
[T464]: tcrf-bugs.md#L464
[T469]: tcrf-bugs.md#L469
[T472]: tcrf-bugs.md#L472
[T479]: tcrf-bugs.md#L479
[T484]: tcrf-bugs.md#L484
[T500]: tcrf-bugs.md#L500
[T505]: tcrf-bugs.md#L505
[T51]: tcrf-bugs.md#L51
[T59]: tcrf-bugs.md#L59
[T6]: tcrf-bugs.md#L6
[T65]: tcrf-bugs.md#L65
[T68]: tcrf-bugs.md#L68
[T72]: tcrf-bugs.md#L72
[T76]: tcrf-bugs.md#L76
[T92]: tcrf-bugs.md#L92
[W01]: https://bulbapedia.bulbagarden.net/wiki/List_of_overworld_glitches_in_Generation_I#0_ERROR_glitch
[W02]: https://bulbapedia.bulbagarden.net/wiki/List_of_overworld_glitches_in_Generation_I#Cable_Club_escape
[W03]: https://bulbapedia.bulbagarden.net/wiki/List_of_overworld_glitches_in_Generation_I#Cycling_Road_access_requirement_bypassing
[W04]: https://bulbapedia.bulbagarden.net/wiki/List_of_overworld_glitches_in_Generation_I#Game_Corner_10-coin_tile_oversight
[W05]: https://bulbapedia.bulbagarden.net/wiki/List_of_overworld_glitches_in_Generation_I#Game_Corner_40-coin_tile_oversight
[W06]: https://bulbapedia.bulbagarden.net/wiki/List_of_overworld_glitches_in_Generation_I#Ghost_Bicycle_glitch
[W07]: https://bulbapedia.bulbagarden.net/wiki/List_of_overworld_glitches_in_Generation_I#Glitch_City
[W08]: https://bulbapedia.bulbagarden.net/wiki/List_of_overworld_glitches_in_Generation_I#Invisible_grass_oversight
[W09]: https://bulbapedia.bulbagarden.net/wiki/List_of_overworld_glitches_in_Generation_I#Professor_Oak%27s_Pok%C3%A9_Balls_glitch
[W10]: https://bulbapedia.bulbagarden.net/wiki/List_of_overworld_glitches_in_Generation_I#Repel_effect_override
[W11]: https://bulbapedia.bulbagarden.net/wiki/List_of_overworld_glitches_in_Generation_I#Repel_saving_oversight
[W12]: https://bulbapedia.bulbagarden.net/wiki/List_of_overworld_glitches_in_Generation_I#Repel_step_counting_oversight
[W13]: https://bulbapedia.bulbagarden.net/wiki/List_of_overworld_glitches_in_Generation_I#Save_Surf_exploit
[W14]: https://bulbapedia.bulbagarden.net/wiki/List_of_overworld_glitches_in_Generation_I#Vending_machine_glitch
[W15]: https://bulbapedia.bulbagarden.net/wiki/List_of_overworld_glitches_in_Generation_I#Walking_through_walls
[W16]: https://bulbapedia.bulbagarden.net/wiki/List_of_overworld_glitches_in_Generation_I#Yami_shop
[W17]: https://bulbapedia.bulbagarden.net/wiki/List_of_overworld_glitches_in_Generation_I#Escaping_from_Sea_Cottage_and_Pok%C3%A9mon_Fan_Club
[W18]: https://bulbapedia.bulbagarden.net/wiki/List_of_overworld_glitches_in_Generation_I#Hooked_Dragonite_glitch
[W19]: https://bulbapedia.bulbagarden.net/wiki/List_of_overworld_glitches_in_Generation_I#Invisible_PC_access
[W20]: https://bulbapedia.bulbagarden.net/wiki/List_of_overworld_glitches_in_Generation_I#Pewter_Gym_skipping
[W21]: https://bulbapedia.bulbagarden.net/wiki/List_of_overworld_glitches_in_Generation_I#Rival_twins_glitch
[W22]: https://bulbapedia.bulbagarden.net/wiki/List_of_overworld_glitches_in_Generation_I#Statue_water_tile_oversight
[W23]: https://bulbapedia.bulbagarden.net/wiki/List_of_overworld_glitches_in_Generation_I#Shore_surfing_glitch
[W24]: https://bulbapedia.bulbagarden.net/wiki/List_of_overworld_glitches_in_Generation_I#East_ledge_oversight
[W25]: https://bulbapedia.bulbagarden.net/wiki/List_of_overworld_glitches_in_Generation_I#Silph_Co._elevator_entry_swapping
[W26]: https://bulbapedia.bulbagarden.net/wiki/List_of_overworld_glitches_in_Generation_I#Broken_hidden_items
[W27]: https://bulbapedia.bulbagarden.net/wiki/List_of_overworld_glitches_in_Generation_I#Pikachu_off-screen_glitches
[W28]: https://bulbapedia.bulbagarden.net/wiki/List_of_overworld_glitches_in_Generation_I#Pok%C3%A9dex_assumption_glitch
[W29]: https://bulbapedia.bulbagarden.net/wiki/List_of_overworld_glitches_in_Generation_I#Victory_Road_Bicycle_music_quirk
[W30]: https://bulbapedia.bulbagarden.net/wiki/List_of_overworld_glitches_in_Generation_I#Articuno_binoculars_cry_glitch
[W31]: https://bulbapedia.bulbagarden.net/wiki/List_of_overworld_glitches_in_Generation_I#Changing_NPC_sprites
[W32]: https://bulbapedia.bulbagarden.net/wiki/List_of_overworld_glitches_in_Generation_I#Cut_glitch
[W33]: https://bulbapedia.bulbagarden.net/wiki/List_of_overworld_glitches_in_Generation_I#Disabling_NPCs_animation
[W34]: https://bulbapedia.bulbagarden.net/wiki/List_of_overworld_glitches_in_Generation_I#Invisible_Prof._Oak
[W35]: https://bulbapedia.bulbagarden.net/wiki/List_of_overworld_glitches_in_Generation_I#Landing_on_an_NPC
[W36]: https://bulbapedia.bulbagarden.net/wiki/List_of_overworld_glitches_in_Generation_I#Lift_goes_to_the_same_floor
[W37]: https://bulbapedia.bulbagarden.net/wiki/List_of_overworld_glitches_in_Generation_I#Pallet_Town_NPC_misplacement
[W38]: https://bulbapedia.bulbagarden.net/wiki/List_of_overworld_glitches_in_Generation_I#Perpetual_spinning_animation
[W39]: https://bulbapedia.bulbagarden.net/wiki/List_of_overworld_glitches_in_Generation_I#Pewter_City_NPC_disappearance
[W40]: https://bulbapedia.bulbagarden.net/wiki/List_of_overworld_glitches_in_Generation_I#Unobtainable_Nugget_in_Safari_Zone_entrance
[W41]: https://bulbapedia.bulbagarden.net/wiki/List_of_overworld_glitches_in_Generation_I#Unused_overworld_sprites
[W42]: https://bulbapedia.bulbagarden.net/wiki/List_of_overworld_glitches_in_Generation_I#Walking_through_an_NPC
[W43]: https://bulbapedia.bulbagarden.net/wiki/List_of_overworld_glitches_in_Generation_I#Freezing_the_game_in_Oak%27s_Laboratory
[W44]: https://bulbapedia.bulbagarden.net/wiki/List_of_overworld_glitches_in_Generation_I#Lift_Key_overworld_misplacement
[W45]: https://bulbapedia.bulbagarden.net/wiki/List_of_overworld_glitches_in_Generation_I#Oak_Pok%C3%A9_Ball_delivery_text_overlapping
[W46]: https://bulbapedia.bulbagarden.net/wiki/List_of_overworld_glitches_in_Generation_I#Pewter_City_Trainer_Tips_sign_typo
[W47]: https://bulbapedia.bulbagarden.net/wiki/List_of_overworld_glitches_in_Generation_I#Overworld_sprite_misplacement
[W48]: https://bulbapedia.bulbagarden.net/wiki/List_of_overworld_glitches_in_Generation_I#Standing_on_water
[W49]: https://bulbapedia.bulbagarden.net/wiki/List_of_overworld_glitches_in_Generation_I#Delayed_Pikachu_follow
[W50]: https://bulbapedia.bulbagarden.net/wiki/List_of_overworld_glitches_in_Generation_I#Freezing_Pikachu
[W51]: https://bulbapedia.bulbagarden.net/wiki/List_of_overworld_glitches_in_Generation_I#NPC_over_the_grass
[W52]: https://bulbapedia.bulbagarden.net/wiki/List_of_overworld_glitches_in_Generation_I#Pok%C3%A9mon_Zoo%27s_Chansey_facing_south
[Y22]: https://github.com/TiKevin83/pokeyellow/blob/5f683cfcc79cc0aa8bb7fc53c6970568c2f05414/docs/bugs_and_glitches.md#L22
[Y37]: https://github.com/TiKevin83/pokeyellow/blob/5f683cfcc79cc0aa8bb7fc53c6970568c2f05414/docs/bugs_and_glitches.md#L37
[Y55]: https://github.com/TiKevin83/pokeyellow/blob/5f683cfcc79cc0aa8bb7fc53c6970568c2f05414/docs/bugs_and_glitches.md#L55
[Y66]: https://github.com/TiKevin83/pokeyellow/blob/5f683cfcc79cc0aa8bb7fc53c6970568c2f05414/docs/bugs_and_glitches.md#L66
[CWE-20]: https://cwe.mitre.org/data/definitions/20.html
[CWE-94]: https://cwe.mitre.org/data/definitions/94.html
[CWE-125]: https://cwe.mitre.org/data/definitions/125.html
[CWE-126]: https://cwe.mitre.org/data/definitions/126.html
[CWE-129]: https://cwe.mitre.org/data/definitions/129.html
[CWE-170]: https://cwe.mitre.org/data/definitions/170.html
[CWE-187]: https://cwe.mitre.org/data/definitions/187.html
[CWE-190]: https://cwe.mitre.org/data/definitions/190.html
[CWE-191]: https://cwe.mitre.org/data/definitions/191.html
[CWE-193]: https://cwe.mitre.org/data/definitions/193.html
[CWE-203]: https://cwe.mitre.org/data/definitions/203.html
[CWE-252]: https://cwe.mitre.org/data/definitions/252.html
[CWE-287]: https://cwe.mitre.org/data/definitions/287.html
[CWE-330]: https://cwe.mitre.org/data/definitions/330.html
[CWE-354]: https://cwe.mitre.org/data/definitions/354.html
[CWE-362]: https://cwe.mitre.org/data/definitions/362.html
[CWE-369]: https://cwe.mitre.org/data/definitions/369.html
[CWE-393]: https://cwe.mitre.org/data/definitions/393.html
[CWE-457]: https://cwe.mitre.org/data/definitions/457.html
[CWE-459]: https://cwe.mitre.org/data/definitions/459.html
[CWE-476]: https://cwe.mitre.org/data/definitions/476.html
[CWE-570]: https://cwe.mitre.org/data/definitions/570.html
[CWE-571]: https://cwe.mitre.org/data/definitions/571.html
[CWE-662]: https://cwe.mitre.org/data/definitions/662.html
[CWE-664]: https://cwe.mitre.org/data/definitions/664.html
[CWE-665]: https://cwe.mitre.org/data/definitions/665.html
[CWE-668]: https://cwe.mitre.org/data/definitions/668.html
[CWE-670]: https://cwe.mitre.org/data/definitions/670.html
[CWE-672]: https://cwe.mitre.org/data/definitions/672.html
[CWE-682]: https://cwe.mitre.org/data/definitions/682.html
[CWE-684]: https://cwe.mitre.org/data/definitions/684.html
[CWE-688]: https://cwe.mitre.org/data/definitions/688.html
[CWE-696]: https://cwe.mitre.org/data/definitions/696.html
[CWE-697]: https://cwe.mitre.org/data/definitions/697.html
[CWE-754]: https://cwe.mitre.org/data/definitions/754.html
[CWE-787]: https://cwe.mitre.org/data/definitions/787.html
[CWE-822]: https://cwe.mitre.org/data/definitions/822.html
[CWE-835]: https://cwe.mitre.org/data/definitions/835.html
[CWE-841]: https://cwe.mitre.org/data/definitions/841.html
[CWE-843]: https://cwe.mitre.org/data/definitions/843.html
[CWE-1025]: https://cwe.mitre.org/data/definitions/1025.html
