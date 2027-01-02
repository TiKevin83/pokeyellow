# OWASP risk ratings for Pokémon Yellow

Fort Knox aims to preserve the challenge of battles, the uncertainty of encounters and the integrity of progress and saves. We use the [OWASP Risk Rating Methodology](https://community.owasp.org/OWASP_Risk_Rating_Methodology) with six factors tailored to those goals. **Severity** combines impact and likelihood. The **score out of 10** is a project-specific way to rank cases within a severity level.

See [speedrunning](#speedrunning), [how to rate a report](#how-to-rate-a-report) or the [278 individual ratings](#individual-ratings).

## Scope

Rate the reported behavior before the fix. The [catalog status](bugfix-compilation.md#reading-an-entry) describes whether the report applies to international Yellow and what changes with `BUGFIX=1`. The estimates cover gameplay on the cartridge, including link play. They make no claims about host security.

| Reports | Critical | High | Medium | Low | Note | Total |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Original Yellow | 3 | 39 | 82 | 63 | 3 | 190 |
| Provisional | 0 | 2 | 8 | 12 | 0 | 22 |
| Other releases | 3 | 9 | 30 | 17 | 0 | 59 |
| Design choices | 0 | 0 | 2 | 2 | 3 | 7 |
| All reports | 6 | 50 | 122 | 94 | 6 | 278 |

- **Original Yellow** covers Protected, Changed and Mitigated entries in `BUGFIX=0`. Of these, [004](#issue-004) remains partially mitigated because two consoles save independently.
- **Provisional** assumes a Latent, Unverified or Not reproduced report occurs as described. The estimate does not confirm the report.
- **Other releases** rates Base and Other cases in their reported contexts. International Yellow already avoids these cases or falls outside their scope.
- **Design choices** rates the effect of intentional behavior for comparison. These seven entries are unchanged.

## Speedrunning

The [Yellow category descriptions](https://wiki.pokemonspeedruns.com/index.php?title=Pok%C3%A9mon_Yellow) distinguish completed saves, save corruption, Trainer Fly and item underflow. Category rules determine whether a technique is allowed. These ratings measure its effect on play. The evidence below comes from published reports and guides. We have not replayed the full routes.

| Technique | Severity | Score / 10 | What the player can change |
| --- | --- | ---: | --- |
| [Save and quit RNG manipulation](#rng) | **Critical** | 8.65 | Target an encounter with chosen stats and plan later battles around it. |
| [Trainer Fly](#issue-052) | **High** | 6.70 | Bypass normal encounter restrictions using a pending trainer battle. |
| [Experience underflow](#issue-007) | **Critical** | 8.20 | Jump from level 1 to 100 and skip normal growth. |
| [Safari Zone save and quit](#issue-051) | **High** | 6.85 | Carry the timer outside the park and warp to an unintended location. |
| [Item underflow (190 + 191)](#bag) | **Critical** | 8.95 | Change progression through an extended inventory. |
| [Save corruption (002 + 191)](#save) | **Critical** | 8.80 | Reach the ending from a partially written save through the inventory. |

**Why save and quit RNG manipulation is Critical.** The [Yellow FAQ](https://www.speedrun.com/pkmnyellow/forums/g6pc5) describes targeting a perfect Nidoran after a completed save and reset. Selecting the desired stats avoids repeatedly catching and comparing Pokémon. Those stats persist as the Pokémon grows, so a player can plan damage, turn order and resource use across the rest of the run. For example, a [Yellow route guide](https://www.speedrun.com/pkmnyellow/guides/a4i8d) gives a different Blaine strategy for perfect Speed without PP Ups.

This earns 10 for gameplay and persistence and 7 for progression because the player still has to clear the fights. Published routes make the technique easy to find. Timing takes practice and can fail, so reproducibility is 9 and ease is 6. This gives **High impact** (8.10/9) and **High likelihood** (7.3125/9), hence **Critical** (8.65/10). Individual battle rolls can still vary. Fort Knox [saves and restores the generator state](bugfix-compilation.md#save-and-quit-rng-manipulation). The tests verify that reload behavior. How much manipulation remains possible is an open question.

**How the routes differ.** A completed save also features in the [Safari Zone timeout](#issue-051). [Save corruption](https://bulbapedia.bulbagarden.net/wiki/List_of_glitches_in_Generation_I#Save_corruption) depends on an interrupted write. The patch rejects unfinished saves but cannot recover overwritten data. [Box cloning](#issue-001) and [party carryover](#issue-003) have their own ratings.

The [extended inventory](https://bulbapedia.bulbagarden.net/wiki/Item_underflow) can allow writes to unrelated game state. The individual reports cover a wrapped count ([190](#issue-190)) and an out-of-bounds read ([191](#issue-191)). Use the combined rating for a route that reaches progression changes. Never add the component scores.

### Additional scenarios

These four estimates sit outside the 278-report count. The [Pikawalk report](tcrf-bugs.md#L92) describes potential in-game code execution. That rating assumes the full reported outcome and a practiced setup. Fort Knox checks both the [follower queue](#issue-036) and [dialogue commands](#issue-200).

| Scenario | G P S | R E D | Impact | Likelihood | Severity | Score / 10 |
| --- | --- | --- | --- | --- | --- | ---: |
| <a name="rng"></a>[Save and quit RNG manipulation](bugfix-compilation.md#save-and-quit-rng-manipulation) | `10 7 10` | `9 6 10` | High | High | **Critical** | 8.65 |
| <a name="bag"></a>Item underflow ([190](#issue-190) + [191](#issue-191)) | `10 10 10` | `9 4 10` | High | High | **Critical** | 8.95 |
| <a name="save"></a>Save corruption ([002](#issue-002) + [191](#issue-191)) | `10 10 10` | `8 4 10` | High | High | **Critical** | 8.80 |
| <a name="walk"></a>In-game code execution ([036](#issue-036) + [200](#issue-200)) | `10 10 10` | `10 2 9` | High | High | **Critical** | 8.70 |

## Link play

The [trade](#issue-192), [transfer](#issue-201) and [selection](#issue-202) ratings assume a connected peer supplies malformed data. The [integrity tests](../tests/integrity.py) check how the patch rejects bad inputs and orders saves. They do not demonstrate deliberate exploitation on a cartridge.

For [Psywave](#issue-078), [Mirror Move](#issue-085), [damage calculation](#issue-121) and [mid-turn thaw](#issue-132), the ratings cover a battle that diverges or freezes under the documented conditions. Whether a peer can force those conditions remains unverified.

## How to rate a report

Choose a specific outcome and estimate each factor from 0 to 10 in whole numbers. Use the linked report and its sources. For an intentional technique, consider a practiced player with access to published routes. For an incidental glitch, consider the circumstances that trigger it during ordinary play. These estimates reflect judgment. We have no measured frequencies for the full catalog.

| Factor | Weight | 0 | 5 | 10 |
| --- | ---: | --- | --- | --- |
| G · Gameplay impact | 25% | No effect on play | Changes a fight or reward | Controls a core mechanic across the run |
| P · Progression impact | 20% | No progress affected | Skips or blocks a significant step | Bypasses completion requirements or ends a run |
| S · Persistence | 15% | No lasting effect | Lasts until a reset or deliberate recovery | Persists in the save for the rest of the run |
| R · Reproducibility | 15% | Cannot repeat | Intermittent under the same conditions | Consistent once set up |
| E · Ease of execution | 15% | No known gameplay path | Specific setup or practiced timing | Routine action |
| D · Discoverability | 10% | Hidden and undocumented | Noticeable with investigation | Obvious or widely documented in guides |

OWASP's customization step allows different factors and weights. We normalize each group to the OWASP 0–9 scale before applying its severity matrix.

- Impact = `0.9 × (5G + 4P + 3S) / 12`
- Likelihood = `0.9 × (3R + 3E + 2D) / 8`
- Score out of 10 = `(5G + 4P + 3S + 3R + 3E + 2D) / 20`

Use unrounded values for both axes. **Low** is below 3, **Medium** is 3 to below 6 and **High** is 6 through 9.

| Impact ↓ / Likelihood → | Low | Medium | High |
| --- | --- | --- | --- |
| High | Medium | High | Critical |
| Medium | Low | Medium | High |
| Low | Note | Low | Medium |

One project exception keeps cases with zero impact at **Note**, even if they happen every time. For example, [262](#issue-262) copies an extra tile with no observed visible effect. Sort by severity first, then by score. A common cosmetic issue can score more points than a rare, damaging one in a higher severity band.

## Individual ratings

Each title links to the symptom, patch status and evidence. The first 270 reports retain their IDs and ratings. Reports 271–278 come from the [Crystal comparison](pokecrystal.md). The ratings for 273, 277 and 278 assume abnormal HP, malformed encounter data and a custom map respectively. Reports that describe different outcomes of the same bug link to a shared entry in the [267-entry compilation](bugfix-compilation.md). Read the two triples in [factor order](#how-to-rate-a-report). G P S describe gameplay, progression and persistence. R E D describe reproducibility, ease and discoverability.

- [Storage, rewards and travel](#storage-rewards-and-travel)
- [Pikachu and the adventure](#pikachu-and-the-adventure)
- [Battle mechanics and presentation](#battle-mechanics-and-presentation)
- [Menus, map events and audiovisual effects](#menus-map-events-and-audiovisual-effects)
- [Data integrity and exceptional states](#data-integrity-and-exceptional-states)
- [Gameplay and presentation choices](#gameplay-and-presentation-choices)
- [Reports specific to other versions](#reports-specific-to-other-versions)
- [Map data, elevators and interactions](#map-data-elevators-and-interactions)

### Storage, rewards and travel

| Report and status | G P S | R E D | Impact | Likelihood | Severity | Score / 10 |
| --- | --- | --- | --- | --- | --- | ---: |
| <a name="issue-001"></a>[001 · Box change cloning](bugfix-compilation.md#001--box-change-cloning) · Protected | `6 3 10` | `6 4 9` | Medium | Medium | **Medium** | 6.00 |
| <a name="issue-002"></a>[002 · Continue accepts an interrupted save](bugfix-compilation.md#002--continue-accepts-an-interrupted-save) · Protected | `8 7 10` | `8 4 10` | High | High | **Critical** | 7.70 |
| <a name="issue-003"></a>[003 · New game inherits an old party](bugfix-compilation.md#002--continue-accepts-an-interrupted-save) · Protected | `8 6 10` | `5 3 8` | High | Medium | **High** | 6.70 |
| <a name="issue-004"></a>[004 · Reset during a trade](bugfix-compilation.md#004--reset-during-a-trade) · Mitigated | `7 3 10` | `6 4 8` | Medium | Medium | **Medium** | 6.15 |
| <a name="issue-005"></a>[005 · Depositing the last conscious Pokémon](bugfix-compilation.md#005--depositing-the-last-conscious-pokémon) · Changed | `4 2 3` | `10 8 7` | Low | High | **Medium** | 5.25 |
| <a name="issue-006"></a>[006 · PC withdrawal never returns](bugfix-compilation.md#006--pc-withdrawal-never-returns) · Changed | `7 5 6` | `10 1 4` | Medium | Medium | **Medium** | 5.70 |
| <a name="issue-007"></a>[007 · A level-one Pokémon jumps to level 100](bugfix-compilation.md#007--a-level-one-pokémon-jumps-to-level-100) · Changed | `9 8 10` | `10 3 9` | High | High | **Critical** | 8.20 |
| <a name="issue-008"></a>[008 · Rare Candy wraps the level byte](bugfix-compilation.md#008--rare-candy-wraps-the-level-byte) · Changed | `6 3 9` | `10 1 5` | Medium | Medium | **Medium** | 5.60 |
| <a name="issue-009"></a>[009 · Invalid moves during party healing](bugfix-compilation.md#009--invalid-moves-during-party-healing) · Changed | `4 1 5` | `8 1 3` | Low | Medium | **Low** | 3.60 |
| <a name="issue-010"></a>[010 · Oak’s missing Poké Balls](bugfix-compilation.md#010--oaks-missing-poké-balls) · Changed | `3 2 8` | `10 6 5` | Medium | High | **High** | 5.25 |
| <a name="issue-011"></a>[011 · Oak refuses the parcel](bugfix-compilation.md#011--oak-refuses-the-parcel) · Changed | `8 10 9` | `10 3 6` | High | Medium | **High** | 7.90 |
| <a name="issue-012"></a>[012 · Friendship from ineffective items](bugfix-compilation.md#012--friendship-from-ineffective-items) · Changed | `5 4 8` | `10 9 8` | Medium | High | **High** | 6.90 |
| <a name="issue-013"></a>[013 · Town Map repeats the current location](bugfix-compilation.md#013--town-map-repeats-the-current-location) · Changed | `1 0 1` | `10 8 4` | Low | High | **Medium** | 3.50 |
| <a name="issue-014"></a>[014 · Cycling Road without a bicycle](bugfix-compilation.md#014--cycling-road-without-a-bicycle) · Changed | `5 6 3` | `10 7 9` | Medium | High | **High** | 6.35 |
| <a name="issue-015"></a>[015 · Ten coins under a slot machine](bugfix-compilation.md#015--ten-coins-under-a-slot-machine) · Changed | `2 1 7` | `10 7 5` | Low | High | **Medium** | 4.80 |
| <a name="issue-016"></a>[016 · Unreachable Safari gate Nugget](bugfix-compilation.md#016--unreachable-safari-gate-nugget) · Changed | `2 1 7` | `10 5 5` | Low | High | **Medium** | 4.50 |
| <a name="issue-017"></a>[017 · Repel expires after Continue](bugfix-compilation.md#017--repel-expires-after-continue) · Changed | `3 1 4` | `10 9 7` | Low | High | **Medium** | 5.10 |
| <a name="issue-018"></a>[018 · Turning spends Repel](bugfix-compilation.md#018--turning-spends-repel) · Changed | `2 1 2` | `10 10 5` | Low | High | **Medium** | 4.50 |
| <a name="issue-019"></a>[019 · Cut terrain and collision disagree](bugfix-compilation.md#019--cut-terrain-and-collision-disagree) · Changed | `4 2 2` | `9 5 5` | Low | Medium | **Low** | 4.30 |
| <a name="issue-020"></a>[020 · Walking NPCs slide while the map scrolls](bugfix-compilation.md#020--walking-npcs-slide-while-the-map-scrolls) · Changed | `1 0 1` | `9 7 3` | Low | High | **Medium** | 3.10 |
| <a name="issue-021"></a>[021 · Pallet Town walkers obstruct Oak](bugfix-compilation.md#021--pallet-town-walkers-obstruct-oak) · Changed | `5 5 2` | `4 4 5` | Medium | Medium | **Medium** | 4.25 |
| <a name="issue-022"></a>[022 · Pewter guide disappears at a dead end](bugfix-compilation.md#022--pewter-guide-disappears-at-a-dead-end) · Changed | `2 1 1` | `9 5 5` | Low | Medium | **Low** | 3.45 |
| <a name="issue-023"></a>[023 · Delayed Pikachu after the Tower heal](bugfix-compilation.md#023--delayed-pikachu-after-the-tower-heal) · Changed | `1 0 1` | `8 5 4` | Low | Medium | **Low** | 2.75 |
| <a name="issue-024"></a>[024 · Forest Lass floats above grass](bugfix-compilation.md#024--forest-lass-floats-above-grass) · Changed | `1 0 1` | `10 10 4` | Low | High | **Medium** | 3.80 |
| <a name="issue-025"></a>[025 · Sprites disappear during repeated lab exits](bugfix-compilation.md#025--sprites-disappear-during-repeated-lab-exits) · Not reproduced | `2 1 2` | `3 6 4` | Low | Medium | **Low** | 2.75 |
| <a name="issue-026"></a>[026 · A cave trainer can be challenged repeatedly](bugfix-compilation.md#052--trainer-fly-and-unexpected-encounters) · Protected | `6 4 6` | `7 3 6` | Medium | Medium | **Medium** | 5.30 |
| <a name="issue-027"></a>[027 · Double resistance becomes a miss](bugfix-compilation.md#027--double-resistance-becomes-a-miss) · Changed | `3 0 1` | `9 4 5` | Low | Medium | **Low** | 3.35 |
| <a name="issue-028"></a>[028 · Sleep never counts down after trapping](bugfix-compilation.md#028--sleep-never-counts-down-after-trapping) · Changed | `7 2 4` | `8 3 6` | Medium | Medium | **Medium** | 5.00 |
| <a name="issue-029"></a>[029 · Silence after beating the Champion](bugfix-compilation.md#029--silence-after-beating-the-champion) · Changed | `1 0 1` | `9 3 5` | Low | Medium | **Low** | 2.70 |
| <a name="issue-030"></a>[030 · Residual damage after fainting](bugfix-compilation.md#030--residual-damage-after-fainting) · Changed | `1 0 1` | `8 4 4` | Low | Medium | **Low** | 2.60 |
| <a name="issue-031"></a>[031 · Disable builds Rage without damage](bugfix-compilation.md#031--disable-builds-rage-without-damage) · Changed | `5 1 3` | `8 4 6` | Low | Medium | **Low** | 4.30 |
| <a name="issue-032"></a>[032 · Ball-specific capture bias](bugfix-compilation.md#032--ball-specific-capture-bias) · Protected | `6 3 6` | `5 9 3` | Medium | Medium | **Medium** | 5.40 |
| <a name="issue-033"></a>[033 · Link animations disagree](bugfix-compilation.md#033--link-animations-disagree) · Base | `1 0 1` | `10 5 4` | Low | Medium | **Low** | 3.05 |
| <a name="issue-258"></a>[258 · Poké Flute counts empty party slots](bugfix-compilation.md#258--poké-flute-counts-empty-party-slots) · Changed | `2 0 1` | `9 4 4` | Low | Medium | **Low** | 3.00 |
| <a name="issue-270"></a>[270 · Reloading postpones poison damage](bugfix-compilation.md#270--reloading-postpones-poison-damage) · Changed | `3 1 2` | `9 5 4` | Low | Medium | **Low** | 3.75 |

### Pikachu and the adventure

| Report and status | G P S | R E D | Impact | Likelihood | Severity | Score / 10 |
| --- | --- | --- | --- | --- | --- | ---: |
| <a name="issue-034"></a>[034 · Options change on entry](bugfix-compilation.md#034--options-change-on-entry) · Protected | `2 0 6` | `8 5 6` | Low | Medium | **Low** | 3.95 |
| <a name="issue-035"></a>[035 · Oak’s first battle reads beyond the party](bugfix-compilation.md#035--oaks-first-battle-reads-beyond-the-party) · Protected | `2 0 1` | `10 5 6` | Low | High | **Medium** | 3.50 |
| <a name="issue-036"></a>[036 · Pikachu walks off the command queue](bugfix-compilation.md#036--pikachu-walks-off-the-command-queue) · Protected | `8 5 8` | `8 3 8` | High | Medium | **High** | 6.65 |
| <a name="issue-037"></a>[037 · Pikachu presses Victory Road switches](bugfix-compilation.md#037--pikachu-presses-victory-road-switches) · Base | `5 5 3` | `9 5 6` | Medium | High | **High** | 5.40 |
| <a name="issue-038"></a>[038 · Bulbasaur offered for an absent starter](bugfix-compilation.md#038--bulbasaur-offered-for-an-absent-starter) · Protected | `4 3 9` | `10 6 5` | Medium | High | **High** | 5.85 |
| <a name="issue-039"></a>[039 · Several Pikachu qualify as the starter](bugfix-compilation.md#039--several-pikachu-qualify-as-the-starter) · Protected | `3 1 6` | `10 3 4` | Low | Medium | **Low** | 4.20 |
| <a name="issue-040"></a>[040 · Sleeping Pikachu left in Pewter](bugfix-compilation.md#040--sleeping-pikachu-left-in-pewter) · Protected | `3 1 4` | `9 5 5` | Low | Medium | **Low** | 4.15 |
| <a name="issue-041"></a>[041 · A dancing Pikachu freezes after a jump](bugfix-compilation.md#041--a-dancing-pikachu-freezes-after-a-jump) · Protected | `2 0 1` | `7 4 5` | Low | Medium | **Low** | 2.80 |
| <a name="issue-042"></a>[042 · First rival battle shows the wrong entry](bugfix-compilation.md#042--first-rival-battle-shows-the-wrong-entry) · Protected | `1 0 1` | `10 10 4` | Low | High | **Medium** | 3.80 |
| <a name="issue-043"></a>[043 · Link partners see different Pikachu entrances](bugfix-compilation.md#043--link-partners-see-and-hear-different-pikachu-entrances) · Protected | `1 0 1` | `10 5 4` | Low | Medium | **Low** | 3.05 |
| <a name="issue-044"></a>[044 · Link partners hear different Pikachu cries](bugfix-compilation.md#043--link-partners-see-and-hear-different-pikachu-entrances) · Protected | `1 0 1` | `10 5 4` | Low | Medium | **Low** | 3.05 |
| <a name="issue-045"></a>[045 · Pikachu lights up Rock Tunnel](bugfix-compilation.md#045--pikachu-lights-up-rock-tunnel) · Protected | `3 3 2` | `9 6 6` | Low | High | **Medium** | 4.50 |
| <a name="issue-046"></a>[046 · Orange portrait box in darkness](bugfix-compilation.md#046--orange-portrait-box-in-darkness) · Protected | `1 0 1` | `9 6 4` | Low | Medium | **Low** | 3.05 |
| <a name="issue-047"></a>[047 · Water graphics damage Pikachu’s image](bugfix-compilation.md#047--water-graphics-damage-pikachus-image) · Base | `1 0 1` | `9 5 4` | Low | Medium | **Low** | 2.90 |
| <a name="issue-048"></a>[048 · Vaporeon misses a same-level move](bugfix-compilation.md#048--vaporeon-misses-a-same-level-move) · Protected | `6 2 9` | `10 5 7` | Medium | High | **High** | 6.20 |
| <a name="issue-049"></a>[049 · Vermilion Gym’s second switch](bugfix-compilation.md#049--vermilion-gyms-second-switch) · Protected | `5 5 2` | `6 8 7` | Medium | High | **High** | 5.35 |
| <a name="issue-050"></a>[050 · Predictable Red and Blue locks](bugfix-compilation.md#050--predictable-red-and-blue-locks) · Base | `3 3 2` | `7 7 5` | Low | Medium | **Low** | 4.25 |
| <a name="issue-051"></a>[051 · Safari timeout outside the park](bugfix-compilation.md#051--safari-timeout-outside-the-park) · Protected | `7 6 5` | `9 6 9` | Medium | High | **High** | 6.85 |
| <a name="issue-052"></a>[052 · Trainer Fly and unexpected encounters](bugfix-compilation.md#052--trainer-fly-and-unexpected-encounters) · Protected | `7 4 8` | `8 5 10` | Medium | High | **High** | 6.70 |
| <a name="issue-053"></a>[053 · Safari admission blocks completion](bugfix-compilation.md#053--safari-admission-blocks-completion) · Base | `8 10 9` | `10 5 8` | High | High | **Critical** | 8.40 |
| <a name="issue-054"></a>[054 · Man on the roof](bugfix-compilation.md#054--man-on-the-roof) · Base | `1 0 1` | `6 4 7` | Low | Medium | **Low** | 2.60 |
| <a name="issue-055"></a>[055 · Escape Rope in the Fan Club](bugfix-compilation.md#055--escape-rope-in-the-fan-club) · Base | `2 1 2` | `10 6 5` | Low | High | **Medium** | 3.90 |
| <a name="issue-056"></a>[056 · Invisible computer and bench](bugfix-compilation.md#056--invisible-computer-and-bench) · Base | `2 1 1` | `10 6 6` | Low | High | **Medium** | 3.85 |
| <a name="issue-057"></a>[057 · Poison escapes the Cable Club](bugfix-compilation.md#057--poison-escapes-the-cable-club) · Base | `6 3 3` | `8 3 6` | Medium | Medium | **Medium** | 4.80 |
| <a name="issue-058"></a>[058 · Vending machine sells an unaffordable drink](bugfix-compilation.md#058--vending-machine-sells-an-unaffordable-drink) · Protected | `4 3 6` | `10 6 6` | Medium | High | **High** | 5.50 |
| <a name="issue-059"></a>[059 · Gym statues behave as water](bugfix-compilation.md#059--gym-statues-behave-as-water) · Base | `3 1 2` | `10 6 8` | Low | High | **Medium** | 4.45 |
| <a name="issue-060"></a>[060 · New Game inherits Cycling Road](bugfix-compilation.md#060--new-game-inherits-cycling-road) · Protected | `5 4 6` | `10 4 6` | Medium | High | **High** | 5.65 |
| <a name="issue-061"></a>[061 · Lift Key lands out of reach](bugfix-compilation.md#061--lift-key-lands-out-of-reach) · Base | `6 8 5` | `9 5 6` | Medium | High | **High** | 6.55 |
| <a name="issue-062"></a>[062 · Silph Scope drops under the player](bugfix-compilation.md#062--silph-scope-drops-under-the-player) · Protected | `4 4 3` | `9 5 5` | Medium | Medium | **Medium** | 4.85 |
| <a name="issue-063"></a>[063 · Silph elevator misses a door tile](bugfix-compilation.md#063--silph-elevator-misses-a-door-tile) · Base | `4 3 2` | `9 6 5` | Low | High | **Medium** | 4.65 |
| <a name="issue-064"></a>[064 · Surf moves in the wrong direction after loading](bugfix-compilation.md#064--surf-moves-in-the-wrong-direction-after-loading) · Protected | `5 4 3` | `9 4 6` | Medium | Medium | **Medium** | 5.05 |
| <a name="issue-065"></a>[065 · Mansion Burglar seals an exit](bugfix-compilation.md#065--mansion-burglar-seals-an-exit) · Protected | `5 5 3` | `9 5 6` | Medium | High | **High** | 5.40 |
| <a name="issue-066"></a>[066 · Cerulean officer blocks progress with a full bag](bugfix-compilation.md#066--cerulean-officer-blocks-progress-with-a-full-bag) · Protected | `6 7 5` | `9 6 6` | Medium | High | **High** | 6.50 |
| <a name="issue-067"></a>[067 · Walking indefinitely with a fainted party](bugfix-compilation.md#067--walking-indefinitely-with-a-fainted-party) · Base | `5 4 3` | `9 4 7` | Medium | Medium | **Medium** | 5.15 |
| <a name="issue-068"></a>[068 · Lorelei’s Dewgong cannot finish the battle](bugfix-compilation.md#068--loreleis-dewgong-cannot-finish-the-battle) · Base | `6 4 4` | `10 3 7` | Medium | Medium | **Medium** | 5.55 |
| <a name="issue-069"></a>[069 · A species substitutes for an evolution stone](bugfix-compilation.md#069--a-species-substitutes-for-an-evolution-stone) · Base | `6 4 9` | `10 3 7` | Medium | Medium | **Medium** | 6.30 |
| <a name="issue-070"></a>[070 · Unrelated items trigger evolution](bugfix-compilation.md#070--unrelated-items-trigger-evolution) · Base | `6 4 9` | `10 4 6` | Medium | High | **High** | 6.35 |
| <a name="issue-255"></a>[255 · Pikachu loses the walking cycle during scripted steps](bugfix-compilation.md#255--pikachu-loses-the-walking-cycle-during-scripted-steps) · Changed | `1 0 1` | `10 6 3` | Low | High | **Medium** | 3.10 |
| <a name="issue-272"></a>[272 · Starter check ignores the end of the trainer name](bugfix-compilation.md#272--starter-check-ignores-the-end-of-the-trainer-name) · Protected | `3 2 3` | `10 1 3` | Low | Medium | **Low** | 3.55 |

### Battle mechanics and presentation

| Report and status | G P S | R E D | Impact | Likelihood | Severity | Score / 10 |
| --- | --- | --- | --- | --- | --- | ---: |
| <a name="issue-071"></a>[071 · Perfect accuracy still misses](bugfix-compilation.md#071--perfect-accuracy-still-misses) · Protected | `5 1 1` | `1 10 10` | Low | Medium | **Low** | 4.25 |
| <a name="issue-072"></a>[072 · Capped critical rate still fails](bugfix-compilation.md#072--capped-critical-rate-still-fails) · Protected | `4 1 1` | `1 6 6` | Low | Medium | **Low** | 3.00 |
| <a name="issue-073"></a>[073 · Focus Energy and Dire Hit backfire](bugfix-compilation.md#073--focus-energy-and-dire-hit-backfire) · Protected | `5 1 3` | `10 9 10` | Low | High | **Medium** | 5.75 |
| <a name="issue-074"></a>[074 · Ghost attacks fail against Psychic](bugfix-compilation.md#074--ghost-attacks-fail-against-psychic) · Protected | `6 2 3` | `10 8 10` | Medium | High | **High** | 6.05 |
| <a name="issue-075"></a>[075 · Pokédex reveals an unidentified ghost](bugfix-compilation.md#075--pokédex-reveals-an-unidentified-ghost) · Protected | `2 1 7` | `10 7 5` | Low | High | **Medium** | 4.80 |
| <a name="issue-076"></a>[076 · Party screen reveals a ghost](bugfix-compilation.md#076--party-screen-reveals-a-ghost) · Protected | `2 1 1` | `10 7 6` | Low | High | **Medium** | 4.00 |
| <a name="issue-077"></a>[077 · Poké Doll clears the Tower encounter](bugfix-compilation.md#077--poké-doll-clears-the-tower-encounter) · Protected | `6 8 9` | `10 7 10` | High | High | **Critical** | 8.00 |
| <a name="issue-078"></a>[078 · Psywave splits a link battle](bugfix-compilation.md#078--psywave-splits-a-link-battle) · Protected | `7 1 4` | `3 4 7` | Medium | Medium | **Medium** | 4.30 |
| <a name="issue-079"></a>[079 · Low-level Psywave hangs](bugfix-compilation.md#079--low-level-psywave-hangs) · Protected | `7 4 5` | `10 1 5` | Medium | Medium | **Medium** | 5.45 |
| <a name="issue-080"></a>[080 · Interrupted Fly or Dig leaves immunity](bugfix-compilation.md#080--interrupted-fly-or-dig-leaves-immunity) · Protected | `8 3 4` | `5 5 9` | Medium | Medium | **Medium** | 5.60 |
| <a name="issue-081"></a>[081 · Recovery fails at 255 or 511 missing HP](bugfix-compilation.md#081--recovery-fails-at-255-or-511-missing-hp) · Protected | `5 1 1` | `10 3 8` | Low | High | **Medium** | 4.35 |
| <a name="issue-082"></a>[082 · Freeze during Hyper Beam locks turns](bugfix-compilation.md#082--freeze-during-hyper-beam-locks-turns) · Protected | `7 2 4` | `5 2 5` | Medium | Medium | **Medium** | 4.30 |
| <a name="issue-083"></a>[083 · Sleep bypasses checks during recharge](bugfix-compilation.md#083--sleep-bypasses-checks-during-recharge) · Protected | `6 1 3` | `10 5 7` | Medium | High | **High** | 5.10 |
| <a name="issue-084"></a>[084 · Skipped Hyper Beam recharge](bugfix-compilation.md#084--skipped-hyper-beam-recharge) · Protected | `6 2 2` | `10 8 10` | Medium | High | **High** | 5.90 |
| <a name="issue-085"></a>[085 · Mirror Move trapping desynchronization](bugfix-compilation.md#085--mirror-move-trapping-desynchronization) · Protected | `7 1 4` | `8 3 6` | Medium | Medium | **Medium** | 4.80 |
| <a name="issue-086"></a>[086 · Transform move rearrangement leaks into party data](bugfix-compilation.md#086--transform-move-rearrangement-leaks-into-party-data) · Base | `7 3 10` | `10 5 7` | Medium | High | **High** | 6.80 |
| <a name="issue-087"></a>[087 · Every transformed capture becomes Ditto](bugfix-compilation.md#087--every-transformed-capture-becomes-ditto) · Protected | `6 3 9` | `10 3 7` | Medium | Medium | **Medium** | 6.10 |
| <a name="issue-088"></a>[088 · Learning erases Transform](bugfix-compilation.md#088--learning-a-move-erases-copied-moves) · Protected | `4 1 3` | `9 2 5` | Low | Medium | **Low** | 3.80 |
| <a name="issue-089"></a>[089 · Transform refunds PP to the wrong slot](bugfix-compilation.md#089--transform-refunds-pp-to-the-wrong-slot) · Protected | `4 1 5` | `8 2 4` | Low | Medium | **Low** | 3.85 |
| <a name="issue-090"></a>[090 · Transform redraw uses Ditto colors](bugfix-compilation.md#090--transform-redraw-uses-ditto-colors) · Base | `1 0 1` | `10 3 4` | Low | Medium | **Low** | 2.75 |
| <a name="issue-091"></a>[091 · Transformed criticals use original stats](bugfix-compilation.md#091--transformed-criticals-use-original-stats) · Protected | `5 1 2` | `4 4 4` | Low | Medium | **Low** | 3.35 |
| <a name="issue-092"></a>[092 · Repeated Transform changes permanent DVs](bugfix-compilation.md#092--repeated-transform-changes-permanent-dvs) · Protected | `8 4 10` | `9 3 8` | High | Medium | **High** | 6.90 |
| <a name="issue-093"></a>[093 · Endless Transform battle](bugfix-compilation.md#093--endless-transform-battle) · Protected | `6 3 4` | `9 3 6` | Medium | Medium | **Medium** | 5.10 |
| <a name="issue-094"></a>[094 · Struggle cannot finish a Ghost battle](bugfix-compilation.md#094--struggle-cannot-finish-a-ghost-battle) · Protected | `7 3 4` | `10 3 7` | Medium | Medium | **Medium** | 5.60 |
| <a name="issue-095"></a>[095 · PP Up bits hide exhaustion](bugfix-compilation.md#095--pp-up-bits-hide-exhaustion) · Base | `5 1 3` | `10 4 5` | Low | Medium | **Low** | 4.50 |
| <a name="issue-096"></a>[096 · Substitute faints its user](bugfix-compilation.md#096--substitute-faints-its-user) · Protected | `6 1 3` | `10 5 8` | Medium | High | **High** | 5.20 |
| <a name="issue-097"></a>[097 · Draining through a substitute](bugfix-compilation.md#097--draining-through-a-substitute) · Protected | `5 1 2` | `9 5 6` | Low | High | **Medium** | 4.45 |
| <a name="issue-098"></a>[098 · Confusion hurts the opposite substitute](bugfix-compilation.md#098--confusion-hurts-the-opposite-substitute) · Protected | `5 1 2` | `6 3 6` | Low | Medium | **Low** | 3.70 |
| <a name="issue-099"></a>[099 · Status moves pass through a substitute](bugfix-compilation.md#099--status-moves-pass-through-a-substitute) · Protected | `6 2 3` | `9 6 8` | Medium | High | **High** | 5.40 |
| <a name="issue-100"></a>[100 · Explosion survives a broken decoy](bugfix-compilation.md#100--breaking-a-substitute-cancels-move-effects) · Protected | `7 2 3` | `10 5 8` | Medium | High | **High** | 5.65 |
| <a name="issue-101"></a>[101 · Recoil disappears on a decoy break](bugfix-compilation.md#100--breaking-a-substitute-cancels-move-effects) · Protected | `5 1 2` | `10 5 7` | Low | High | **Medium** | 4.70 |
| <a name="issue-102"></a>[102 · Hyper Beam skips recovery on a decoy](bugfix-compilation.md#100--breaking-a-substitute-cancels-move-effects) · Protected | `5 1 2` | `10 5 7` | Low | High | **Medium** | 4.70 |
| <a name="issue-103"></a>[103 · Pay Day loses its payout](bugfix-compilation.md#100--breaking-a-substitute-cancels-move-effects) · Protected | `3 1 4` | `10 4 4` | Low | Medium | **Low** | 4.05 |
| <a name="issue-104"></a>[104 · Secondary confusion disappears on a break](bugfix-compilation.md#100--breaking-a-substitute-cancels-move-effects) · Protected | `3 1 1` | `10 4 3` | Low | Medium | **Low** | 3.50 |
| <a name="issue-105"></a>[105 · Multi-hit sequence stops at a decoy](bugfix-compilation.md#100--breaking-a-substitute-cancels-move-effects) · Protected | `4 1 1` | `10 5 6` | Low | High | **Medium** | 4.20 |
| <a name="issue-106"></a>[106 · Leech Seed amplifies Toxic](bugfix-compilation.md#106--leech-seed-amplifies-toxic) · Protected | `7 3 4` | `10 6 9` | Medium | High | **High** | 6.25 |
| <a name="issue-107"></a>[107 · Toxic survives a cure](bugfix-compilation.md#107--toxic-survives-a-cure) · Protected | `6 2 3` | `9 4 7` | Medium | Medium | **Medium** | 5.00 |
| <a name="issue-108"></a>[108 · Blaine wastes healing items](bugfix-compilation.md#108--blaine-wastes-healing-items) · Base | `4 2 2` | `9 6 5` | Low | High | **Medium** | 4.45 |
| <a name="issue-109"></a>[109 · Cooltrainer switches too often](bugfix-compilation.md#109--cooltrainer-switches-too-often) · Protected | `4 1 2` | `6 6 4` | Low | Medium | **Low** | 3.70 |
| <a name="issue-110"></a>[110 · Counter reuses old damage](bugfix-compilation.md#110--counter-reuses-old-damage) · Protected | `7 2 3` | `9 5 9` | Medium | High | **High** | 5.60 |
| <a name="issue-111"></a>[111 · Counter overcounts decoy damage](bugfix-compilation.md#111--counter-overcounts-decoy-damage) · Protected | `5 1 2` | `10 4 5` | Low | Medium | **Low** | 4.35 |
| <a name="issue-112"></a>[112 · Metronome’s Counter always fails](bugfix-compilation.md#112--metronomes-counter-always-fails) · Protected | `3 0 1` | `2 4 3` | Low | Low | **Note** | 2.10 |
| <a name="issue-113"></a>[113 · Counter announces a meaningless critical](bugfix-compilation.md#113--counter-announces-a-meaningless-critical) · Protected | `1 0 1` | `4 5 4` | Low | Medium | **Low** | 2.15 |
| <a name="issue-114"></a>[114 · Incorrect dual-type effectiveness message](bugfix-compilation.md#114--incorrect-dual-type-effectiveness-message) · Protected | `3 1 1` | `10 9 8` | Low | High | **Medium** | 4.75 |
| <a name="issue-115"></a>[115 · Bide inherits damage after a faint](bugfix-compilation.md#115--bide-inherits-damage-after-a-faint) · Protected | `5 1 2` | `9 3 5` | Low | Medium | **Low** | 4.05 |
| <a name="issue-116"></a>[116 · Bide hits hidden targets](bugfix-compilation.md#116--bide-hits-hidden-targets) · Protected | `5 1 2` | `9 4 6` | Low | Medium | **Low** | 4.30 |
| <a name="issue-117"></a>[117 · Victory music plays on a blackout](bugfix-compilation.md#117--victory-music-plays-on-a-blackout) · Protected | `1 0 1` | `9 4 6` | Low | Medium | **Low** | 2.95 |
| <a name="issue-118"></a>[118 · Jump Kick always costs one HP on a miss](bugfix-compilation.md#118--jump-kick-always-costs-one-hp-on-a-miss) · Protected | `5 1 2` | `10 6 7` | Low | High | **Medium** | 4.85 |
| <a name="issue-119"></a>[119 · Reflect or Light Screen wraps defense](bugfix-compilation.md#119--reflect-or-light-screen-wraps-defense) · Protected | `7 2 3` | `10 2 6` | Medium | Medium | **Medium** | 5.00 |
| <a name="issue-120"></a>[120 · Opposing Reflect changes confusion damage](bugfix-compilation.md#120--opposing-reflect-changes-confusion-damage) · Protected | `4 1 2` | `6 3 4` | Low | Medium | **Low** | 3.25 |
| <a name="issue-121"></a>[121 · Damage calculation freezes](bugfix-compilation.md#121--damage-calculation-freezes) · Protected | `7 4 5` | `10 2 7` | Medium | Medium | **Medium** | 5.80 |
| <a name="issue-122"></a>[122 · Exp. All divides the reward twice](bugfix-compilation.md#122--exp-all-divides-the-reward-twice) · Protected | `6 5 8` | `10 7 8` | Medium | High | **High** | 7.05 |
| <a name="issue-123"></a>[123 · Badge boosts stack repeatedly](bugfix-compilation.md#123--badge-boosts-stack-repeatedly) · Protected | `8 6 4` | `10 8 10` | Medium | High | **High** | 7.50 |
| <a name="issue-124"></a>[124 · Stat changes erase or repeat status penalties](bugfix-compilation.md#124--stat-changes-erase-or-repeat-status-penalties) · Protected | `6 2 3` | `10 6 7` | Medium | High | **High** | 5.45 |
| <a name="issue-125"></a>[125 · Cures erase stage changes](bugfix-compilation.md#125--cures-erase-stage-changes) · Protected | `5 1 3` | `10 6 6` | Low | High | **Medium** | 4.90 |
| <a name="issue-126"></a>[126 · Stat cap and stage diverge](bugfix-compilation.md#126--stat-cap-and-stage-diverge) · Protected | `4 1 3` | `10 4 5` | Low | Medium | **Low** | 4.25 |
| <a name="issue-127"></a>[127 · A stat drop raises a capped stat](bugfix-compilation.md#127--a-stat-drop-raises-a-capped-stat) · Protected | `6 1 3` | `10 2 5` | Medium | Medium | **Medium** | 4.45 |
| <a name="issue-128"></a>[128 · Multiple levels skip moves](bugfix-compilation.md#128--multiple-levels-skip-moves) · Protected | `6 3 9` | `10 6 8` | Medium | High | **High** | 6.65 |
| <a name="issue-129"></a>[129 · Mimic displays impossible PP](bugfix-compilation.md#129--mimic-displays-impossible-pp) · Protected | `2 0 1` | `10 6 5` | Low | High | **Medium** | 3.55 |
| <a name="issue-130"></a>[130 · Learning cancels Mimic](bugfix-compilation.md#088--learning-a-move-erases-copied-moves) · Protected | `4 1 3` | `9 3 4` | Low | Medium | **Low** | 3.85 |
| <a name="issue-131"></a>[131 · Binding spends PP below zero](bugfix-compilation.md#131--binding-spends-pp-below-zero) · Protected | `6 2 7` | `10 4 7` | Medium | High | **High** | 5.75 |
| <a name="issue-132"></a>[132 · Mid-turn thaw desynchronizes peers](bugfix-compilation.md#132--mid-turn-thaw-desynchronizes-peers) · Protected | `7 1 4` | `4 2 5` | Medium | Medium | **Medium** | 3.95 |
| <a name="issue-133"></a>[133 · Minimized substitute redraw](bugfix-compilation.md#133--minimized-substitute-redraw) · Base | `1 0 1` | `10 4 4` | Low | Medium | **Low** | 2.90 |
| <a name="issue-134"></a>[134 · Dungeon gets the wrong transition](bugfix-compilation.md#134--dungeon-gets-the-wrong-transition) · Protected | `1 0 1` | `10 9 3` | Low | High | **Medium** | 3.55 |
| <a name="issue-135"></a>[135 · Repeated attacks lose accuracy each turn](bugfix-compilation.md#135--repeated-attacks-lose-accuracy-each-turn) · Protected | `6 2 3` | `9 6 7` | Medium | High | **High** | 5.30 |
| <a name="issue-254"></a>[254 · Leech Seed heals more HP than it drains](bugfix-compilation.md#254--leech-seed-heals-more-hp-than-it-drains) · Changed | `4 1 2` | `10 5 6` | Low | High | **Medium** | 4.35 |
| <a name="issue-271"></a>[271 · Trainer switches erase status penalties](bugfix-compilation.md#271--trainer-switches-erase-status-penalties) · Changed | `5 2 2` | `10 4 4` | Low | Medium | **Low** | 4.45 |
| <a name="issue-273"></a>[273 · Switch messages divide by zero](bugfix-compilation.md#273--switch-messages-divide-by-zero) · Protected | `7 4 4` | `10 0 3` | Medium | Medium | **Medium** | 4.95 |
| <a name="issue-275"></a>[275 · Battle transition uses the last trainer level](bugfix-compilation.md#275--battle-transition-uses-the-last-trainer-level) · Changed | `1 0 1` | `10 8 3` | Low | High | **Medium** | 3.40 |

### Menus, map events and audiovisual effects

| Report and status | G P S | R E D | Impact | Likelihood | Severity | Score / 10 |
| --- | --- | --- | --- | --- | --- | ---: |
| <a name="issue-136"></a>[136 · Max Ether and Max Elixir at full PP](bugfix-compilation.md#136--max-ether-and-max-elixir-at-full-pp) · Protected | `3 1 4` | `10 5 5` | Low | High | **Medium** | 4.30 |
| <a name="issue-137"></a>[137 · Psychic wave leaves the screen shifted](bugfix-compilation.md#137--psychic-wave-leaves-the-screen-shifted) · Protected | `1 0 1` | `9 5 4` | Low | Medium | **Low** | 2.90 |
| <a name="issue-138"></a>[138 · Recall praise after healing](bugfix-compilation.md#138--recall-praise-after-healing) · Protected | `1 0 1` | `10 6 4` | Low | High | **Medium** | 3.20 |
| <a name="issue-139"></a>[139 · Wrong move replacement sound](bugfix-compilation.md#139--wrong-move-replacement-sound) · Base | `1 0 1` | `10 6 4` | Low | High | **Medium** | 3.20 |
| <a name="issue-140"></a>[140 · Trainer healing leaves an obsolete HUD](bugfix-compilation.md#140--trainer-healing-leaves-an-obsolete-hud) · Protected | `4 1 2` | `9 6 6` | Low | High | **Medium** | 4.35 |
| <a name="issue-141"></a>[141 · Cinnabar shore inherits encounters](bugfix-compilation.md#141--cinnabar-shore-inherits-encounters) · Base | `8 4 9` | `9 5 10` | High | High | **Critical** | 7.25 |
| <a name="issue-142"></a>[142 · Decorative forest grass](bugfix-compilation.md#142--decorative-forest-grass) · Base | `2 0 1` | `9 6 4` | Low | Medium | **Low** | 3.30 |
| <a name="issue-143"></a>[143 · Adding to a full item stack](bugfix-compilation.md#143--adding-to-a-full-item-stack) · Base | `5 2 4` | `9 4 5` | Medium | Medium | **Medium** | 4.70 |
| <a name="issue-144"></a>[144 · Instant text after the Bike Shop](bugfix-compilation.md#144--instant-text-after-the-bike-shop) · Base | `2 1 4` | `10 7 9` | Low | High | **Medium** | 4.75 |
| <a name="issue-145"></a>[145 · Sign on the Route 16 boundary](bugfix-compilation.md#145--sign-on-the-route-16-boundary) · Protected | `1 0 1` | `10 5 4` | Low | Medium | **Low** | 3.05 |
| <a name="issue-146"></a>[146 · Jump lands on a person](bugfix-compilation.md#146--jump-lands-on-a-person) · Protected | `3 1 2` | `6 4 6` | Low | Medium | **Low** | 3.35 |
| <a name="issue-147"></a>[147 · Bicycle music after a fall](bugfix-compilation.md#147--bicycle-music-after-a-fall) · Protected | `1 0 2` | `10 6 5` | Low | High | **Medium** | 3.45 |
| <a name="issue-148"></a>[148 · Escape Rope faces the wrong way](bugfix-compilation.md#148--escape-spins-show-wrong-directions-or-letters) · Protected | `1 0 1` | `10 6 3` | Low | High | **Medium** | 3.10 |
| <a name="issue-149"></a>[149 · Itemfinder misses coordinate zero](bugfix-compilation.md#149--itemfinder-misses-coordinate-zero) · Latent | `2 1 1` | `10 0 2` | Low | Medium | **Low** | 2.55 |
| <a name="issue-150"></a>[150 · Asymmetric NPC roaming](bugfix-compilation.md#150--asymmetric-npc-roaming) · Latent | `2 0 2` | `6 4 2` | Low | Medium | **Low** | 2.50 |
| <a name="issue-151"></a>[151 · NPC vanishes on the screen edge](bugfix-compilation.md#151--npc-vanishes-on-the-screen-edge) · Protected | `1 0 1` | `10 7 4` | Low | High | **Medium** | 3.35 |
| <a name="issue-152"></a>[152 · NPC pauses for 256 ticks](bugfix-compilation.md#152--npc-pauses-for-256-ticks) · Protected | `2 0 1` | `7 5 3` | Low | Medium | **Low** | 2.75 |
| <a name="issue-153"></a>[153 · Wrong side of the binoculars](bugfix-compilation.md#153--wrong-side-of-the-binoculars) · Protected | `1 0 1` | `10 5 5` | Low | High | **Medium** | 3.15 |
| <a name="issue-154"></a>[154 · Trainer result strings alias](bugfix-compilation.md#154--trainer-result-strings-alias) · Protected | `1 0 1` | `10 5 3` | Low | Medium | **Low** | 2.95 |
| <a name="issue-155"></a>[155 · Oversized sprites damage the Hall of Fame](bugfix-compilation.md#155--oversized-sprites-damage-the-hall-of-fame) · Protected | `5 2 10` | `10 1 8` | Medium | Medium | **Medium** | 5.60 |
| <a name="issue-156"></a>[156 · Strength smoke changes another sprite](bugfix-compilation.md#156--strength-smoke-changes-another-sprite) · Protected | `1 0 1` | `8 4 4` | Low | Medium | **Low** | 2.60 |
| <a name="issue-157"></a>[157 · Surf through a blocking sprite](bugfix-compilation.md#157--surf-through-a-blocking-sprite) · Base | `4 3 2` | `9 5 6` | Low | High | **Medium** | 4.60 |
| <a name="issue-238"></a>[238 · Walking on a water square](bugfix-compilation.md#238--walking-on-a-water-square) · Protected | `3 2 2` | `9 4 6` | Low | Medium | **Low** | 4.00 |
| <a name="issue-158"></a>[158 · Slot graphics read past their end](bugfix-compilation.md#158--slot-graphics-read-past-their-end) · Protected | `1 0 1` | `10 7 2` | Low | High | **Medium** | 3.15 |
| <a name="issue-159"></a>[159 · Lucky machine misses the first seven](bugfix-compilation.md#159--lucky-machine-misses-the-first-seven) · Protected | `3 1 2` | `6 4 3` | Low | Medium | **Low** | 3.05 |
| <a name="issue-160"></a>[160 · Lucky machine stops on the wrong pair](bugfix-compilation.md#160--lucky-machine-stops-on-the-wrong-pair) · Protected | `3 1 2` | `6 4 3` | Low | Medium | **Low** | 3.05 |
| <a name="issue-161"></a>[161 · Forty hidden coins pay twenty](bugfix-compilation.md#161--forty-hidden-coins-pay-twenty) · Protected | `3 1 7` | `10 6 6` | Medium | High | **High** | 5.00 |
| <a name="issue-162"></a>[162 · Intro star count](bugfix-compilation.md#162--intro-star-count) · Protected | `0 0 0` | `10 10 1` | Low | High | **Note** | 3.10 |
| <a name="issue-163"></a>[163 · Healing monitor copies an extra tile](bugfix-compilation.md#163--healing-monitor-copies-an-extra-tile) · Protected | `1 0 1` | `10 9 2` | Low | High | **Medium** | 3.45 |
| <a name="issue-164"></a>[164 · TM and HM names change on selection](bugfix-compilation.md#164--tm-and-hm-names-change-on-selection) · Protected | `3 1 1` | `10 7 5` | Low | High | **Medium** | 4.15 |
| <a name="issue-165"></a>[165 · Naming screen ED graphic](bugfix-compilation.md#165--naming-screen-ed-graphic) · Base | `1 0 1` | `8 7 3` | Low | Medium | **Low** | 2.95 |
| <a name="issue-166"></a>[166 · NPC movement pointer carry](bugfix-compilation.md#166--npc-movement-pointer-carry) · Latent | `4 1 2` | `9 0 1` | Low | Medium | **Low** | 2.95 |
| <a name="issue-167"></a>[167 · Misaligned collision pair scan](bugfix-compilation.md#167--misaligned-collision-pair-scan) · Protected | `4 3 2` | `9 3 3` | Low | Medium | **Low** | 4.00 |
| <a name="issue-168"></a>[168 · Oak walks into a wall](bugfix-compilation.md#168--oak-walks-into-a-wall) · Unverified | `5 5 3` | `3 3 5` | Medium | Medium | **Medium** | 4.10 |
| <a name="issue-169"></a>[169 · Faint and trainer sprites tear](bugfix-compilation.md#169--faint-and-trainer-sprites-tear) · Protected | `1 0 1` | `7 7 4` | Low | Medium | **Low** | 2.90 |
| <a name="issue-170"></a>[170 · Final slide tile disappears](bugfix-compilation.md#170--final-slide-tile-disappears) · Protected | `1 0 1` | `9 7 3` | Low | High | **Medium** | 3.10 |
| <a name="issue-171"></a>[171 · Incomplete sprites during VBlank](bugfix-compilation.md#171--incomplete-sprites-during-vblank) · Base | `1 0 1` | `5 7 4` | Low | Medium | **Low** | 2.60 |
| <a name="issue-172"></a>[172 · Trainer Card transition on a replacement LCD](bugfix-compilation.md#172--trainer-card-transition-on-a-replacement-lcd) · Unverified | `1 0 1` | `5 2 3` | Low | Medium | **Low** | 1.75 |
| <a name="issue-173"></a>[173 · Opponent Double-Edge points the wrong way](bugfix-compilation.md#173--opponent-double-edge-points-the-wrong-way) · Protected | `1 0 1` | `10 5 5` | Low | High | **Medium** | 3.15 |
| <a name="issue-174"></a>[174 · Sprite 15 turns after dialogue](bugfix-compilation.md#174--sprite-15-turns-after-dialogue) · Base | `1 0 1` | `10 4 4` | Low | Medium | **Low** | 2.90 |
| <a name="issue-175"></a>[175 · Pewter guide exits from the wrong square](bugfix-compilation.md#175--pewter-guide-exits-from-the-wrong-square) · Protected | `1 0 1` | `9 6 4` | Low | Medium | **Low** | 3.05 |
| <a name="issue-176"></a>[176 · Oak’s Lab music timing](bugfix-compilation.md#176--oaks-lab-music-timing) · Unverified | `1 0 1` | `4 5 4` | Low | Medium | **Low** | 2.15 |
| <a name="issue-177"></a>[177 · Hidden item jingle during a fade](bugfix-compilation.md#177--hidden-item-jingle-during-a-fade) · Unverified | `1 0 1` | `4 4 4` | Low | Medium | **Low** | 2.00 |
| <a name="issue-178"></a>[178 · Upward pitch slide jumps](bugfix-compilation.md#178--upward-pitch-slide-jumps) · Protected | `1 0 1` | `10 5 3` | Low | Medium | **Low** | 2.95 |
| <a name="issue-179"></a>[179 · Articuno and museum cries](bugfix-compilation.md#179--articuno-and-museum-cries) · Unverified | `1 0 1` | `6 5 4` | Low | Medium | **Low** | 2.45 |
| <a name="issue-180"></a>[180 · Incorrect cry in Oak’s introduction](bugfix-compilation.md#180--incorrect-cry-in-oaks-introduction) · Base | `1 0 1` | `10 10 7` | Low | High | **Medium** | 4.10 |
| <a name="issue-181"></a>[181 · Oak’s overlapping instructions](bugfix-compilation.md#181--oaks-overlapping-instructions) · Base | `2 1 1` | `9 7 5` | Low | High | **Medium** | 3.75 |
| <a name="issue-182"></a>[182 · Misleading trade evolution text](bugfix-compilation.md#182--misleading-trade-evolution-text) · Base | `3 1 1` | `10 6 6` | Low | High | **Medium** | 4.10 |
| <a name="issue-183"></a>[183 · Route 8 chemistry abbreviation](bugfix-compilation.md#183--route-8-chemistry-abbreviation) · Choice | `0 0 0` | `10 9 4` | Low | High | **Note** | 3.25 |
| <a name="issue-184"></a>[184 · No lucky machine](bugfix-compilation.md#184--no-lucky-machine) · Protected | `3 1 3` | `4 7 3` | Low | Medium | **Low** | 3.35 |
| <a name="issue-185"></a>[185 · Route 8 guard faces the wrong way](bugfix-compilation.md#185--route-8-guard-faces-the-wrong-way) · Base | `1 0 1` | `10 6 4` | Low | High | **Medium** | 3.20 |
| <a name="issue-186"></a>[186 · Trapped in Mr. Fuji’s house](bugfix-compilation.md#186--trapped-in-mr-fujis-house) · Protected | `7 8 6` | `8 3 6` | High | Medium | **High** | 6.50 |
| <a name="issue-187"></a>[187 · Tower rival reads extra coordinates](bugfix-compilation.md#187--tower-rival-reads-extra-coordinates) · Protected | `4 2 2` | `7 2 3` | Low | Medium | **Low** | 3.35 |
| <a name="issue-188"></a>[188 · Mt. Moon battles stay disabled](bugfix-compilation.md#188--mt-moon-battles-stay-disabled) · Base | `6 5 6` | `8 3 6` | Medium | Medium | **Medium** | 5.65 |
| <a name="issue-189"></a>[189 · Holding A keeps the save dialog open](bugfix-compilation.md#189--holding-a-keeps-the-save-dialog-open) · Choice | `0 0 0` | `10 10 7` | Low | High | **Note** | 3.70 |
| <a name="issue-257"></a>[257 · Marsh and Volcano Badges play part of a ball effect](bugfix-compilation.md#257--marsh-and-volcano-badges-play-part-of-a-ball-effect) · Changed | `1 0 1` | `10 8 4` | Low | High | **Medium** | 3.50 |
| <a name="issue-262"></a>[262 · Copyright screen copies an extra tile](bugfix-compilation.md#262--copyright-screen-copies-an-extra-tile) · Protected | `0 0 0` | `10 10 1` | Low | High | **Note** | 3.10 |
| <a name="issue-263"></a>[263 · Perfect pitch loses the high byte increment](bugfix-compilation.md#263--perfect-pitch-loses-the-high-byte-increment) · Protected | `1 0 1` | `10 2 2` | Low | Medium | **Low** | 2.40 |
| <a name="issue-265"></a>[265 · Scrambled tiles on entering the Trade Center](bugfix-compilation.md#265--scrambled-tiles-on-entering-the-trade-center) · Changed | `1 0 1` | `4 4 3` | Low | Medium | **Low** | 1.90 |
| <a name="issue-266"></a>[266 · Letters replace the player during an escape](bugfix-compilation.md#148--escape-spins-show-wrong-directions-or-letters) · Protected | `1 0 1` | `7 7 4` | Low | Medium | **Low** | 2.90 |
| <a name="issue-267"></a>[267 · Game Freak logo flickers during the star animation](bugfix-compilation.md#267--game-freak-logo-flickers-during-the-star-animation) · Changed | `1 0 1` | `8 8 3` | Low | High | **Medium** | 3.10 |
| <a name="issue-276"></a>[276 · Slot payouts interrupt the coin sound](bugfix-compilation.md#276--slot-payouts-interrupt-the-coin-sound) · Changed | `1 0 1` | `10 7 4` | Low | High | **Medium** | 3.35 |

### Data integrity and exceptional states

| Report and status | G P S | R E D | Impact | Likelihood | Severity | Score / 10 |
| --- | --- | --- | --- | --- | --- | ---: |
| <a name="issue-190"></a>[190 · Empty stack wraps the inventory count](bugfix-compilation.md#190--empty-stack-wraps-the-inventory-count) · Protected | `6 3 7` | `9 4 10` | Medium | High | **High** | 6.10 |
| <a name="issue-191"></a>[191 · List cursor leaves the inventory](bugfix-compilation.md#191--list-cursor-leaves-the-inventory) · Protected | `4 1 2` | `9 4 9` | Low | High | **Medium** | 4.35 |
| <a name="issue-192"></a>[192 · Party list and stored Pokémon disagree](bugfix-compilation.md#192--party-list-and-stored-pokémon-disagree) · Protected | `7 3 9` | `9 3 6` | Medium | Medium | **Medium** | 6.10 |
| <a name="issue-193"></a>[193 · Name runs into the next field](bugfix-compilation.md#193--name-runs-into-the-next-field) · Protected | `2 0 1` | `10 2 4` | Low | Medium | **Low** | 2.85 |
| <a name="issue-194"></a>[194 · Damaged PC box becomes trusted](bugfix-compilation.md#194--damaged-pc-box-becomes-trusted) · Protected | `9 7 10` | `9 1 4` | High | Medium | **High** | 7.05 |
| <a name="issue-195"></a>[195 · Rejected save looks successful](bugfix-compilation.md#195--rejected-save-looks-successful) · Protected | `7 6 8` | `9 2 3` | High | Medium | **High** | 6.10 |
| <a name="issue-196"></a>[196 · Reordered save bytes escape detection](bugfix-compilation.md#196--reordered-save-bytes-escape-detection) · Protected | `7 5 9` | `10 1 3` | High | Medium | **High** | 6.05 |
| <a name="issue-197"></a>[197 · Missing item action](bugfix-compilation.md#197--missing-item-action) · Protected | `6 3 4` | `8 2 4` | Medium | Medium | **Medium** | 4.60 |
| <a name="issue-198"></a>[198 · Invalid move disrupts the menu](bugfix-compilation.md#198--invalid-move-disrupts-the-menu) · Protected | `4 1 2` | `9 2 4` | Low | Medium | **Low** | 3.55 |
| <a name="issue-199"></a>[199 · Invalid map script or movement](bugfix-compilation.md#199--invalid-map-script-or-movement) · Protected | `7 6 6` | `8 2 4` | Medium | Medium | **Medium** | 5.75 |
| <a name="issue-200"></a>[200 · Dialogue runs an unintended command](bugfix-compilation.md#200--dialogue-runs-an-unintended-command) · Protected | `8 6 6` | `8 2 5` | High | Medium | **High** | 6.10 |
| <a name="issue-201"></a>[201 · Cable transfer escapes its buffer](bugfix-compilation.md#201--cable-transfer-escapes-its-buffer) · Protected | `8 5 6` | `9 2 4` | Medium | Medium | **Medium** | 5.95 |
| <a name="issue-202"></a>[202 · Empty link selection](bugfix-compilation.md#202--empty-link-selection) · Protected | `6 3 7` | `9 2 4` | Medium | Medium | **Medium** | 5.20 |
| <a name="issue-203"></a>[203 · Encounter changes a bag quantity](bugfix-compilation.md#203--encounter-changes-a-bag-quantity) · Unverified | `5 3 8` | `6 3 8` | Medium | Medium | **Medium** | 5.20 |
| <a name="issue-204"></a>[204 · Unexpected Rhydon](bugfix-compilation.md#204--unexpected-rhydon) · Unverified | `5 2 9` | `6 2 5` | Medium | Medium | **Medium** | 4.70 |
| <a name="issue-205"></a>[205 · Time Capsule eligibility mismatch](bugfix-compilation.md#205--time-capsule-eligibility-mismatch) · Unverified | `5 2 8` | `6 2 5` | Medium | Medium | **Medium** | 4.55 |
| <a name="issue-206"></a>[206 · Trade evolution introduces a later move](bugfix-compilation.md#206--trade-evolution-introduces-a-later-move) · Unverified | `6 3 8` | `7 3 5` | Medium | Medium | **Medium** | 5.30 |
| <a name="issue-207"></a>[207 · Route 6 enters the wrong event](bugfix-compilation.md#207--route-6-enters-the-wrong-event) · Unverified | `5 4 4` | `6 3 5` | Medium | Medium | **Medium** | 4.50 |
| <a name="issue-208"></a>[208 · Walking through solid tiles](bugfix-compilation.md#208--walking-through-solid-tiles) · Unverified | `8 8 5` | `6 3 9` | High | Medium | **High** | 6.60 |
| <a name="issue-209"></a>[209 · Shop inventory changes after a malformed name](bugfix-compilation.md#209--shop-inventory-changes-after-a-malformed-name) · Unverified | `5 2 3` | `5 2 4` | Medium | Medium | **Medium** | 3.55 |
| <a name="issue-210"></a>[210 · NPCs copy the player’s image](bugfix-compilation.md#210--npcs-copy-the-players-image) · Unverified | `1 0 1` | `6 2 4` | Low | Medium | **Low** | 2.00 |
| <a name="issue-211"></a>[211 · Saving on a cut tree](bugfix-compilation.md#211--saving-on-a-cut-tree) · Unverified | `3 1 2` | `9 6 7` | Low | High | **Medium** | 4.20 |
| <a name="issue-212"></a>[212 · Zoo Chansey looks away](bugfix-compilation.md#212--zoo-chansey-looks-away) · Unverified | `1 0 1` | `8 2 4` | Low | Medium | **Low** | 2.30 |
| <a name="issue-213"></a>[213 · Battle continues after a capture](bugfix-compilation.md#213--battle-continues-after-a-capture) · Unverified | `6 3 4` | `5 1 4` | Medium | Low | **Low** | 4.00 |
| <a name="issue-214"></a>[214 · Invalid trainer damages party data](bugfix-compilation.md#214--invalid-trainer-damages-party-data) · Unverified | `9 6 10` | `6 1 5` | High | Medium | **High** | 6.50 |
| <a name="issue-215"></a>[215 · Battle sprites appear reversed](bugfix-compilation.md#215--battle-sprites-appear-reversed) · Unverified | `1 0 3` | `5 2 5` | Low | Medium | **Low** | 2.25 |
| <a name="issue-259"></a>[259 · Pokémon removal shifts beyond the species list](bugfix-compilation.md#259--pokémon-removal-shifts-beyond-the-species-list) · Protected | `8 5 9` | `9 1 4` | High | Medium | **High** | 6.25 |
| <a name="issue-261"></a>[261 · Three predefined calls select unrelated ROM banks](bugfix-compilation.md#261--three-predefined-calls-select-unrelated-rom-banks) · Protected | `6 3 3` | `10 0 1` | Medium | Medium | **Medium** | 4.15 |
| <a name="issue-277"></a>[277 · Invalid wild species reach battle setup](bugfix-compilation.md#277--invalid-wild-species-reach-battle-setup) · Protected | `5 2 3` | `10 0 2` | Medium | Medium | **Medium** | 3.80 |

### Gameplay and presentation choices

| Report and status | G P S | R E D | Impact | Likelihood | Severity | Score / 10 |
| --- | --- | --- | --- | --- | --- | ---: |
| <a name="issue-216"></a>[216 · A second Repel replaces the first](bugfix-compilation.md#216--a-second-repel-replaces-the-first) · Choice | `2 1 2` | `10 8 6` | Low | High | **Medium** | 4.30 |
| <a name="issue-217"></a>[217 · Elevator moves on the same floor](bugfix-compilation.md#217--elevator-moves-on-the-same-floor) · Choice | `1 0 1` | `10 8 5` | Low | High | **Medium** | 3.60 |
| <a name="issue-218"></a>[218 · Stationary characters lack turning art](bugfix-compilation.md#218--stationary-characters-lack-turning-art) · Choice | `0 0 0` | `10 9 3` | Low | High | **Note** | 3.15 |
| <a name="issue-219"></a>[219 · Marowak changes between attempts](bugfix-compilation.md#219--marowak-changes-between-attempts) · Choice | `1 0 1` | `9 5 3` | Low | Medium | **Low** | 2.80 |
| <a name="issue-220"></a>[220 · Low-health alarm interrupts sound](bugfix-compilation.md#220--low-health-alarm-interrupts-sound) · Changed | `1 0 1` | `8 4 6` | Low | Medium | **Low** | 2.80 |
| <a name="issue-221"></a>[221 · Different switch sequences](bugfix-compilation.md#221--different-switch-sequences) · Choice | `1 0 1` | `10 5 4` | Low | Medium | **Low** | 3.05 |

### Reports specific to other versions

| Report and status | G P S | R E D | Impact | Likelihood | Severity | Score / 10 |
| --- | --- | --- | --- | --- | --- | ---: |
| <a name="issue-222"></a>[222 · Empty party menu](bugfix-compilation.md#222--empty-party-menu) · Other | `5 2 3` | `9 4 5` | Medium | Medium | **Medium** | 4.55 |
| <a name="issue-223"></a>[223 · Catch into a full box](bugfix-compilation.md#223--catch-into-a-full-box) · Other | `7 4 9` | `9 6 7` | Medium | High | **High** | 6.85 |
| <a name="issue-224"></a>[224 · Select carries between lists](bugfix-compilation.md#224--select-carries-between-lists) · Other | `8 5 7` | `9 5 9` | High | High | **Critical** | 7.05 |
| <a name="issue-225"></a>[225 · Transfer changes species 255](bugfix-compilation.md#225--transfer-changes-species-255) · Other | `5 2 10` | `9 2 5` | Medium | Medium | **Medium** | 5.30 |
| <a name="issue-226"></a>[226 · Title screen shows through the player](bugfix-compilation.md#226--title-screen-shows-through-the-player) · Other | `1 0 1` | `10 10 4` | Low | High | **Medium** | 3.80 |
| <a name="issue-227"></a>[227 · Trade palette persists](bugfix-compilation.md#227--trade-palette-persists) · Base | `1 0 2` | `9 4 4` | Low | Medium | **Low** | 2.90 |
| <a name="issue-228"></a>[228 · Jigglypuff has the wrong colors](bugfix-compilation.md#228--jigglypuff-has-the-wrong-colors) · Other | `1 0 1` | `10 8 6` | Low | High | **Medium** | 3.70 |
| <a name="issue-229"></a>[229 · Fishing produces Dragonite](bugfix-compilation.md#229--fishing-produces-dragonite) · Other | `6 4 9` | `8 5 7` | Medium | Medium | **Medium** | 6.30 |
| <a name="issue-230"></a>[230 · Pewter escort bypass](bugfix-compilation.md#230--pewter-escort-bypass) · Other | `6 7 6` | `9 5 8` | Medium | High | **High** | 6.70 |
| <a name="issue-231"></a>[231 · Two rivals on screen](bugfix-compilation.md#231--two-rivals-on-screen) · Other | `1 0 1` | `9 4 6` | Low | Medium | **Low** | 2.95 |
| <a name="issue-232"></a>[232 · Unintended eastward jump](bugfix-compilation.md#232--unintended-eastward-jump) · Other | `5 4 3` | `9 4 5` | Medium | Medium | **Medium** | 4.95 |
| <a name="issue-233"></a>[233 · Silph elevator destinations exchange places](bugfix-compilation.md#233--silph-elevator-destinations-exchange-places) · Other | `5 4 4` | `9 4 6` | Medium | Medium | **Medium** | 5.20 |
| <a name="issue-234"></a>[234 · One hidden pickup removes several](bugfix-compilation.md#234--one-hidden-pickup-removes-several) · Other | `4 2 9` | `10 6 5` | Medium | High | **High** | 5.65 |
| <a name="issue-235"></a>[235 · Starter sequence freezes](bugfix-compilation.md#235--starter-sequence-freezes) · Other | `7 5 4` | `8 4 6` | Medium | Medium | **Medium** | 5.75 |
| <a name="issue-236"></a>[236 · Pewter tips sign typo](bugfix-compilation.md#236--pewter-tips-sign-typo) · Other | `1 0 1` | `10 8 6` | Low | High | **Medium** | 3.70 |
| <a name="issue-237"></a>[237 · Overworld sprites appear at the wrong coordinates](bugfix-compilation.md#237--overworld-sprites-appear-at-the-wrong-coordinates) · Other | `3 1 2` | `7 4 5` | Low | Medium | **Low** | 3.40 |
| <a name="issue-239"></a>[239 · Swift performs an accuracy check](bugfix-compilation.md#239--swift-performs-an-accuracy-check) · Other | `5 1 1` | `5 6 6` | Low | Medium | **Low** | 3.85 |
| <a name="issue-240"></a>[240 · Wrong side faints during binding](bugfix-compilation.md#240--wrong-side-faints-during-binding) · Other | `7 2 4` | `9 4 6` | Medium | Medium | **Medium** | 5.30 |
| <a name="issue-241"></a>[241 · A fainted lead gains experience](bugfix-compilation.md#241--a-fainted-lead-gains-experience) · Other | `4 2 7` | `10 6 6` | Medium | High | **High** | 5.45 |
| <a name="issue-242"></a>[242 · Saffron Gym battle anomalies](bugfix-compilation.md#242--saffron-gym-battle-anomalies) · Other | `6 3 4` | `6 4 5` | Medium | Medium | **Medium** | 4.70 |
| <a name="issue-243"></a>[243 · Stadium seed and poison interaction](bugfix-compilation.md#243--stadium-seed-and-poison-interaction) · Other | `6 1 3` | `9 5 6` | Medium | High | **High** | 4.85 |
| <a name="issue-244"></a>[244 · Stadium sleep and recharge](bugfix-compilation.md#244--stadium-sleep-and-recharge) · Other | `5 1 3` | `9 4 6` | Low | Medium | **Low** | 4.45 |
| <a name="issue-245"></a>[245 · Status effect recolors the attacker](bugfix-compilation.md#245--status-effect-recolors-the-attacker) · Base | `1 0 1` | `9 6 4` | Low | Medium | **Low** | 3.05 |
| <a name="issue-246"></a>[246 · Whirlwind text leaves the box](bugfix-compilation.md#246--whirlwind-text-leaves-the-box) · Other | `1 0 1` | `10 6 5` | Low | High | **Medium** | 3.30 |

### Map data, elevators and interactions

| Report and status | G P S | R E D | Impact | Likelihood | Severity | Score / 10 |
| --- | --- | --- | --- | --- | --- | ---: |
| <a name="issue-247"></a>[247 · North–South Underground Path reads into the next map](bugfix-compilation.md#247--northsouth-underground-path-reads-into-the-next-map) · Changed | `1 0 1` | `10 7 1` | Low | Medium | **Low** | 3.05 |
| <a name="issue-248"></a>[248 · Continue forgets the elevator destination](bugfix-compilation.md#248--continue-forgets-the-elevator-destination) · Changed | `3 2 3` | `10 5 6` | Low | High | **Medium** | 4.45 |
| <a name="issue-249"></a>[249 · Elevator shake overwrites the top visible row](bugfix-compilation.md#249--elevator-shake-overwrites-the-top-visible-row) · Changed | `1 0 1` | `10 7 3` | Low | High | **Medium** | 3.25 |
| <a name="issue-250"></a>[250 · Rocket Hideout door sound repeats](bugfix-compilation.md#250--rocket-hideout-door-sound-repeats) · Changed | `1 0 1` | `10 7 5` | Low | High | **Medium** | 3.45 |
| <a name="issue-251"></a>[251 · Mimic leaves old battle text under its prompt](bugfix-compilation.md#251--mimic-leaves-old-battle-text-under-its-prompt) · Changed | `1 0 1` | `10 5 5` | Low | High | **Medium** | 3.15 |
| <a name="issue-252"></a>[252 · Healing an empty party overruns party and sprite data](bugfix-compilation.md#252--healing-an-empty-party-overruns-party-and-sprite-data) · Changed | `8 5 8` | `10 1 4` | High | Medium | **High** | 6.25 |
| <a name="issue-253"></a>[253 · Celadon shopper sends players to the wrong city](bugfix-compilation.md#253--celadon-shopper-sends-players-to-the-wrong-city) · Changed | `2 2 1` | `10 7 5` | Low | High | **Medium** | 4.10 |
| <a name="issue-256"></a>[256 · Viridian Forest repeats Trainer Tips at the exit](bugfix-compilation.md#256--viridian-forest-repeats-trainer-tips-at-the-exit) · Changed | `2 1 1` | `10 7 4` | Low | High | **Medium** | 3.80 |
| <a name="issue-260"></a>[260 · Bench dialogue scans past the table](bugfix-compilation.md#260--bench-dialogue-scans-past-the-table) · Protected | `2 0 1` | `10 5 3` | Low | Medium | **Low** | 3.20 |
| <a name="issue-264"></a>[264 · Turning while using a PC](bugfix-compilation.md#264--turning-while-using-a-pc) · Changed | `1 0 1` | `7 5 4` | Low | Medium | **Low** | 2.60 |
| <a name="issue-268"></a>[268 · Locked Cinnabar Gym door repeats its message](bugfix-compilation.md#268--locked-cinnabar-gym-door-repeats-its-message) · Protected | `2 2 1` | `8 4 4` | Low | Medium | **Low** | 3.25 |
| <a name="issue-269"></a>[269 · Holding A at binoculars stops walkers](bugfix-compilation.md#153--wrong-side-of-the-binoculars) · Protected | `1 0 1` | `8 5 4` | Low | Medium | **Low** | 2.75 |
| <a name="issue-274"></a>[274 · Fishing on an occupied water tile](bugfix-compilation.md#274--fishing-on-an-occupied-water-tile) · Changed | `1 0 1` | `10 6 4` | Low | High | **Medium** | 3.20 |
| <a name="issue-278"></a>[278 · Map objects can occupy the follower slot](bugfix-compilation.md#278--map-objects-can-occupy-the-follower-slot) · Protected | `3 1 2` | `10 0 2` | Low | Medium | **Low** | 2.95 |
