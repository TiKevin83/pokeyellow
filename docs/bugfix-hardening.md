# Bugfix hardening

These changes address memory bounds, arithmetic overflow/underflow, and state
restoration bugs described in [the TCRF bug notes](tcrf-bugs.md). All runtime
changes are conditional on `_BUGFIX`, enabled by `make BUGFIX=1`.

The source comments use [MITRE CWE](https://cwe.mitre.org/data/index.html)
IDs to describe the defect each patch addresses. Related guards and cleanup
paths share an ID. For gameplay and presentation bugs these are analogies
to programming errors, with no implied security impact. For example,
[CWE-684](https://cwe.mitre.org/data/definitions/684.html) covers missing
game behavior and [CWE-682](https://cwe.mitre.org/data/definitions/682.html)
covers incorrect calculations. An annotation alone does not establish that
the patch fixes every case. See the [OWASP risk ratings](owasp.md) for gameplay impact and likelihood.

| Bug | Guarded behavior |
| --- | --- |
| Pikachu off-screen / Pikawalk | The 16-command buffer stops accepting commands when full without incrementing its last-entry index. It cannot wrap after 256 steps. Readers and the shifting consumer reject indices outside the allocation; `$ff` remains the empty sentinel. Queued commands are retained and space becomes reusable as Pikachu consumes them. |
| Battle transition party overread | The level comparison only scans the declared party. Empty parties, all-fainted parties, and counts above six use the stronger-enemy transition without reading unrelated RAM. |
| Binding move PP underflow | PP subtraction stops at zero and preserves PP Up bits in both battle and party data. Move indices outside 0–3 and party indices outside 0–5 cannot index past their arrays. Transformed Pokémon still only spend battle PP. |
| Reflect / Light Screen overflow | Both sides cap the defensive stat at the existing 999 stat limit before narrowing it for damage calculation. This prevents doubled defenses from wrapping around the ten-bit scaling range. |
| Damage division by zero | Damage calculation raises a zero defensive divisor to one, including when dividing a defense of 1–3 by four rounded it down to zero. |
| [Healing moves](../engine/battle/move_effects/heal.asm) | [CWE-697](https://cwe.mitre.org/data/definitions/697.html) covers the incorrect HP comparison. Recover, Softboiled and Rest fail at full HP and work when 255 or 511 HP are missing. A failed Rest leaves the user's status unchanged. |
| [Vermilion Gym trash cans](../engine/events/hidden_events/vermilion_gym_trash2.asm) | [CWE-129](https://cwe.mitre.org/data/definitions/129.html) covers using the raw roll as a pair index. [CWE-571](https://cwe.mitre.org/data/definitions/571.html) covers the earlier patch's always-true second carry test. Preserving the roll through both comparisons gives the three valid pairs 85, 85 and 86 of the 256 possible rolls, respectively. |
| Safari Zone save/reset glitch | After automatic movement, the gate reconstructs its next script from the saved `EVENT_IN_SAFARI_ZONE` flag instead of unsaved scratch RAM. Game-over cleanup also clears both bytes of the remaining step count. |

The Substitute corrections are also guarded: exact-cost
Substitute fails without reducing the user to zero HP, and draining moves fail
against a Substitute. Their regression suite is retained.

The [bugfix compilation](bugfix-compilation.md) tracks the follow-up fixes, including
frozen move selection in link battles and opposing Reflect during confusion.
It also lists gameplay and presentation checks that remain outstanding.

## Inventory, save and dispatch checks

[Shared validators](../engine/integrity.asm) return carry on rejection.
The public inventory routines retain their existing calling conventions,
including carry on successful addition.

| Area | Behavior in Fort Knox |
| --- | --- |
| Bag and PC (CWE-20, CWE-125, CWE-129, CWE-191) | Check capacity, the exact end marker, item IDs and stack sizes of 1–99. Check both swap indices and the source stack before a deposit, withdrawal or toss. Floor names remain available in elevators. |
| Saves (CWE-20, CWE-170, CWE-354, CWE-754) | Validate live data before writing. Check the checksum, interruption marker, counts, names, species and moves before loading. Empty parties are allowed before receiving a starter. An incoming PC box must pass its own checksum and structural checks before exchange. |
| Dispatch (CWE-129, CWE-476, CWE-822, CWE-94) | Reject invalid items and missing effect handlers. Invalid battle move lookups use Struggle. Map scripts, movement and dialogue use counted ROM tables. Inline assembly requires a ROM text stream. |
| Cable Club (CWE-125, CWE-129, CWE-787) | Bound the transferred data and patch offsets, check the decoded party and restrict switch and trade selections to occupied slots. |

[Save routines](../engine/menus/save.asm) share one interruption marker and
write the checksum after the last copy. A partial save also checks the existing
snapshot. The SRAM layout is unchanged. A power loss during writing can still
leave a save unusable. The marker detects an interrupted operation and provides
no rollback. Keep a backup before testing an existing save. A structurally
invalid save can be rejected even when its checksum matches.

## Dire Hit and Focus Energy

[`ItemUseDireHit`](../engine/items/item_effects.asm) and
[`FocusEnergyEffect_`](../engine/battle/move_effects/focus_energy.asm)
set the same `GETTING_PUMPED` bit. Using both grants one boost.
For damaging moves, [`CriticalHitTest`](../engine/battle/core.asm) starts
with `floor(base Speed / 2)`. Fort Knox multiplies this threshold by four
for the bit and independently by four for a [high-critical move](../data/battle/critical_hit_moves.asm).
The chance is the resulting threshold divided by 256, capped at 100%.

At base Speed 64, an ordinary attack goes from 12.5% to 50% with Dire Hit.
Slash goes from 50% to 100%. The original game's unboosted Slash already
reaches 255/256 at this Speed because its multiplier is eight. Reducing
that multiplier is a separate balance decision. Simply reversing the
original branch would quarter ordinary unboosted odds.

Fort Knox omits two checks identified in `3ddf0f0d`, saving six bytes.
The first shift doubles a value from 0–127, so it cannot carry. The second
shift and both shifts under `.HighCritical` still check carry. A threshold
below 256 cannot equal 255 because unboosted values never exceed 127 and
boosted values are multiples of four. Guaranteed criticals still skip
`BattleRandom`.

## Redundant checks

This cleanup frees 396 bytes per build, including the six
bytes above and 14 bytes in ROM0. Revision IDs point to earlier descriptions
of the checks. The original builds retain the code.

| Area | Why the check can go |
| --- | --- |
| [Move announcements](../engine/battle/used_move_text.asm) (`85b9d866`) | The five Japanese grammar groups have identical English wording. Both sides still record the move, and the disobedience message still includes “instead” before the move name. |
| [Battle decisions](../engine/battle/core.asm) (`e9d3324b`, `079d1cc9`) | Both trapping branches have the same destination on either outcome, as does the Transform selection check. Trainer battles return from the replacement prompt with carry clear. In wild battles, choosing No or pressing B already sets the second menu index. |
| [Poké Mart](../engine/events/pokemart.asm) (`4a8c9993`) | The menu exit code covers both No and B. Only the code setting the transaction flag reads it. Purchases reuse `HasEnoughMoney` before changing the bag. |
| [Oak’s lab](../scripts/OaksLab.asm) (`e89ead15`) | Only a count below two reaches the second Pokédex count. Looking for a Poké Ball leaves ownership unchanged. The Pokédex event check remains. |
| [Blackout](../engine/events/black_out.asm) (`c2381bb3`) and [items](../engine/items/item_effects.asm) (`96a58ce5`) | An unsigned balance cannot be below zero. Vitamins add 10 to at most 99. Ultra and Safari Balls share the same divisor, and the shake calculation tops out at 170 before multiplying by X. |
| [Surfing](../engine/minigame/surfing_pikachu.asm), [flashes](../engine/battle/animations.asm) (`b8d71377`) and [mood](../engine/pikachu/pikachu_status.asm) (`5630392f`) | Nine explicit wipeout cases already use the default landing result. Flash cycles count down from three. The only post-battle mood caller passes 130. |
| [Sprite decoding](../home/uncompress.asm) and [BCD printing](../home/print_bcd.asm) | Bit reads and masks already set the zero flag. The faster sprite decoder below supersedes the earlier zero-run loop. |
| Zero flag | Eight repeated tests in sound, animation, trade, BCD division, surfing and Pikachu movement follow instructions that already set the zero flag. |
| [Walking](../engine/overworld/advance_player_sprite.asm) and [trainer pictures](../home/trainers2.asm) | The horizontal movement branch jumps to the next instruction. Both Rocket picture paths already have the same pointer. |

Two misleading comments warranted keeping checks. The NPC movement note
removed in `41ec74e1` overlooked that [sprite availability](../engine/overworld/movement.asm)
can return with carry clear while walking. The later walk counter still
prevents an NPC from starting a step. The [shop menu](../engine/menus/text_box.asm)
assumes A or B, but [input polling](../home/window.asm) can time out with neither.

Before-and-after emulator checks on each build matched all 380 compressed
sprites in both orientations, 660 move announcements, 3,118 critical-hit
cases including random draw counts, 4,096 shake calculations, 1,280 surfing
landings, 512 mood cases, 30 shop cases, 10 balances, three flash delays
and 311 cases covering the zero flag cleanup.
These comparisons used controlled inputs and skipped display or sound waits.

## Sprite decompression

The [fast decoder](../home/uncompress_fast.asm) keeps unread bits in a
register, skips zero runs in the cleared buffers and reconstructs eight
pixels at a time. It uses the existing compressed graphics, buffer layout
and [dimension checks](../home/uncompress.asm). It frees another 398 bytes
in ROM0 on each build.

PyBoy comparisons against the preceding patched decoder covered all 380
pictures in both orientations. Both output planes, dimensions, mode, buffer
order and final input pointer matched for every picture on release, debug
and Virtual Console. The [regression test](../tests/hardening.py) independently
checks the planes against the build's uncompressed `.2bpp` files and checks
the bytes immediately outside the buffers.

| Measurement | Previous decoder | Fast decoder |
| --- | ---: | ---: |
| Mean CPU cycles per picture | 1,393,915 | 355,368 |
| Mean frame equivalents per picture | 19.85 | 5.06 |
| Frames spent decoding the nine pictures in the scripted opening | 256 | 43 |

The isolated measurements count cycles from `_UncompressSpriteData` to
`CloseSRAM` with interrupts disabled, using 70,224 cycles per frame. The
opening ran with interrupts enabled and loaded identical pictures in the
same order. Earlier completion changes the timing of inputs and can affect
random draws that depend on the frame.

## Per-frame audio and sprite updates

The [audio engine](../audio/engine_1.asm) checks the eight channels in order
so a drum can start an effect during the same update. It skips command tests
for notes and rests, reuses channel flags and [reads audio data](../home/audio.asm)
with fewer calls. [Sprite preparation](../engine/gfx/sprite_oam.asm) skips
empty slots using registers. These changes use 80 additional ROM bytes,
including four in ROM0.

PyBoy measured the following mean CPU cycles per call against the preceding
`BUGFIX=1` build. The opening pressed A for five frames every 24 frames for
4,608 frames. The next 1,200 frames cycled through Down, Left, Up and Right
for 18 frames each with six frames between presses.

| Routine and scene | Before | After |
| --- | ---: | ---: |
| Audio update during the opening | 3,571 | 2,686 |
| Audio update while walking | 2,600 | 1,849 |
| Sprite preparation while walking | 4,613 | 3,969 |

Both runs entered the player's room on frame 3,939. Earlier work within
each frame changed some opening transitions and text timing. The final
position matched. The savings leave more time for gameplay on busy frames.

Separate comparisons covered 256 updates for each of 49 tracks across all
four audio banks, including sound effects, mute and resume, and the battle
alarm. On each build, audio RAM matched after adjusting relocated pointers,
and 23,291 writes from the update engine matched in address, value and order.
All 300 sampled sprite layouts produced identical shadow OAM. The comparisons
did not check exact sub-frame sound timing or physical hardware.

## ROM space

Fort Knox omits unreachable routines (CWE-561) and unused data (CWE-1164)
while keeping their source for original builds. The cleanup freed 105 bytes
in ROM0 in every variant. Across all banks it freed 23,914 bytes in release
and Virtual Console builds and 5,533 bytes in debug. The debug build already
omitted the filler in banks `$20` and `$30`.

[The linker layout](../layout.link) assigns `Shared Bugfix Routines` in
[main.asm](../main.asm) to bank `$3B`. The integrity checks use this bank.
Movement dispatch runs alongside its tables in bank `$06`.
Guard future additions with `IF DEF(_BUGFIX)`.
Check the relevant bank in each build's `.map` file for contiguous space.

## Building both modes

```sh
make BUGFIX=1 all yellow_vc
make BUGFIX=0 compare
make BUGFIX=1 all yellow_vc
```

The build records the effective `BUGFIX` and `DEBUG` settings in an ignored
`.build-config` file. Switching either setting invalidates all ROM object
variants; repeating the same settings leaves them up to date. `BUGFIX` defaults
to off. Off builds retain the original release/debug ROM and VC patch hashes
checked by `make compare`.

## Regression tests

With RGBDS installed as described in [INSTALL.md](../INSTALL.md):

```sh
python3 -m venv /tmp/pokeyellow-tests
/tmp/pokeyellow-tests/bin/pip install pyboy==2.8.1
make BUGFIX=1 all yellow_vc
/tmp/pokeyellow-tests/bin/python tests/hardening.py pokeyellow.gbc
/tmp/pokeyellow-tests/bin/python tests/substitute.py pokeyellow.gbc
/tmp/pokeyellow-tests/bin/python tests/integrity.py pokeyellow.gbc
/tmp/pokeyellow-tests/bin/python tests/xorshift.py pokeyellow.gbc
/tmp/pokeyellow-tests/bin/python tests/review.py pokeyellow.gbc
```

The matching `.sym` file must be beside each ROM. All five suites can also
run against `pokeyellow_debug.gbc` and `pokeyellow_vc.gbc`. The hardening suite exercises
assembled routines with presentation calls stubbed, including 600 queued
steps, every invalid follow-buffer index, every PP byte value (including PP Up
bits), both battle sides, physical/special damage and screen boundaries,
party scan limits, and Safari state restoration with cleared/stale scratch RAM.
It also checks all three healing moves on both sides and supplies every possible
random byte to each of the eight three-choice rows in the Gym's second-lock table.

The integrity suite exercises stack and cursor boundaries, save round trips,
interrupted writes, malformed snapshots with matching checksums, PC box swaps,
decoded link data, move and effect IDs, and script and text dispatch. It
supplies link packets directly in memory. Two-console timing remains untested.
