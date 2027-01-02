"""Run the bug audit regressions with python tests/review.py pokeyellow.gbc."""

import argparse
from pathlib import Path
import unittest

from pyboy import PyBoy
from substitute import BattleRoutines, INVULNERABLE, SUBSTITUTE


class ReviewTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        b = cls.b = BattleRoutines(ROM)
        for label in ('PrintText', 'PlayMoveAnimation', 'PlayCurrentMoveAnimation',
                      'PlayCurrentMoveAnimation2', 'PlayBattleAnimation2',
                      'DrawHUDsAndHPBars', 'UpdateHPBar2', 'AnimateSubstituteBreaking', 'UpdateCurMonHPBar',
                      'HealEffect_.playAnim', 'PrintStatText', 'PrintDidntAffectText',
                      'GetMoveName', 'GetMonName', 'GetPartyMonName',
                      'SaveScreenTilesToBuffer1', 'CopyToStringBuffer',
                      'Random', 'SlotMachine_GetWheel2Tiles'):
            b.patch(label, [0xc9])

    @classmethod
    def tearDownClass(cls):
        cls.b.game.stop(save=False)

    def setUp(self):
        self.b.reset(0)

    def put(self, label, values):
        start = self.b.address(label)
        self.b.game.memory[start:start + len(values)] = values

    def test_audio_channel_updates(self):
        b = self.b
        delays = b.address('wChannelNoteDelayCounters')
        vibrato = b.address('wChannelVibratoDelayCounters')
        self.put('wChannelSoundIDs', [1, 1, 0, 1, 1, 0, 0, 1])
        self.put('wChannelNoteDelayCounters', [5] * 8)
        self.put('wChannelVibratoDelayCounters', [3] * 8)
        self.put('wChannelFlags1', [0, 0, 0, 4, 4, 0, 0, 4])
        self.put('wChannelFlags2', [0] * 7 + [1])  # execute_music on channel 8
        b.set('wMuteAudioAndPauseMusic', 1)
        b.run('Audio1_UpdateMusic')
        self.assertEqual(b.get('wMuteAudioAndPauseMusic'), 0x81)
        self.assertEqual(b.game.memory[delays:delays + 8], [5, 5, 5, 5, 4, 5, 5, 4])
        b.set('wMuteAudioAndPauseMusic', 0)
        b.run('Audio1_UpdateMusic')
        self.assertEqual(b.game.memory[delays:delays + 8], [4, 4, 5, 4, 3, 5, 5, 3])
        # SFX overrides music on channel 1. Only channel 2 and the override on 8 advance.
        self.assertEqual(b.game.memory[vibrato:vibrato + 8], [3, 2, 3, 3, 3, 3, 3, 1])

    def test_sparse_sprite_slots(self):
        b = self.b
        b.set('wUpdateSpritesEnabled', 1)
        start = b.address('wSpriteStateData1')
        oam = b.address('wShadowOAM')
        for slot in (0, 7, 15):
            base = start + 16 * slot
            b.game.memory[base] = 1
            b.game.memory[base + 4] = slot
            b.game.memory[base + 6] = 32
        b.run('PrepareOAMData')
        self.assertEqual(b.game.memory[oam:oam + 2], [16, 40])
        self.assertEqual(b.game.memory[oam + 16:oam + 18], [23, 40])
        self.assertEqual(b.game.memory[oam + 32:oam + 34], [31, 40])
        self.assertEqual(b.game.memory[oam + 48], 0xa0)

    def test_strength_smoke_only_updates_y(self):
        b = self.b
        start = b.address('wShadowOAMSprite36')
        # Include the preceding attribute and a guard after the four sprites.
        before = [0x20,
                  111,  64, 1, 0,
                  110, 120, 2, 0,
                  112,  80, 3, 0,
                   90,  88, 4, 0,
                  0x55]
        self.put('wShadowOAMSprite35Attributes', before)
        b.set('wCoordAdjustmentAmount', 1)
        b.game.register_file.D, b.game.register_file.E = divmod(start, 256)
        b.game.register_file.C = 4
        b.run('AdjustOAMBlockYPos')
        expected = before.copy()
        expected[1:-1:4] = [160, 111, 160, 91]
        self.assertEqual(b.game.memory[start - 1:start + 17], expected)

    def test_vending_checks_selected_price(self):
        b = self.b
        for routine in ('DisplayTextBoxID', 'TextBoxBorder', 'UpdateSprites', 'PlaceString'):
            b.patch(routine, [0xc9])
        # Read the simulated selection from hRandomAdd, return A pressed.
        menu = b.address('wCurrentMenuItem')
        b.patch('HandleMenuInput', [0xf0, b.address('hRandomAdd') & 255,
                                    0xea, menu & 255, menu >> 8, 0x3e, 1, 0xc9])
        b.patch('VendingMachineMenu.enoughMoney', [0x3e, 0xfe, 0xc9])
        for drink, price in enumerate((200, 300, 350)):
            for money in (price - 1, price):
                b.set('hRandomAdd', drink)
                self.put('wPlayerMoney', bytes.fromhex(f'{money:06d}'))
                b.run('VendingMachineMenu')
                self.assertEqual(b.game.register_file.A == 0xfe, money == price)

    def test_surf_uses_sprite_facing(self):
        b = self.b
        for direction, button in enumerate((128, 64, 32, 16)):
            b.set('wSpritePlayerStateData1FacingDirection', direction * 4)
            b.set('wPlayerDirection', 0)
            b.run('ItemUseSurfboard.makePlayerMoveForward')
            self.assertEqual(b.get('wSimulatedJoypadStatesEnd'), button)

    def test_frozen_selection_does_not_survive_thaw(self):
        b = self.b
        b.patch('SelectEnemyMove', [0xc9])
        b.patch('MainInBattleLoop.noLinkBattle', [0xc9])
        for turn, mon, side, attacker in ((0, 'Enemy', 'Enemy', 'Player'),
                                          (1, 'Battle', 'Player', 'Enemy')):
            b.reset(turn)
            b.set('w' + mon + 'MonStatus', 32)
            b.set('w' + side + 'SelectedMove', 42)
            b.set('w' + attacker + 'MoveType', 20)
            b.run('MainInBattleLoop.selectEnemyMove')
            b.game.register_file.A = 32
            b.run('CheckDefrost')
            self.assertEqual(b.get('w' + mon + 'MonStatus'), 0)
            self.assertEqual(b.get('w' + side + 'SelectedMove'), 255)

    def test_hyper_beam_ko_and_freeze(self):
        b = self.b
        b.set('wPlayerMoveEffect', 0x50)
        b.run('MirrorMoveCheck.notDone')
        self.assertTrue(b.get('wPlayerBattleStatus2') & 32)
        b.set('hWhoseTurn', 1)
        b.set('wPlayerBattleStatus1', INVULNERABLE | 16)
        b.run('FreezeBurnParalyzeEffect.freeze2')
        self.assertEqual(b.get('wPlayerBattleStatus1'), 0)
        self.assertEqual(b.get('wPlayerBattleStatus2') & 32, 0)

    def test_mirror_move_after_trapped_switch(self):
        b = self.b
        for label in ('SelectEnemyMove', 'SwitchEnemyMon', 'MainInBattleLoop.noLinkBattle'):
            b.patch(label, [0xc9])
        b.set('wLinkState', 4)
        b.set('wSerialExchangeNybbleReceiveData', 4)
        b.set('wPlayerBattleStatus1', 32)
        b.set('wBattleMonMoves', 119)  # Mirror Move
        b.set('wPlayerSelectedMove', 35)  # Wrap
        b.run('MainInBattleLoop.selectEnemyMove')
        self.assertEqual(b.get('wPlayerSelectedMove'), 119)

    def test_bide_respects_invulnerability(self):
        b = self.b
        for turn, side, other, branch in ((0, 'Player', 'Enemy', 'UnleashEnergy'),
                                          (1, 'Enemy', 'Player', 'unleashEnergy')):
            for flag in (0, INVULNERABLE):
                b.reset(turn)
                counter = 'w' + side + 'BideAccumulatedDamage'
                b.set_hp(counter, 300)
                b.set('w' + other + 'BattleStatus1', flag)
                b.run('Check' + side + 'StatusConditions.' + branch)
                self.assertEqual(bool(b.get('wMoveMissed')), bool(flag))
                self.assertEqual(b.hp(counter), 0)

    def test_struggle_and_ghost_matchups(self):
        b = self.b
        for move, attack, defend, damage in ((165, 0, 8, 100), (1, 0, 8, 0), (122, 8, 24, 200)):
            b.reset(0)
            b.set('wPlayerMoveNum', move)
            b.set('wPlayerMoveType', attack)
            self.put('wBattleMonType', [20, 20])
            self.put('wEnemyMonType', [defend, defend])
            b.set('wDamageMultipliers', 10)
            b.set_hp('wDamage', 100)
            b.run('AdjustDamageForMoveType')
            self.assertEqual(b.hp('wDamage'), damage)

    def test_critical_uses_transform_snapshots(self):
        b = self.b
        for turn, side, target in ((0, 'Player', 'Enemy'), (1, 'Enemy', 'Player')):
            for move_type, attack, defense in ((0, 'Attack', 'Defense'), (20, 'Special', 'Special')):
                b.reset(turn)
                b.set('wCriticalHitOrOHKO', 1)
                b.set('w' + side + 'MovePower', 40)
                b.set('w' + side + 'MoveType', move_type)
                b.set_hp('w' + side + 'MonUnmodified' + attack, 84)
                b.set_hp('w' + target + 'MonUnmodified' + defense, 97)
                b.run('GetDamageVarsFor' + side + 'Attack')
                self.assertEqual((b.game.register_file.B, b.game.register_file.C), (84, 97))

    def test_exp_all_reuses_base_reward(self):
        b = self.b
        b.set('wPartyCount', 3)
        self.put('wPartySpecies', [0x69] * 3 + [255])
        b.set('wIsInBattle', 1)
        b.set('wEnemyMonLevel', 7)
        b.set('wEnemyMonBaseExp', 120)
        for n in (1, 2, 3):
            b.set(f'wPartyMon{n}Species', 0x69)
            b.set(f'wPartyMon{n}Level', 6)
            b.set_hp(f'wPartyMon{n}HP', 10)
            self.put(f'wPartyMon{n}Exp', [0, 0, 216])
        for flags in (3, 7):
            b.set('wPartyGainExpFlags', flags)
            b.run('GainExperience', 12)
            self.assertEqual(b.get('wEnemyMonBaseExp'), 120)
        for n, expected in enumerate((316, 316, 256), 1):
            addr = b.address(f'wPartyMon{n}Exp')
            self.assertEqual(int.from_bytes(b.game.memory[addr:addr + 3], 'big'), expected)

    def test_skipped_level_still_teaches_move(self):
        b = self.b
        for routine in ('PrintStatsBox', 'WaitForTextScrollButtonPress', 'LoadScreenTilesFromBuffer1'):
            b.patch(routine, [0xc9])
        b.set('wPartyCount', 2)
        self.put('wPartySpecies', [0x69, 0x69, 255])
        b.set('wIsInBattle', 1)
        b.set('wEnemyMonLevel', 14)
        b.set('wEnemyMonBaseExp', 200)
        b.set('wPartyGainExpFlags', 2)
        b.set('wPartyMon2Species', 0x69)
        b.set('wPartyMon2Level', 7)
        b.set_hp('wPartyMon2MaxHP', 20)
        b.set_hp('wPartyMon2HP', 20)
        self.put('wPartyMon2Exp', [0, 1, 87])  # 7 cubed
        b.run('GainExperience', 30)
        self.assertEqual(b.get('wPartyMon2Level'), 9)
        self.assertEqual(b.get('wPartyMon2Moves'), 0x1c)  # level 8 Sand Attack

    def test_confusion_bypasses_substitutes_and_opposing_reflect(self):
        b = self.b
        b.patch('DrawPlayerHUDAndHPBar', [0xc9])
        remaining = []
        for reflect in (0, 4):
            b.reset(0)
            b.set('wBattleMonLevel', 50)
            b.set_hp('wBattleMonHP', 150)
            b.set_hp('wBattleMonMaxHP', 150)
            b.set_hp('wBattleMonAttack', 100)
            b.set_hp('wBattleMonDefense', 100)
            b.set('wEnemyBattleStatus3', reflect)
            for side in ('wPlayer', 'wEnemy'):
                b.set(side + 'BattleStatus2', SUBSTITUTE)
                b.set(side + 'SubstituteHP', 30)
            b.run('HandleSelfConfusionDamage')
            self.assertEqual(b.get('wEnemyBattleStatus3'), reflect)
            self.assertEqual(b.get('wEnemySubstituteHP'), 30)
            self.assertEqual(b.get('wPlayerSubstituteHP'), 30)
            remaining.append(b.hp('wBattleMonHP'))
        self.assertLess(remaining[0], 150)
        self.assertEqual(*remaining)

    def test_dungeon_transitions(self):
        b = self.b
        for m in (0, 0x53, 0x9f, 0xa0, 0xa1, 0xa2, 0xa5, 0xc2, 0xc5, 0xc6,
                  0xc7, 0xc8, 0xc9, 0xca, 0xe9, 0xea, 0xeb):
            b.set('wCurMap', m)
            b.run('GetBattleTransitionID_IsDungeonMap')
            self.assertEqual(bool(b.game.register_file.C & 4), m != 0, hex(m))

    def test_new_game_clears_cycling_road(self):
        b = self.b
        b.set('wStatusFlags6', 0x22)
        b.run('PrepareOakSpeech', 12)
        self.assertEqual(b.get('wStatusFlags6'), 2)

    def test_slot_machine_seats_and_reel(self):
        b = self.b
        selected = set()
        for roll in range(256):
            b.set('wCurrentMapScriptFlags', 64)
            b.set('hRandomAdd', roll)
            b.run('GameCornerSelectLuckySlotMachine')
            selected.add(b.get('wLuckySlotHiddenEventIndex'))
        occupied = {3, 8, 13, 20, 23, 29, 31, 34}
        self.assertEqual(selected, set(range(1, 37)) - occupied - {6, 9, 28})
        b.set('wSlotMachineFlags', 0x80)
        for symbol, expected in ((2, 0), (6, 0), (10, 3)):
            self.put('wSlotMachineWheel1BottomTile', [symbol, 14, 18])
            self.put('wSlotMachineWheel2BottomTile', [2 if symbol == 10 else symbol, 22, 26])
            b.set('wSlotMachineWheel2SlipCounter', 3)
            b.run('SlotMachine_StopWheel2Early')
            self.assertEqual(b.get('wSlotMachineWheel2SlipCounter'), expected)

    def test_starter_identity_and_item_recipient(self):
        b = self.b
        b.set_hp('wPlayerName', 0x8050)
        b.set_hp('wPartyMon1OT', 0x8050)
        b.set_hp('wPartyMon2OT', 0x8050)
        b.set('wPartyCount', 2)
        self.put('wPartySpecies', [0x54, 0x54, 255])
        for mon in ('wPartyMon1', 'wPartyMon2'):
            b.set(mon + 'Species', 0x54)
            b.set_hp(mon + 'HP', 20)
        b.set('wStarterPikachuRecorded', 1)
        b.set_hp('wStarterPikachuDVs', 0x1234)
        b.set_hp('wPartyMon2DVs', 0x1234)
        for slot, expected in ((0, 0), (1, 5)):
            b.set('wWhichPokemon', 3)
            b.set('wUsedItemOnWhichPokemon', slot)
            b.run('ItemUseMedicine.itemHappiness')
            self.assertEqual(b.get('wWhichPokemon'), 3)
            self.assertEqual(b.get('wPikachuHappiness'), expected)
        b.set_hp('wPartyMon1DVs', 0x1234)
        for legacy in (0, 1):
            b.set('wStarterPikachuRecorded', legacy)
            for slot in (0, 1):
                b.set('wWhichPokemon', slot)
                b.run('IsThisPartyMonStarterPikachu')
                self.assertEqual(bool(b.game.register_file.F & 16), slot == 0)

    def test_interrupted_turn_resumes_animation(self):
        b = self.b
        r = b.game.register_file
        r.B, r.C = divmod(b.address('wSpritePikachuStateData1'), 256)
        b.set('wSpritePikachuStateData1IntraAnimFrameCounter', 6)
        b.run('GetPikachuWalkingAnimationSpeed')
        self.assertEqual(b.get('wSpritePikachuStateData1IntraAnimFrameCounter'), 0)
        self.assertEqual(b.get('wSpritePikachuStateData1AnimFrameCounter'), 1)

    def test_missing_sleeping_starter(self):
        b = self.b
        b.patch('Serial_TryEstablishingExternallyClockedConnection', [0xc9])
        b.patch('EnableAutoTextBoxDrawing', [0xc9])
        b.set('wPikachuOverworldStateFlags', 2)
        b.set('wPikachuSpawnStateFlags', 128)
        b.run('PewterPokecenter_Script')
        self.assertEqual(b.get('wPikachuOverworldStateFlags'), 0)
        self.assertEqual(b.get('wPikachuSpawnStateFlags'), 0)

    def test_dark_cave_keeps_palette(self):
        b = self.b
        b.set('wMapPalOffset', 6)
        b.game.memory[0xff47] = 0xfc  # rBGP
        b.game.register_file.B = 0xe4
        b.run('PikaPicAnimCommand_thunderbolt.UpdatePal')
        self.assertEqual(b.game.memory[0xff47], 0xfc)

    def test_psywave_uses_same_draws(self):
        b = self.b
        # Return 0, then 1, counting draws in a spare byte.
        addr = b.address('wStringBuffer')
        b.patch('BattleRandom', [0x21, addr & 255, addr >> 8, 0x7e, 0x34, 0xc9])
        try:
            for turn, target in enumerate(('Enemy', 'Player')):
                b.reset(turn)
                b.set_hp('wEnemyMonHP', 20)
                b.set_hp('wBattleMonHP', 20)
                b.set('wPlayerMoveNum', 0x95)
                b.set('wEnemyMoveNum', 0x95)
                b.set('wBattleMonLevel', 7)
                b.set('wEnemyMonLevel', 7)
                b.run('ApplyAttackTo' + target + 'Pokemon.specialDamage')
                self.assertEqual(b.hp('wDamage'), 1)
                self.assertEqual(b.get('wStringBuffer'), 2)
        finally:
            b.patch('BattleRandom', [0xaf, 0xc9])

    def test_interruption_and_repeated_accuracy(self):
        b = self.b
        for turn, side, other, branch in (
            (0, 'Player', 'Enemy', 'MonHurtItselfOrFullyParalysed'),
            (1, 'Enemy', 'Player', 'monHurtItselfOrFullyParalysed'),
        ):
            b.reset(turn)
            b.set('w' + side + 'BattleStatus1', INVULNERABLE | 16)
            b.set('w' + side + 'MoveEffect', 0x2b)
            b.run('Check' + side + 'StatusConditions.' + branch)
            self.assertEqual(b.get('w' + side + 'BattleStatus1'), 0)
            b.set('w' + side + 'MoveAccuracy', 255)
            b.set('w' + side + 'MonAccuracyMod', 7)
            b.set('w' + other + 'MonEvasionMod', 8)
            for _ in range(3):
                b.run('CalcHitChance')
                self.assertEqual(b.game.register_file.A, 168)
                self.assertEqual(b.get('w' + side + 'MoveAccuracy'), 255)

    def test_counter_uses_actual_hit_and_substitute_hp(self):
        b = self.b
        b.set('wPlayerMovePower', 50)
        b.set('wPlayerMoveEffect', 0x50)
        b.set('wEnemyBattleStatus2', SUBSTITUTE)
        b.set('wEnemySubstituteHP', 20)
        b.set_hp('wDamage', 300)
        b.run('ApplyDamageToEnemyPokemon')
        self.assertEqual(b.get('wEnemyBattleStatus2'), 0)
        self.assertEqual(b.get('wPlayerMoveEffect'), 0x50)
        self.assertEqual(b.hp('wCounterDamage'), 20)
        b.set('hWhoseTurn', 1)
        b.set('wEnemyMoveNum', 0x44)
        b.set('wEnemySelectedMove', 0x76)  # Metronome
        b.set('wEnemyBattleStatus2', 1)  # X Accuracy
        b.set('wPlayerMoveType', 20)  # later UI changes cannot affect the hit
        b.run('HandleCounterMove')
        self.assertEqual(b.hp('wDamage'), 40)
        b.set_hp('wCounterDamage', 0)
        b.run('HandleCounterMove')
        self.assertEqual(b.get('wMoveMissed'), 1)

    def test_kick_crash_keeps_potential_damage(self):
        b = self.b
        b.set_hp('wDamage', 240)
        b.set('wPlayerMoveEffect', 0x2d)
        b.run('MoveHitTest.moveMissed')
        self.assertEqual(b.get('wMoveMissed'), 1)
        self.assertEqual(b.hp('wDamage'), 240)

    def test_status_protection_and_recharge(self):
        b = self.b
        for turn, side, mon in ((0, 'Enemy', 'Enemy'), (1, 'Player', 'Battle')):
            b.reset(turn)
            b.set('w' + side + 'BattleStatus2', SUBSTITUTE | 32)
            for label in ('SleepEffect', 'ParalyzeEffect_', 'ConfusionSideEffect', 'TrappingEffect'):
                b.run(label)
                self.assertEqual(b.get('w' + mon + 'MonStatus'), 0)
                self.assertEqual(b.get('w' + side + 'BattleStatus1'), 0)
                self.assertEqual(b.get('w' + side + 'BattleStatus2'), SUBSTITUTE | 32)

    def test_rest_and_leech_seed(self):
        b = self.b
        for turn, side, mon in ((0, 'Player', 'Battle'), (1, 'Enemy', 'Enemy')):
            b.reset(turn)
            b.set('w' + side + 'BattleStatus3', 5)
            self.put('w' + side + 'MonStatMods', [7] * 8)
            b.set('w' + side + 'ToxicCounter', 4)
            b.set('w' + mon + 'MonStatus', 8)
            b.set_hp('w' + mon + 'MonMaxHP', 160)
            b.set_hp('w' + mon + 'MonHP', 150)
            b.game.register_file.HL = b.address('w' + mon + 'MonHP')
            b.run('HandlePoisonBurnLeechSeed_DecreaseOwnHP')
            self.assertEqual(b.hp('w' + mon + 'MonHP'), 140)
            self.assertEqual(b.get('w' + side + 'ToxicCounter'), 4)
            b.set('w' + side + 'MoveNum', 0x9c)
            b.run('HealEffect_')
            self.assertEqual(b.get('w' + side + 'BattleStatus3'), 4)
            self.assertEqual(b.get('w' + side + 'ToxicCounter'), 0)

    def test_transformed_pp_and_repeat(self):
        b = self.b
        b.set('wPlayerBattleStatus3', 8)
        b.set('wPlayerMoveListIndex', 2)
        b.run('IncrementMovePP')
        self.assertEqual(b.game.memory[b.address('wPartyMon1PP') + 2], 0)
        self.assertEqual(b.game.memory[b.address('wBattleMonPP') + 2], 1)
        b.set('wBattleMonSpecies', 1)
        b.set('wEnemyMonSpecies', 2)
        b.run('TransformEffect_')
        self.assertEqual(b.get('wBattleMonSpecies'), 1)

    def test_badge_masks_and_link_battles(self):
        b = self.b
        # The Soul Badge boosts Defense and the Thunder Badge boosts Speed.
        stats = (('Attack', 15, 0x01), ('Defense', 80, 0x10),
                 ('Speed', 101, 0x04), ('Special', 998, 0x40))
        for link in (0, 4):
            b.set('wLinkState', link)
            for badges in range(256):
                with self.subTest(link=link, badges=badges):
                    b.set('wObtainedBadges', badges)
                    for stat, base, mask in stats:
                        b.set_hp('wBattleMon' + stat, base)
                    b.run('ApplyBadgeStatBoosts')
                    for stat, base, mask in stats:
                        bonus = base // 8 if not link and badges & mask else 0
                        self.assertEqual(b.hp('wBattleMon' + stat), min(999, base + bonus))

    def test_level_up_rebuild_preserves_turn(self):
        # Use a separate ROM instance so the early return is local to this test.
        b = BattleRoutines(ROM)
        self.addCleanup(b.game.stop, save=False)
        for label in ('DrawPlayerHUDAndHPBar', 'PrintEmptyString',
                      'SaveScreenTilesToBuffer1', 'GainExperience.printGrewLevelText'):
            b.patch(label, [0xc9])
        for turn in (0, 1):
            for status, attack, speed in ((0, 90, 90), (16, 45, 90), (64, 90, 22)):
                with self.subTest(turn=turn, status=status):
                    b.reset(turn)
                    b.set('wCalculateWhoseStats', 1)
                    b.set('wObtainedBadges', 0x55)
                    b.set('wBattleMonStatus', status)
                    for stat in ('Attack', 'Defense', 'Speed', 'Special'):
                        b.set_hp('wPlayerMonUnmodified' + stat, 80)
                        b.set('wPlayerMon' + stat + 'Mod', 9 if stat == 'Defense' else 7)
                    b.run('GainExperience.recalcStatChanges', 5)
                    self.assertEqual(b.hp('wBattleMonAttack'), attack)
                    self.assertEqual(b.hp('wBattleMonDefense'), 180)
                    self.assertEqual(b.hp('wBattleMonSpeed'), speed)
                    self.assertEqual(b.hp('wBattleMonSpecial'), 90)
                    self.assertEqual(b.get('hWhoseTurn'), turn)

    def test_stats_rebuild_once(self):
        b = self.b
        for selector, side, mon in ((0, 'Player', 'Battle'), (1, 'Enemy', 'Enemy')):
            b.reset(1 - selector)
            self.put('w' + side + 'MonStatMods', [7] * 8)
            b.set_hp('w' + side + 'MonUnmodifiedAttack', 80)
            b.set_hp('w' + side + 'MonUnmodifiedDefense', 500)
            b.set('w' + side + 'MonDefenseMod', 12)
            b.set('w' + mon + 'MonStatus', 16)
            b.set('wObtainedBadges', 1)
            for _ in range(2):
                b.set('wCalculateWhoseStats', 1 - selector)
                b.run('UpdateLoweredStatDone.ApplyBadgeBoostsAndStatusPenalties', 3)
                self.assertEqual(b.hp('w' + mon + 'MonAttack'), 40 if selector else 45)
                self.assertEqual(b.hp('w' + mon + 'MonDefense'), 999)
                self.assertEqual(b.get('hWhoseTurn'), 1 - selector)

    def test_capped_raise_preserves_stage(self):
        b = self.b
        b.set('wPlayerMoveEffect', 0x32)
        b.set('wPlayerMonAttackMod', 9)
        b.set_hp('wBattleMonAttack', 999)
        b.run('StatModifierUpEffect')
        self.assertEqual(b.get('wPlayerMonAttackMod'), 9)

    def test_exp_divisor_skips_fainted_members(self):
        b = self.b
        b.set('wPartyCount', 3)
        b.set('wPartyGainExpFlags', 7)
        b.set_hp('wPartyMon1HP', 10)
        b.set_hp('wPartyMon3HP', 10)
        b.set('wEnemyMonBaseExp', 120)
        b.run('DivideExpDataByNumMonsGainingExp')
        self.assertEqual(b.get('wEnemyMonBaseExp'), 60)

    def test_learnset_preserves_copies(self):
        b = self.b
        for transformed in (0, 8):
            b.reset(0)
            b.set('wIsInBattle', 1)
            b.set('wPokedexNum', 0x69)  # Vaporeon
            b.set('wCurEnemyLevel', 42)
            b.set('wPlayerBattleStatus3', transformed)
            b.set('wPartyMon1Moves', 0x66)  # Mimic
            b.set('wBattleMonMoves', 1)
            b.run('LearnMoveFromLevelUp', 4)
            for label, expected in [('wPartyMon1Moves', [0x66, 0x72, 0x36]),
                                    ('wBattleMonMoves', [1, 0, 0] if transformed else [1, 0x72, 0x36])]:
                start = b.address(label)
                self.assertEqual(list(b.game.memory[start:start + 3]), expected)


class BattleStatTests(unittest.TestCase):
    def setUp(self):
        b = self.b = BattleRoutines(ROM)
        self.addCleanup(b.game.stop, save=False)
        for label in ('PrintText', 'PlayMoveAnimation', 'PlayCurrentMoveAnimation',
                      'PlayBattleAnimation', 'PlayBattleAnimation2', 'PrintStatText',
                      'DrawHUDsAndHPBars', 'DrawEnemyHUDAndHPBar', 'UpdateHPBar2',
                      'MoveHitTest'):
            b.patch(label, [0xc9])

    def prepare(self, turn):
        b = self.b
        b.reset(turn)
        b.set('wObtainedBadges', 0x55)
        for side, mon in (('wPlayer', 'wBattleMon'), ('wEnemy', 'wEnemyMon')):
            mods = b.address(side + 'MonStatMods')
            b.game.memory[mods:mods + 8] = [7] * 8
            for stat in ('Attack', 'Defense', 'Speed', 'Special'):
                b.set_hp(side + 'MonUnmodified' + stat, 80)
            b.set_hp(mon + 'MaxHP', 100)
            b.set_hp(mon + 'HP', 40)
        b.run('RebuildPlayerBattleStats', 3)
        b.game.register_file.A = 1
        b.run('RebuildBattleStats', 3)

    def test_status_rounding_survives_unrelated_stage_change(self):
        b = self.b
        cases = (('Attack', 15, 4, 20), ('Speed', 31, 6, 23), ('Speed', 31, None, 23))
        for stat, base, effect, move_type in cases:
            with self.subTest(stat=stat, effect=effect):
                self.prepare(1)
                b.set_hp('wPlayerMonUnmodified' + stat, base)
                b.run('RebuildPlayerBattleStats', 3)
                b.set('wEnemyMoveType', move_type)
                if effect is None:
                    b.run('ParalyzeEffect_', 4)
                else:
                    b.set('wEnemyMoveEffect', effect)
                    b.run('FreezeBurnParalyzeEffect', 4)
                self.assertEqual(b.get('hWhoseTurn'), 1)
                self.assertEqual(b.hp('wBattleMon' + stat), 7)
                b.set('hWhoseTurn', 0)
                b.set('wPlayerMoveEffect', 11)  # Defense +1
                b.run('StatModifierUpEffect', 4)
                self.assertEqual(b.hp('wBattleMonDefense'), 135)
                self.assertEqual(b.hp('wBattleMon' + stat), 7)

    def test_rest_cures_penalties_only_on_success(self):
        b = self.b
        for turn, side, mon in ((0, 'wPlayer', 'wBattleMon'), (1, 'wEnemy', 'wEnemyMon')):
            for status, stat, divisor in ((16, 'Attack', 2), (64, 'Speed', 4)):
                self.prepare(turn)
                b.set(side + 'MoveNum', 0x9c)
                b.set(side + 'Mon' + stat + 'Mod', 9)  # +2
                b.set(mon + 'Status', status)
                b.game.register_file.A = turn
                b.run('RebuildBattleStats', 3)
                boosted = 160 if turn else 180
                b.set_hp(mon + 'HP', 100)
                b.run('HealEffect_', 4)
                self.assertEqual(b.get(mon + 'Status'), status)
                self.assertEqual(b.hp(mon + stat), boosted // divisor)
                b.set_hp(mon + 'HP', 40)
                b.run('HealEffect_', 4)
                self.assertEqual(b.get(mon + 'Status'), 2)
                self.assertEqual(b.hp(mon + 'HP'), 100)
                self.assertEqual(b.get(side + 'Mon' + stat + 'Mod'), 9)
                self.assertEqual(b.hp(mon + stat), boosted)
                self.assertEqual(b.get('hWhoseTurn'), turn)

    def test_trainer_cure_keeps_stages(self):
        b = self.b
        for status, stat in ((16, 'Attack'), (64, 'Speed'), (8, 'Attack')):
            self.prepare(0)
            b.set('wEnemyMon' + stat + 'Mod', 9)
            b.set('wEnemyMonStatus', status)
            b.set('wEnemyMon1Status', status)
            if status == 8:
                b.set('wEnemyBattleStatus3', 1)
                b.set('wEnemyToxicCounter', 6)
            b.game.register_file.A = 1
            b.run('RebuildBattleStats', 3)
            b.run('AICureStatus', 4)
            self.assertEqual(b.get('wEnemyMonStatus') | b.get('wEnemyMon1Status'), 0)
            self.assertEqual(b.get('wEnemyToxicCounter'), 0)
            self.assertEqual(b.hp('wEnemyMon' + stat), 160)
            self.assertEqual(b.hp('wBattleMon' + stat), 90)
            self.assertEqual(b.get('hWhoseTurn'), 0)

    def test_haze_keeps_user_status_and_player_badges(self):
        b = self.b
        for turn in (0, 1):
            self.prepare(turn)
            b.set('wBattleMonStatus', 16)
            b.set('wEnemyMonStatus', 64)
            b.set('wPlayerMonAttackMod', 9)
            b.set('wEnemyMonSpeedMod', 9)
            b.run('HazeEffect_', 5)
            self.assertEqual(b.get('wPlayerMonAttackMod'), 7)
            self.assertEqual(b.get('wEnemyMonSpeedMod'), 7)
            self.assertEqual(b.get('wBattleMonStatus'), 0 if turn else 16)
            self.assertEqual(b.get('wEnemyMonStatus'), 64 if turn else 0)
            self.assertEqual(b.hp('wBattleMonAttack'), 90 if turn else 45)
            self.assertEqual(b.hp('wBattleMonSpeed'), 90)
            self.assertEqual(b.hp('wEnemyMonSpeed'), 20 if turn else 80)
            self.assertEqual(b.get('hWhoseTurn'), turn)


class ExternalTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        b = cls.b = BattleRoutines(ROM)
        for label in ('PrintText', 'TextScriptEnd', 'DisplayTextID', 'PlayMoveAnimation',
                      'PlayCurrentMoveAnimation', 'PrintStatText', 'DrawHUDsAndHPBars',
                      'PrintItemUseTextAndRemoveItem', 'LoadScreenTilesFromBuffer1',
                      'GBFadeOutToWhite', 'GBFadeInFromWhite', 'UpdateSprites',
                      'LoadTownMap', 'DrawPlayerOrBirdSprite', 'PlaceString', 'CopyVideoDataDouble',
                      'EndOfBattle.musicDone'):
            b.patch(label, [0xc9])
        b.patch('DisplayTownMap.enterLoop', [0xe1, 0xf1, 0xc9])  # pop hl, pop af, ret
        b.patch('IsPlayerJustOutsideMap', [0x3e, 1, 0xa7, 0xc9])  # NZ, inside map
        b.patch('PlayBattleVictoryMusic', [0x3e, 1, 0xea, 0x00, 0xc8, 0xc9])

    @classmethod
    def tearDownClass(cls):
        cls.b.game.stop(save=False)

    def setUp(self):
        self.b.reset(0)

    def test_deposit_requires_another_conscious_mon(self):
        b = self.b
        for slot in range(6):
            b.set('wPartyCount', 6)
            b.set('wWhichPokemon', slot)
            for conscious in range(6):
                hp = f'wPartyMon{conscious+1}HP'
                b.set_hp(hp, 256 if conscious % 2 else 1)
                b.run('CanDepositMon')
                self.assertEqual(bool(b.game.register_file.F & 128), slot == conscious)
                b.set_hp(hp, 0)

    def test_oak_gift_retries_once(self):
        b = self.b
        bag = b.address('wNumBagItems')
        b.game.memory[bag:bag+42] = [20] + [v for i in range(5, 25) for v in (i, 1)] + [255]
        b.run('OaksLabOak1Text.give_poke_balls', 5)
        self.assertEqual(b.get('wNumBagItems'), 20)
        b.game.memory[bag:bag+2] = [0, 255]
        for _ in range(2):
            b.run('OaksLabOak1Text.give_poke_balls', 5)
            self.assertEqual(list(b.game.memory[bag:bag+4]), [1, 4, 5, 255])

    def test_species_count_cannot_skip_parcel(self):
        b = self.b
        b.patch('OaksLabOak1Text.check_got_parcel', [0x3e, 1, 0xc9])
        b.patch('OaksLabOak1Text.already_got_poke_balls', [0xaf, 0xc9])
        b.set('wPokedexOwned', 3)
        b.run('OaksLabOak1Text.checkProgress')
        self.assertEqual(b.game.register_file.A, 1)

    def test_town_map_starts_at_current_entry(self):
        b = self.b
        for location, index in ((12, 1), (0x53, 46), (255, 0)):
            b.set('wCurMap', location)
            b.run('DisplayTownMap', 3)
            self.assertEqual(b.get('wWhichTownMapLocation'), index)

    def test_turn_does_not_spend_repel(self):
        b = self.b
        b.set('wRepelRemainingSteps', 10)
        for flags, steps in ((4, 10), (0, 9)):
            b.set('wMiscFlags', flags)
            b.run('TryDoWildEncounter.notStandingOnDoorOrWarpTile')
            self.assertEqual(b.get('wRepelRemainingSteps'), steps)

    def test_gate_locks_the_adjacent_lane(self):
        b = self.b
        b.set('wXCoord', 4)
        b.set('wYCoord', 7)
        b.set('wBagItems', 255)
        b.run('Route16Gate1FDefaultScript')
        self.assertEqual(b.get('wJoyIgnore'), 0xf0)
        b.run('Route16Gate1FGuardScript')
        self.assertEqual(b.get('wSimulatedJoypadStatesEnd'), 0x10)

    def test_pickups_and_flag_coordinates(self):
        b = self.b
        for area, table, map_id, x, y, fn in (
                ('GAME_CORNER', 'HiddenCoinCoords', 0x87, 12, 16, 'HiddenCoins'),
                ('SAFARI_ZONE_GATE', 'HiddenItemCoords', 0x9c, 4, 1, 'HiddenItems')):
            bank, pos = b.game.symbol_lookup('HiddenEventsFor_' + area)
            entries = []
            while b.game.memory[bank, pos] != 255:
                entry = b.game.memory[bank, pos:pos+6]
                if entry[:2] == [y, x]:
                    entries.append(entry[4] + 256 * entry[5])
                pos += 6
            self.assertEqual(entries, [b.address(fn)])
            bank, pos = b.game.symbol_lookup(table)
            while b.game.memory[bank, pos] != 255:
                if b.game.memory[bank, pos:pos+3] == [map_id, y, x]:
                    break
                pos += 3
            else:
                self.fail(table)

    def test_pewter_guide_walks_out_of_view(self):
        b = self.b
        bank, pos = b.game.symbol_lookup('MovementData_PewterGymGuyExit')
        self.assertEqual(list(b.game.memory[bank, pos:pos+10]), [192]*4 + [0]*5 + [255])

    def test_star_grass_and_walking_frame(self):
        b = self.b
        b.set('hCurrentSpriteOffset', 16)
        b.set('wGrassTile', 0x20)
        start = b.address('wTileMap')
        b.game.memory[start+1] = 0x34
        b.game.memory[start+20] = 0x20
        for walking in (0, 1):
            b.set('wWalkCounter', walking)
            b.set('wSprite01StateData1AnimFrameCounter', walking)
            b.game.register_file.HL = start + 1
            b.run('CheckSpriteAvailability.spriteVisible')
            self.assertEqual(b.get('wSprite01StateData2GrassPriority'), 128)
            self.assertEqual(b.get('wSprite01StateData1ImageIndex'), walking)

    def test_refresh_only_after_cut(self):
        b = self.b
        b.patch('OverworldLoopLessDelay', [0xc9])
        b.patch('RedrawMapView', [0x21, 0x00, 0xc8, 0x34, 0xc9])  # count redraws
        b.set('wMapHasCutBlock', 1)
        for _ in range(2):
            b.run('CheckMapConnections.refreshCutBlocks')
            self.assertEqual(b.game.memory[0xc800], 1)
            self.assertEqual(b.get('wMapHasCutBlock'), 0)

    def test_blackout_cancels_pending_trainer(self):
        b = self.b
        b.set('wCurMapScript', 1)
        b.set('wMiscFlags', 1)
        b.run('ClearVariablesOnEnterMap')
        b.run('DisplayEnemyTrainerTextAndStartBattle')
        for label in ('wCurMapScript', 'wCurOpponent', 'wJoyIgnore'):
            self.assertEqual(b.get(label), 0)
        self.assertEqual(b.get('wMiscFlags') & 1, 0)

    def test_repeated_lab_exit_requests(self):
        b = self.b
        b.set('wYCoord', 6)
        for _ in range(256):
            b.run('OaksLabPlayerDontGoAwayScript')
            self.assertEqual(b.get('wSimulatedJoypadStatesIndex'), 1)
            self.assertEqual(b.get('wSimulatedJoypadStatesEnd'), 64)
            b.run('GetSimulatedInput')
            b.run('OaksLabPlayerForcedToWalkBackScript')
            self.assertEqual(b.get('wSimulatedJoypadStatesIndex'), 0)

    def test_heal_skips_bad_move_and_restores_next(self):
        b = self.b
        b.set('wPartyCount', 1)
        b.set('wPartySpecies', 0x54)
        b.game.memory[b.address('wPartySpecies') + 1] = 255
        b.set('wPartyMon1Species', 0x54)
        b.set_hp('wPartyMon1Moves', 0xa601)  # First invalid ID, then Pound.
        b.set_hp('wPartyMon1PP', 0x4740)  # One PP Up on both slots.
        b.run('HealParty', 10)
        self.assertEqual(b.hp('wNormalMaxPPList'), 35)  # Invalid move, then Pound.
        self.assertEqual(b.hp('wPartyMon1PP'), 0x4740 + 35 + 7)

    def test_tower_revives_follower_before_step(self):
        b = self.b
        b.set_hp('wPlayerName', 0x8050)
        b.set_hp('wPartyMon1OT', 0x8050)
        b.set('wPartyCount', 1)
        b.set('wPartySpecies', 0x54)
        b.game.memory[b.address('wPartySpecies') + 1] = 255
        b.set('wPartyMon1Species', 0x54)
        b.set_hp('wPartyMon1MaxHP', 25)
        b.set('wXCoord', 10)
        b.set('wYCoord', 8)
        b.run('PokemonTower5FDefaultScript.in_purified_zone', 10)
        self.assertTrue(b.get('wPikachuSpawnStateFlags') & 128)
        self.assertEqual(b.get('wSpritePikachuStateData2MapY'), 11)
        self.assertEqual(b.get('wSpritePikachuStateData2MapX'), 14)

    def test_capped_x_attack(self):
        b = self.b
        b.set_hp('wPlayerName', 0x8050)
        b.set_hp('wPartyMon1OT', 0x8050)
        b.set('wPartyCount', 1)
        b.set('wPartySpecies', 0x54)
        b.set('wPartyMon1Species', 0x54)
        b.set('wIsInBattle', 1)
        b.set('wCurItem', 0x41)
        b.set_hp('wBattleMonAttack', 12)
        b.set_hp('wPlayerMonUnmodifiedAttack', 12)
        for stage in (13, 7):
            b.set('wPlayerMonAttackMod', stage)
            b.run('ItemUseXStat', 10)
            self.assertEqual(b.get('wPikachuHappiness') > 0, stage == 7)

    def test_sleep_counts_down_after_trapping(self):
        b = self.b
        for side, mon in (('Player', 'wBattleMon'), ('Enemy', 'wEnemyMon')):
            b.set('w' + side + 'SelectedMove', 255)
            b.set(mon + 'Status', 2)
            for turns in (1, 0):
                b.run('Execute' + side + 'Move', 3)
                self.assertEqual(b.get(mon + 'Status'), turns)

    def test_resistance_and_immunity(self):
        b = self.b
        for attack, first, second, damage in ((20, 20, 21, 1), (0, 5, 8, 0), (0, 8, 5, 0)):
            b.set('wPlayerMoveType', attack)
            b.set_hp('wEnemyMonType', 256 * first + second)
            b.set('wDamageMultipliers', 10)
            b.set_hp('wDamage', 3)
            b.run('AdjustDamageForMoveType')
            self.assertEqual(b.hp('wDamage'), damage)
            self.assertEqual(b.get('wMoveMissed'), int(damage == 0))

    def test_fainted_attacker_skips_residual_damage(self):
        b = self.b
        for side, mon in enumerate(('wBattleMon', 'wEnemyMon')):
            b.set('hWhoseTurn', side)
            b.set(mon + 'Status', 8)
            b.set('wAnimationType', 9)
            b.run('HandlePoisonBurnLeechSeed')
            self.assertTrue(b.game.register_file.F & 128)
            self.assertEqual(b.get('wAnimationType'), 9)

    def test_level_boundaries(self):
        b = self.b
        b.set('wMonHGrowthRate', 3)  # Medium Slow
        for level, expected in ((1, 0), (2, 9)):
            b.game.register_file.D = level
            b.run('CalcExperience')
            start = b.address('hExperience')
            self.assertEqual(list(b.game.memory[start:start+3]), [0, 0, expected])
        b.set('wLoadedMonSpecies', 0x54)
        start = b.address('wLoadedMonExp')
        b.game.memory[start:start+3] = [255]*3
        b.run('CalcLevelFromExperience', 100)
        self.assertEqual(b.game.register_file.D, 100)
        b.game.register_file.HL = b.address('wPartyMon1')
        b.set('wPartyMon1Level', 255)
        b.patch('GBPalWhiteOut', [0xc9])
        b.run('ItemUseMedicine.useRareCandy')
        self.assertEqual(b.get('wPartyMon1Level'), 255)

    def test_no_damage_no_rage_boost(self):
        b = self.b
        b.set('wEnemyBattleStatus2', 64)
        b.set('wEnemyMonAttackMod', 7)
        b.set('wPlayerMoveEffect', 0x56)  # Disable
        b.run('HandleBuildingRage')
        self.assertEqual(b.get('wEnemyMonAttackMod'), 7)
        b.set_hp('wDamage', 5)
        b.set('wPlayerMoveEffect', 0)
        b.run('HandleBuildingRage', 5)
        self.assertEqual(b.get('wEnemyMonAttackMod'), 8)

    def test_champion_theme_only_after_evolution(self):
        b = self.b
        for trainer, evolved in ((43, 0), (42, 1), (43, 1)):
            b.set('wTrainerClass', trainer)
            b.set('wEvolutionOccurred', evolved)
            b.run('EndOfBattle.resumeVictory')
            self.assertEqual(b.game.memory[0xc800], int(trainer == 43 and evolved))


class RomHackTests(unittest.TestCase):
    def setUp(self):
        self.b = BattleRoutines(ROM)
        self.addCleanup(self.b.game.stop, save=False)
        self.b.reset(0)

    def test_critical_threshold_and_roll_count(self):
        b = self.b
        b.patch('GetMonHeader', [0xc9])
        b.patch('BattleRandom', [0xf0, b.address('hRandomAdd') & 255, 0xc9])
        rolls = []
        b.game.hook_register(*b.game.symbol_lookup('BattleRandom'), rolls.append, 1)
        b.set('wPlayerMovePower', 40)
        for move, pumped, multiplier in ((1, 0, 1), (1, 4, 4), (163, 0, 4), (163, 4, 16)):
            b.set('wPlayerMoveNum', move)  # Pound or Slash
            b.set('wPlayerBattleStatus2', pumped)
            for speed in (0, 31, 32, 63, 64, 127, 128, 255):
                b.set('wMonHBaseSpeed', speed)
                threshold = speed // 2 * multiplier
                for roll in (max(0, min(255, threshold - 1)), min(255, threshold)):
                    rolls.clear()
                    # CriticalHitTest rotates the input left three times.
                    b.set('hRandomAdd', (roll >> 3) | ((roll & 7) << 5))
                    b.run('CriticalHitTest')
                    self.assertEqual(b.get('wCriticalHitOrOHKO'), roll < threshold)
                    self.assertEqual(len(rolls), int(threshold < 256))

    def test_used_move_text(self):
        b = self.b
        for label in ('DisplayTextBoxID', 'UpdateSprites', 'Delay3', 'DelayFrame',
                      'PrintLetterDelay', 'ManualTextScroll'):
            b.patch(label, [0xc9])
        mem = b.game.memory
        top = b.address('wTileMap') + 14 * 20 + 1
        bottom = top + 40
        for turn, side in enumerate(('Player', 'Enemy')):
            for disobedient in (0, 1):
                b.reset(turn)
                for label, letter in (('wBattleMonNick', 0x80), ('wEnemyMonNick', 0x81),
                                      ('wStringBuffer', 0x82)):
                    b.set(label, letter)
                    mem[b.address(label) + 1] = 0x50
                b.set('w' + side + 'MoveNum', 1)
                b.set('wMonIsDisobedient', disobedient)
                b.run('DisplayUsedMoveText', frames=2)
                self.assertEqual(b.get('w' + side + 'UsedMove'), 1)
                used = bytes.fromhex('b4 b2 a4 a3 7f')  # "used "
                if disobedient:
                    self.assertEqual(bytes(mem[top:top + 13]), used + bytes.fromhex('a8 ad b2 b3 a4 a0 a3 f4'))
                    self.assertEqual(bytes(mem[bottom:bottom + 2]), b'\x82\xe7')  # C!
                else:
                    self.assertEqual(mem[top + 6 * turn], 0x80 + turn)
                    self.assertEqual(bytes(mem[bottom:bottom + 7]), used + b'\x82\xe7')

    def test_blackout_halves_money(self):
        b = self.b
        start = b.address('wPlayerMoney')
        for money in (0, 1, 2, 99, 100, 999999):
            b.game.memory[start:start + 3] = bytes.fromhex(f'{money:06d}')
            b.run('ResetStatusAndHalveMoneyOnBlackout', frames=2)
            self.assertEqual(bytes(b.game.memory[start:start + 3]), bytes.fromhex(f'{money // 2:06d}'))

    def test_red_bar_during_trainer_rewards(self):
        b = self.b
        for label in ('SlideDownFaintedMonPic', 'PrintText', 'WaitForSoundToFinish', 'PlaySound',
                      'PrintEmptyString', 'PrintStatsBox', 'WaitForTextScrollButtonPress',
                      'DrawEnemyPokeballs', 'EnemySendOut', 'MainInBattleLoop', 'PlayBattleVictoryMusic',
                      'ScrollTrainerPicAfterBattle', 'PrintEndBattleText', 'RunPaletteCommand'):
            b.patch(label, [0xc9])
        channel = b.address('wChannelSoundIDs') + 4
        cues = {b.address(name): name for name in ('GrewLevelText', 'LearnedMove1Text')}
        states = []

        def record(label):
            if label == 'PrintText':
                label = cues.get(b.game.register_file.HL)
            if label:
                states.append((label, b.get('wLowHealthAlarm'), b.game.memory[channel]))

        for label in ('PrintText', 'PlayBattleVictoryMusic', 'EnemySendOut'):
            b.game.hook_register(*b.game.symbol_lookup(label), record, label)
        for enemies, hp, alarm in ((2, 1, 128), (2, 7, 0), (1, 1, 0)):
            b.reset(0)
            states.clear()
            # Vaporeon learns Sand Attack at level 8. Going from 7 to 9 HP clears red.
            for name in ('wPartySpecies', 'wPartyMon1Species', 'wBattleMonSpecies'):
                b.set(name, 0x69)
            b.set('wBattleMonNick', 0x50)
            b.set('wPartyMon1Nick', 0x50)
            b.set('wPartyCount', 1)
            b.set('wPartyMon1Level', 7)
            b.set_hp('wPartyMon1MaxHP', 36)
            b.set_hp('wBattleMonHP', hp)
            exp = b.address('wPartyMon1Exp')
            b.game.memory[exp:exp + 3] = [0, 1, 87]
            b.set('wPartyGainExpFlags', 1)
            b.set('wIsInBattle', 2)
            b.set('wEnemyPartyCount', enemies)
            b.set_hp('wEnemyMon2HP', 10)
            b.set('wEnemyMonLevel', 7)
            b.set('wEnemyMonBaseExp', 120)
            b.set('wLowHealthAlarm', 0x94)
            b.game.memory[channel] = 134
            b.run('HandleEnemyMonFainted', 20)
            last = 'PlayBattleVictoryMusic' if enemies == 1 else 'EnemySendOut'
            self.assertEqual(states, [('GrewLevelText', 0, 0), ('LearnedMove1Text', 0, 0), (last, 0, 0)])
            self.assertEqual(b.get('wLowHealthAlarm'), alarm)
            self.assertEqual(b.get('wLowHealthAlarmDisabled'), int(enemies == 1))

    def test_leech_seed_only_transfers_hp_lost(self):
        b = self.b
        for label in ('PrintText', 'PlayMoveAnimation', 'DrawHUDsAndHPBars', 'UpdateHPBar2'):
            b.patch(label, [0xc9])
        for turn, side, target, user in ((0, 'Player', 'Battle', 'Enemy'), (1, 'Enemy', 'Enemy', 'Battle')):
            for hp, start in ((1, 255), (10, 200), (11, 200), (9, 298)):
                b.reset(turn)
                b.set('w' + side + 'BattleStatus2', 128)
                b.set_hp('w' + target + 'MonMaxHP', 160)  # Ten HP per tick.
                b.set_hp('w' + target + 'MonHP', hp)
                b.set_hp('w' + user + 'MonMaxHP', 300)
                b.set_hp('w' + user + 'MonHP', start)
                b.run('HandlePoisonBurnLeechSeed')
                self.assertEqual(b.hp('w' + target + 'MonHP'), max(0, hp - 10))
                self.assertEqual(b.hp('w' + user + 'MonHP'), min(300, start + min(10, hp)))
                self.assertEqual(b.get('hWhoseTurn'), turn)

    def test_scripted_pikachu_step_frames(self):
        b = self.b
        reg = b.game.register_file
        for direction, suffix in ((8, 'Facing'), (4, 'PreviousImageIdxDirection')):
            for period in (1, 3):
                b.reset(0)
                b.set('wSpritePlayerStateData2ImageBaseOffset', 2)
                b.set('wSpritePlayerStateData1FacingDirection', 8)
                b.set('wSpritePlayerStateData1ImageIndex', 4)
                b.set('wCurPikaMovementParam2', period - 1)
                for tick in range(1, 16 * period + 1):
                    # Scripted movement temporarily swaps the player and follower.
                    reg.B, reg.C = divmod(b.address('wSpritePlayerStateData1'), 256)
                    b.run('PikaMovementFunc2_UpdateSpriteImageIdxWith' + suffix)
                    frame, subframe = divmod(tick // period, 4)
                    self.assertEqual(b.get('wPikachuStepSubtimer'), tick % period)
                    self.assertEqual(b.get('wSpritePlayerStateData1IntraAnimFrameCounter'), subframe)
                    self.assertEqual(b.get('wSpritePlayerStateData1AnimFrameCounter'), frame % 4)
                    self.assertEqual(b.get('wCurPikaMovementSpriteImageIdx'), 16 | direction | (frame % 4))

    def test_fan_club_steps_continue_the_walk_cycle(self):
        b = self.b
        b.patch('DelayFrame', [0xc9])
        b.set('wSpritePikachuStateData1XPixels', 32)
        b.set('wSpritePikachuStateData1YPixels', 80)
        b.set('wSpritePikachuStateData2ImageBaseOffset', 2)
        frames = []
        b.game.hook_register(*b.game.symbol_lookup('GetCoordsForPikachuShadow'),
                             lambda _: frames.append(b.get('wCurPikaMovementSpriteImageIdx')), None)
        reg = b.game.register_file
        reg.B, reg.HL = b.game.symbol_lookup('PokemonFanClubPikachuMovementData')
        b.run('ApplyPikachuMovementData_', 10)
        # After sliding up, Pikachu takes three steps right and one up.
        self.assertEqual((b.get('wPikaSpriteX'), b.get('wPikaSpriteY')), (80, 48))
        self.assertEqual(frames[-32:], [(28 if i <= 24 else 20) | ((i // 4) % 4)
                                       for i in range(1, 33)])

    def test_forest_sign_destinations(self):
        b = self.b
        b.patch('PrintText', [0xc9])
        b.patch('TextScriptEnd', [0xc9])
        for sign in ('LeavingSign', 'TrainerTips1'):
            # Skip the text_asm command byte and run its handler.
            bank, addr = b.game.symbol_lookup('ViridianForest' + sign + 'Text')
            b.game.memory[bank, addr] = 0  # nop
            b.run('ViridianForest' + sign + 'Text')
            self.assertEqual(b.game.register_file.HL, b.address('ViridianForestPrint' + sign + 'Text.text'))

    def test_battle_badge_sounds(self):
        b = self.b
        for label in ('SaffronGymSabrinaText.ReceivedMarshBadgeText',
                      'CinnabarGymBlaineText.ReceivedVolcanoBadgeText'):
            bank, addr = b.game.symbol_lookup(label)
            # After text_far, select the level-up jingle in the victory music bank.
            self.assertEqual(b.game.memory[bank, addr + 4], 0x0b)

    def test_flute_checks_occupied_slots_and_active_battlers(self):
        b = self.b
        for label in ('LoadScreenTilesFromBuffer2', 'PrintText'):
            b.patch(label, [0xc9])
        for battle, count, enemy_count, sleeper in (
            (2, 1, 1, None), (1, 1, 6, 'wBattleMonStatus'), (1, 1, 1, 'wEnemyMonStatus'),
            (2, 1, 6, 'wEnemyMon6Status'), (2, 6, 1, 'wPartyMon6Status'),
            (2, 0, 0, None), (2, 7, 7, None),
        ):
            b.reset(0)
            b.set('wLowHealthAlarm', 128)  # Skip music.
            b.set('wIsInBattle', battle)
            b.set('wPartyCount', count)
            b.set('wEnemyPartyCount', enemy_count)
            b.set('wPartyMon1Status', 8)  # Poison
            if count != 6:
                b.set('wPartyMon2Status', 3)
            if battle == 1 or enemy_count != 6:
                b.set('wEnemyMon2Status', 4)
            if sleeper:
                b.set(sleeper, 5)
            b.run('ItemUsePokeFlute.inBattle')
            self.assertEqual(b.get('wWereAnyMonsAsleep'), int(bool(sleeper)))
            self.assertEqual(b.get('wPartyMon1Status'), 8)
            if sleeper:
                self.assertEqual(b.get(sleeper), 0)
            if count != 6:
                self.assertEqual(b.get('wPartyMon2Status'), 3)
            if battle == 1 or enemy_count != 6:
                self.assertEqual(b.get('wEnemyMon2Status'), 4)

    def test_bench_direction_mismatch_stays_in_table(self):
        b = self.b
        bank, start = b.game.symbol_lookup('BenchGuyTextPointers')
        end = b.address('ViridianCityPokecenterBenchGuyText')
        b.patch('PrintPredefTextID', [0xc9])
        for row in range(start, end - 1, 3):
            area, facing, text_id = b.game.memory[bank, row:row + 3]
            b.set('wCurMap', area)
            for direction in (0, 4, 8, 12):
                b.set('wSpritePlayerStateData1FacingDirection', direction)
                b.run('PrintBenchGuyText')
                if direction == facing:
                    self.assertEqual(b.game.register_file.A, text_id)
                else:
                    self.assertEqual(b.game.register_file.HL, end)

    def test_predef_banks(self):
        b = self.b
        for label in ('JumpMoveEffect', '_LeaveMapAnim', 'EnterMapAnim'):
            b.set('wPredefID', (b.address(label + 'Predef') - b.address('PredefPointers')) // 3)
            b.run('GetPredefPointer')
            self.assertEqual((b.get('wPredefBank'), b.game.register_file.HL), b.game.symbol_lookup(label))

    def test_copyright_tile_count(self):
        b = self.b
        b.patch('CopyVideoData', [0xc9])
        b.patch('PlaceString', [0xc9])
        b.run('LoadCopyrightTiles')
        size = b.address('TextBoxGraphics') - b.address('NintendoCopyrightLogoGraphics')
        self.assertEqual(b.game.register_file.C * 16, size)

    def test_perfect_pitch_byte_boundary(self):
        b = self.b
        b.patch('Audio1_ApplyWavePatternAndFrequency', [0xc9])
        reg = b.game.register_file
        for enabled in (0, 1):
            for frequency in (0x1fe, 0x1ff, 0x200):
                b.set('wChannelFlags1', enabled)
                reg.C = 0
                reg.D, reg.E = divmod(frequency, 256)
                b.run('Audio1_note_pitch.skipPitchSlide')
                self.assertEqual(256 * reg.D + reg.E, frequency + enabled)

    def test_remove_mon_bounds_and_terminators(self):
        b = self.b
        for box, group, capacity in ((0, 'wParty', 6), (1, 'wBox', 20)):
            start = b.address(group + 'Species')
            for count, index in ((0, 0), (capacity, capacity), (capacity + 1, 0),
                                 (capacity, 1), (capacity, capacity - 1)):
                b.reset(0)
                b.set('wRemoveMonFromBox', box)
                b.set('wWhichPokemon', index)
                b.set(group + 'Count', count)
                # A missing list terminator must never shift the first mon's data.
                species = list(range(1, capacity + 1))
                b.game.memory[start:start + capacity + 2] = species + [99, 255]
                b.run('_RemovePokemon', 3)
                if index < count <= capacity:
                    species.pop(index)
                    species.append(255)
                    count -= 1
                    if index == capacity - 1:
                        self.assertEqual(b.get(f'{group}Mon{capacity}OT'), 0x50)
                self.assertEqual(b.get(group + 'Count'), count)
                self.assertEqual(list(b.game.memory[start:start + capacity + 1]), species + [99])

    def test_remove_mon_keeps_names_and_data_aligned(self):
        b = self.b
        for box, group in enumerate(('wParty', 'wBox')):
            for index in range(3):
                b.reset(0)
                b.set('wRemoveMonFromBox', box)
                b.set('wWhichPokemon', index)
                b.set(group + 'Count', 3)
                start = b.address(group + 'Species')
                b.game.memory[start:start + 4] = [1, 2, 3, 255]
                for slot in range(1, 4):
                    for field, offset in (('Species', 0), ('OT', 10), ('Nick', 20)):
                        b.set(f'{group}Mon{slot}{field}', offset + slot)
                b.run('_RemovePokemon', 3)
                remaining = [1, 2, 3]
                remaining.pop(index)
                self.assertEqual(list(b.game.memory[start:start + 3]), remaining + [255])
                for slot, species in enumerate(remaining, 1):
                    for field, offset in (('Species', 0), ('OT', 10), ('Nick', 20)):
                        self.assertEqual(b.get(f'{group}Mon{slot}{field}'), offset + species)

    def test_underground_path_dimensions(self):
        b = self.b
        bank, header = b.game.symbol_lookup('UndergroundPathNorthSouth_h')
        height, width = b.game.memory[bank, header + 1:header + 3]
        size = (Path(__file__).resolve().parents[1] / 'maps/UndergroundPathNorthSouth.blk').stat().st_size
        self.assertEqual((width, height * width), (4, size))

    def test_elevator_redraws_only_outside_view(self):
        b = self.b
        for label in ('StopAllMusic', 'PlayMusic', 'UpdateSprites', 'PlayDefaultMusic'):
            b.patch(label, [0xc9])
        # Execute the pending VRAM copy synchronously during each delay.
        redraw = b.address('RedrawRowOrColumn')
        b.patch('Delay3', [0xc3, redraw & 255, redraw >> 8])
        mem = b.game.memory
        tilemap = b.address('wTileMap')
        mem[tilemap:tilemap + 40] = [1] * 20 + [2] * 20
        for offset in (0, 0x40):
            b.set('wMapViewVRAMPointer', offset)
            mem[b.address('wMapViewVRAMPointer') + 1] = 0x98
            mem[0x9800:0x9c00] = [0] * 1024
            b.run('ShakeElevator', 5)
            rows = {n for n in range(32) if mem[0x9800 + 32 * n]}
            self.assertEqual(rows, {(offset // 32 + n) % 32 for n in (-2, -1, 18, 19)})

    def test_hideout_door_sound_once(self):
        b = self.b
        b.patch('RocketHideoutB1FDoorCallbackScript.set_door_block', [0xc9])
        b.patch('PlaySound', [0x21, 0x00, 0xc8, 0x34, 0xc9])  # Count calls at $c800.
        flags = b.address('wEventFlags') + 0x670 // 8
        for beaten, expected in ((False, 0), (True, 1), (True, 1)):
            if beaten:
                b.game.memory[flags] |= 1 << 5
            b.set('wCurrentMapScriptFlags', 1 << 5)
            b.run('RocketHideoutB1FDoorCallbackScript')
            self.assertEqual(b.game.memory[0xc800], expected)

    def test_mimic_clears_previous_message(self):
        b = self.b
        b.patch('SelectMenuItem.select', [0xc9])  # Stop before waiting for input.
        b.set('wMoveMenuType', 1)
        b.set('wEnemyMonMoves', 1)
        b.set('wNumMovesMinusOne', 0)
        start = b.address('wTileMap') + 16 * 20
        b.game.memory[start:start + 20] = [0x80] * 20
        b.run('MoveSelectionMenu', 5)
        self.assertEqual(list(b.game.memory[start:start + 20]), [0x80] + [0x7f] * 18 + [0x80])

    def test_empty_party_skips_healing(self):
        b = self.b
        b.set('wPartySpecies', 0xff)
        for routine, work in [('HealParty', 'RestoreBonusPP'),
                              ('AnimateHealingMachine', 'CopyVideoData')]:
            # Neither routine should begin processing party data.
            calls = []
            b.game.hook_register(*b.game.symbol_lookup(work), lambda _: calls.append(1), None)
            b.run(routine, 5)
            self.assertFalse(calls, routine)
        b.patch('PrintText', [0xc9])
        b.patch('UpdateSprites', [0xc9])
        b.run('DisplayPokemonCenterDialogue_')
        self.assertEqual(b.game.register_file.HL, b.address('PokemonCenterFarewellText'))

    def test_copycat_directions(self):
        b = self.b
        bank, addr = b.game.symbol_lookup('_CeladonMart4FSuperNerdText')
        saffron = bytes(0x80 + ord(c) - ord('A') for c in 'SAFFRON')
        self.assertIn(saffron, bytes(b.game.memory[bank, addr:addr + 48]))


class GlitchCityTests(unittest.TestCase):
    def setUp(self):
        b = self.b = BattleRoutines(ROM)
        self.addCleanup(b.game.stop, save=False)
        b.reset(0)

    def test_surf_landing_checks_map_objects_in_each_direction(self):
        b = self.b
        b.patch('PrintText', [0xc9])
        b.patch('PlayDefaultMusic', [0xc9])
        b.patch('GBPalWhiteOutWithDelay3', [0xc9])
        b.patch('LoadWalkingPlayerSpriteGraphics', [0xc9])
        for facing, (dx, dy) in enumerate(((0, 1), (0, -1), (-1, 0), (1, 0))):
            b.reset(0)
            b.set('wXCoord', 10)
            b.set('wYCoord', 10)
            b.set('wSpritePlayerStateData1FacingDirection', facing * 4)
            b.set('wWalkBikeSurfState', 2)
            b.set('wToggleableObjectList', 255)
            b.set('wSprite14StateData1PictureID', 1)
            b.set('wSprite14StateData1ImageIndex', 255)
            b.set('wSprite14StateData2MapX', 14 + dx)
            b.set('wSprite14StateData2MapY', 14 + dy)
            ptr = b.address('wTilesetCollisionPtr')
            tiles = b.address('Overworld_Coll')
            b.game.memory[ptr:ptr + 2] = [tiles & 255, tiles >> 8]
            b.run('ItemUseSurfboard', 3)
            self.assertEqual(b.get('wWalkBikeSurfState'), 2)
            self.assertEqual(b.get('wSimulatedJoypadStatesIndex'), 0)
            b.set('wSprite14StateData2MapX', 16)
            b.run('ItemUseSurfboard', 3)
            self.assertEqual(b.get('wWalkBikeSurfState'), 0)
            self.assertEqual(b.get('wSimulatedJoypadStatesIndex'), 1)

    def test_surf_menu_landing_on_route_12(self):
        # The Start menu covers the TM Pay Day pickup at (14, 35). Choose Surf
        # from (13, 35), then let the normal sprite and movement checks run.
        b = self.b
        mem = b.game.memory
        for label in ('PlayDefaultMusic', 'PrintText', 'LoadWalkingPlayerSpriteGraphics',
                      'GBPalWhiteOutWithDelay3', 'PlaySound', 'ReloadMapSpriteTilePatterns',
                      'LoadTextBoxTilePatterns', 'RunDefaultPaletteCommand', 'DelayFrame',
                      'LoadGBPal', 'LoadFontTilePatterns', 'CopyScreenTileBufferToVRAM',
                      'InitMapSprites', 'DisplayTextBoxID', 'GetPartyMonName', 'OverworldLoop',
                      'OverworldLoopLessDelay.moveAhead2', 'QueuePikachuFollowCommand'):
            b.patch(label, [0xc9])
        b.patch('HandleMenuInput', [0x3e, 1, 0xc9])  # press A
        b.patch('DisplayPartyMenu', [0xaf, 0xc9])  # select first mon

        def pointer(label, address):
            start = b.address(label)
            mem[start:start + 2] = [address & 255, address >> 8]

        bank, blocks = b.game.symbol_lookup('Route12_Blocks')
        for collected in (False, True):
            b.reset(0)
            for key, value in dict(
                wCurMap=0x17, wXCoord=13, wYCoord=35, wCurMapWidth=10,
                wYBlockCoord=1, wXBlockCoord=1, wPartyCount=1, wFieldMoves=3,
                wPlayerName=0x50, wWalkBikeSurfState=2, wUpdateSpritesEnabled=1,
                wSpritePlayerStateData1FacingDirection=12, wObtainedBadges=0x10,
                wSpritePlayerStateData1PictureID=1, wSpritePlayerStateData2ImageBaseOffset=1,
                wSpritePlayerStateData1YPixels=60, wSpritePlayerStateData1XPixels=64,
                wSprite09StateData1PictureID=0x47, wSprite09StateData2ImageBaseOffset=2,
                wSprite09StateData1YPixels=60, wSprite09StateData1XPixels=80,
                wSprite09StateData2MapY=39, wSprite09StateData2MapX=18,
                wSprite09StateData2MovementByte1=255, wSprite09StateData1MovementStatus=2,
                wSprite09StateData2MovementDelay=50, hTileAnimations=1,
            ).items():
                b.set(key, value)
            obj = b.address('wToggleableObjectList')
            mem[obj:obj + 3] = [9, 0, 255]
            b.set('wToggleableObjectFlags', int(collected))
            tileset, tiles = b.game.symbol_lookup('Overworld_Block')
            b.set('wTilesetBank', tileset)
            pointer('wTilesetBlocksPtr', tiles)
            pointer('wTilesetCollisionPtr', b.address('Overworld_Coll'))
            dest = b.address('wOverworldMap')
            pointer('wCurrentTileBlockMapViewPointer', dest + 4)
            for row in range(6):
                src = blocks + (15 + row) * 10
                mem[dest:dest + 10] = mem[bank, src:src + 10]
                dest += 16
            b.run('LoadCurrentMapView', 5)
            b.run('UpdateSprites', 3)
            self.assertEqual(b.get('wSprite09StateData1ImageIndex') == 255, collected)
            b.run('OverworldLoopLessDelay.displayDialogue', 20)
            self.assertEqual(b.get('wTilePlayerStandingOn'), 0x14)
            self.assertEqual(b.get('wTileInFrontOfPlayer'), 0x3c)
            self.assertEqual(b.get('wWalkBikeSurfState'), 0 if collected else 2)
            self.assertEqual(b.get('wSimulatedJoypadStatesIndex'), int(collected))
            b.run('AreInputsSimulated')
            if collected:
                self.assertEqual(b.get('hJoyHeld'), 16)
                b.run('OverworldLoopLessDelay.checkIfDownButtonIsPressed', 5)
            self.assertEqual(b.get('wWalkCounter'), 8 if collected else 0)

    def test_turn_finishes_before_pc_or_sprite_lookup(self):
        b = self.b
        for label in ('OverworldLoop', 'PrintPredefTextID', 'UpdateSprites'):
            b.patch(label, [0xc9])
        b.set('wCurMap', 0x29)  # Viridian Pokémon Center, directly below the PC.
        b.set('wXCoord', 13)
        b.set('wYCoord', 4)
        b.set('wSpritePlayerStateData1FacingDirection', 4)
        b.set('wPlayerMovingDirection', 2)  # Turning left.
        b.set('wMiscFlags', 4)
        b.set('hJoyHeld', 0x21)
        b.game.register_file.A = 1
        b.run('OverworldLoopLessDelay.startButtonNotPressed')
        self.assertEqual(b.get('wMiscFlags') & 4, 0)
        self.assertEqual(b.get('wPlayerLastStopDirection'), 2)
        self.assertEqual(b.get('wAutoTextBoxDrawingControl'), 0)
        # With no pending turn the same PC must still open.
        b.set('hJoyHeld', 1)
        b.game.register_file.A = 1
        b.run('OverworldLoopLessDelay.startButtonNotPressed')
        self.assertEqual(b.get('wAutoTextBoxDrawingControl'), 1)
        # Away from the PC, the old facing must not turn a nearby NPC either.
        b.set('wXCoord', 10)
        b.set('wMiscFlags', 4)
        b.set('wSprite01StateData1', 1)
        b.set('wSprite01StateData1XPixels', 64)
        b.set('wSprite01StateData1YPixels', 44)
        b.game.register_file.A = 1
        b.run('OverworldLoopLessDelay.startButtonNotPressed')
        self.assertEqual(b.get('wSprite01StateData1MovementStatus') & 128, 0)

    def test_first_map_frame_uses_reset_scroll(self):
        b = self.b
        mem = b.game.memory
        mem[0xff40] = 0  # LoadMapData has disabled the LCD.
        mem[0xff42], mem[0xff43] = 48, 160
        b.set('hSCY', 48)
        b.set('hSCX', 160)
        b.run('ResetMapVariables')
        self.assertEqual((b.get('hSCY'), b.get('hSCX')), (0, 0))
        self.assertEqual((mem[0xff42], mem[0xff43]), (0, 0))

    def test_escape_spins_use_standing_images(self):
        b = self.b
        for label in ('PlaySound', 'GBFadeOutToWhite', 'RestoreFacingDirectionAndYScreenPos'):
            b.patch(label, [0xc9])
        frames = []
        b.game.hook_register(*b.game.symbol_lookup('SpinPlayerSprite'),
                             lambda _: frames.append(b.game.memory[b.game.register_file.HL]), None)
        for sgb in (0, 1):
            for routine, y in (('_LeaveMapAnim.spinWhileMovingUp', 60),
                               ('PlayerSpinWhileMovingDown', 236)):
                frames.clear()
                b.set('wOnSGB', sgb)
                b.set('wSpritePlayerStateData1YPixels', y)
                b.run('InitFacingDirectionList')
                b.run(routine)
                self.assertEqual(frames, [0, 8, 4, 12, 0], (sgb, routine))

    def test_locked_gym_retreat(self):
        b = self.b
        b.patch('DisplayTextID', [0xc9])
        b.patch('Delay3', [0xc9])
        b.set('wBagItems', 255)
        for blocked in (False, True):
            b.set('wXCoord', 18)
            b.set('wYCoord', 4)
            b.run('CinnabarIslandDefaultScript')
            b.run('AreInputsSimulated')
            self.assertEqual(b.get('hJoyHeld'), 0x80)  # Down
            if blocked:
                b.run('CinnabarIslandPlayerMovingScript')
                b.run('AreInputsSimulated')
                self.assertEqual(b.get('hJoyHeld'), 0x20)  # Left
                b.set('wXCoord', 17)
            else:
                b.set('wYCoord', 5)
            b.run('CinnabarIslandPlayerMovingScript')
            b.run('AreInputsSimulated')
            self.assertEqual(b.get('wCinnabarIslandCurScript'), 0)
            self.assertEqual(b.get('wStatusFlags5') & 128, 0)
        b.set('wXCoord', 18)
        b.set('wYCoord', 4)
        bag = b.address('wNumBagItems')
        b.game.memory[bag:bag + 4] = [1, 0x2b, 1, 255]  # One Secret Key.
        b.run('CinnabarIslandDefaultScript')
        self.assertEqual(b.get('wSimulatedJoypadStatesIndex'), 0)


class LogoTests(unittest.TestCase):
    def test_last_letters_visible_throughout_star_crossing(self):
        for color in (False, True):
            game = PyBoy(str(ROM), window='null', sound_emulated=False, cgb=color, log_level='ERROR')
            self.addCleanup(game.stop, save=False)
            # The final A and K are clear of the star but used to drop out
            # when the Game Boy selected the first ten sprites on the line.
            frames = {}
            for _ in range(600):
                game.tick(1, True, False)
                y = game.memory[0xfe00]
                if game.memory[0xfe02] == 0xa0 and 80 <= y <= 112:
                    frames[y] = game.screen.ndarray[80:88, 104:120].tobytes()
                    if y == 112:
                        break
            self.assertEqual(sorted(frames), list(range(80, 113, 4)))
            self.assertGreater(len(set(frames[80][::4])), 1)
            self.assertEqual(len(set(frames.values())), 1)


class ArchiveTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        b = cls.b = BattleRoutines(ROM)
        for label in ('PrintText', 'TextScriptEnd', 'EnableAutoTextBoxDrawing',
                      'PrintPredefTextID', 'UpdateSpriteImage', 'PlaySound',
                      'LoadHoppingShadowOAM', 'DisplayListMenuIDLoop.storeChosenEntry',
                      'SetSpriteImageIndex', 'PlayDefaultMusic', 'DisplayTextID', 'MoveSprite'):
            b.patch(label, [0xc9])

    @classmethod
    def tearDownClass(cls):
        cls.b.game.stop(save=False)

    def setUp(self):
        self.b.reset(0)

    def test_tower_rival_coordinates(self):
        b = self.b
        bank, start = b.game.symbol_lookup('PokemonTower2FRivalEncounterEventCoords')
        self.assertEqual(list(b.game.memory[bank, start:start + 5]), [5, 15, 6, 14, 255])

    def test_binocular_text_bank(self):
        b = self.b
        reg = b.game.register_file
        bank, addr = b.game.symbol_lookup('RedsHouse1FPrintTVText.WrongSideText')
        expected = b.game.memory[bank, addr:addr + 5]
        for facing in (0, 4, 8, 12):
            b.set('wSpritePlayerStateData1FacingDirection', facing)
            reg.HL = b.address('Route12Gate2FLeftBinocularsText.Text')
            normal = reg.HL
            b.run('GateUpstairsScript_PrintIfFacingUp')
            if facing == 4:
                self.assertEqual(reg.HL, normal)
            else:
                self.assertEqual(b.game.memory[b.get('hLoadedROMBank'), reg.HL:reg.HL + 5], expected)
            self.assertEqual(b.get('wDoNotWaitForButtonPressAfterDisplayingText'), 0)

    def test_machine_selection_after_move_lookup(self):
        b = self.b
        start = b.address('wNameBuffer')
        for item, prefix in ((196, [0x87, 0x8c]), (201, [0x93, 0x8c])):  # HM01, TM01
            b.set('wNamedObjectIndex', 1)
            b.run('GetMoveName')
            b.set('wListMenuID', 3)
            b.set('wCurItem', item)
            b.run('DisplayListMenuIDLoop.skipGettingQuantity', 5)
            self.assertEqual(b.get('wNameListIndex'), item)
            self.assertEqual(b.get('wNameListType'), 4)
            self.assertEqual(list(b.game.memory[start:start + 5]), prefix + [0xf6, 0xf7, 0x50])

    def test_hidden_coin_awards(self):
        b = self.b
        for coins, x, y in ((10, 0, 8), (20, 3, 11), (40, 11, 7), (100, 15, 8)):
            b.reset(0)
            bag = b.address('wNumBagItems')
            b.game.memory[bag:bag + 4] = [1, 0x45, 1, 255]  # Coin Case
            b.set('wCurMap', 0x87)
            b.set('wHiddenEventFunctionArgument', 0x3b + coins)
            b.set('wHiddenEventX', x)
            b.set('wHiddenEventY', y)
            b.run('HiddenCoins', 3)
            self.assertEqual(b.hp('wPlayerCoins'), int(str(coins), 16))  # packed BCD

    def test_max_pp_restore(self):
        b = self.b
        b.set('wPPRestoreItem', 0x51)  # Max Ether, also used by Max Elixir
        for move in (0, 166, 255):
            b.set('wPartyMon1Moves', move)
            b.set('wPartyMon1PP', 7)
            b.run('ItemUsePPRestore.restorePP')
            self.assertTrue(b.game.register_file.F & 128)
            self.assertEqual(b.get('wMaxPP'), 0)
            self.assertEqual(b.get('wPartyMon1PP'), 7)
        b.set('wPartyMon1Moves', 1)  # Pound
        for boosts, maximum in enumerate((35, 42, 49, 56)):
            full = (boosts << 6) | maximum
            for deficit in (0, 1):
                b.set('wPartyMon1PP', full - deficit)
                b.run('ItemUsePPRestore.restorePP')
                self.assertEqual(bool(b.game.register_file.F & 128), deficit == 0)
                self.assertEqual(b.get('wPartyMon1PP'), full)

    def test_npc_delay(self):
        b = self.b
        b.set('hCurrentSpriteOffset', 16)
        b.set('wSprite01StateData2MovementByte1', 254)  # WALK
        for delay in (0, 1, 2, 127):
            b.set('wSprite01StateData1MovementStatus', 2)
            b.set('wSprite01StateData2MovementDelay', delay)
            b.run('UpdateSpriteMovementDelay')
            self.assertEqual(b.get('wSprite01StateData2MovementDelay'), max(0, delay - 1))
            self.assertEqual(b.get('wSprite01StateData1MovementStatus'), 1 if delay <= 1 else 2)

    def test_trainer_result_pointers(self):
        b = self.b
        b.set('wMiscFlags', 1)  # already seen by the trainer
        b.set_hp('wTrainerHeaderPtr', 0xc800)
        b.game.memory[0xc808:0xc80c] = [0x34, 0x12, 0x78, 0x56]
        b.game.register_file.D, b.game.register_file.E = 0x11, 0x22
        b.run('TalkToTrainer.trainerNotYetFought')
        self.assertEqual(b.hp('wEndBattleWinTextPointer'), 0x1234)
        self.assertEqual(b.hp('wEndBattleLoseTextPointer'), 0x5678)

    def test_pewter_guide_exit(self):
        b = self.b
        b.run('PewterCityYoungsterShowsPlayerGymScript')
        self.assertEqual(b.get('wSprite05StateData1XPixels'), 0x50)
        self.assertEqual(b.get('wSprite05StateData2MapX'), 16)

    def test_ledge_landing(self):
        b = self.b
        for facing, button, tile, dx, dy in ((0, 128, 0x37, 0, 1), (8, 32, 0x27, -1, 0),
                                             (12, 16, 0x0d, 1, 0)):
            for hidden, offset, allowed in ((False, 0, False), (True, 0, True), (False, 1, True)):
                b.reset(0)
                b.set('wXCoord', 6)
                b.set('wYCoord', 5)
                b.set('wSpritePlayerStateData1FacingDirection', facing)
                b.set('hJoyHeld', button)
                b.set('wNumSprites', 1)
                b.set('wSprite01StateData1PictureID', 1)
                b.set('wSprite01StateData1ImageIndex', 255 if hidden else 0)
                b.set('wSprite01StateData2MapX', 10 + 2 * dx + offset)
                b.set('wSprite01StateData2MapY', 9 + 2 * dy)
                at = b.address('wTileMap') + 20 * 9 + 8
                b.game.memory[at] = 0x2c
                b.game.memory[at + 2 * (20 * dy + dx)] = tile
                b.run('HandleLedges')
                self.assertEqual(b.get('wSimulatedJoypadStatesIndex'), 2 if allowed else 0)
                self.assertEqual(b.get('wSimulatedJoypadStatesEnd'), button if allowed else 0)
                self.assertEqual(bool(b.get('wMovementFlags') & 64), allowed)

        # A walker can start a step again once the jump ends.
        b.patch('CanWalkOntoTile', [0xa7, 0xc9])  # and a, ret (passable)
        b.set('hCurrentSpriteOffset', 16)
        b.set('wCurSpriteMovement2', 0xd3)  # RIGHT
        b.set('wSprite01StateData2MapX', 11)
        for jump_frame, x in ((8, 11), (0, 12)):
            b.set('wPlayerJumpingYScreenCoordsIndex', jump_frame)
            b.run('UpdateNPCSprite.randomMovement')
            self.assertEqual(b.get('wSprite01StateData2MapX'), x)


class CrystalTests(unittest.TestCase):
    def setUp(self):
        self.b = BattleRoutines(ROM)
        self.addCleanup(self.b.game.stop, save=False)
        self.b.reset(0)
        self.stub('PrintText')

    def stub(self, *labels):
        for label in labels:
            self.b.patch(label, [0xc9])

    def put(self, label, values):
        start = self.b.address(label)
        self.b.game.memory[start:start + len(values)] = values

    def test_acid_checks_substitute_before_defense_drop(self):
        b = self.b
        self.stub('DrawHUDsAndHPBars', 'AnimateSubstituteBreaking', 'PrintStatText',
                  'UpdateHPBar2', 'DisplayEffectiveness', 'PrintCriticalOHKOText')
        for turn, attacker, target, mon, entry in (
            (0, 'wPlayer', 'wEnemy', 'wEnemyMon', 'MirrorMoveCheck.moveDidNotMiss'),
            (1, 'wEnemy', 'wPlayer', 'wBattleMon', 'EnemyCheckIfMirrorMoveEffect.moveDidNotMiss'),
        ):
            for decoy, damage in ((0, 10), (10, 9), (10, 10), (10, 11)):
                with self.subTest(turn=turn, decoy=decoy, damage=damage):
                    b.reset(turn)
                    b.set('wLinkState', 4)  # Bypass the extra AI miss check on the forced roll.
                    b.set(attacker + 'MoveNum', 0x33)  # Acid
                    b.set(attacker + 'MovePower', 40)
                    b.set(attacker + 'MoveEffect', 0x45)
                    b.set(target + 'MoveEffect', 0x45)
                    b.set(target + 'BattleStatus2', SUBSTITUTE if decoy else 0)
                    b.set(target + 'SubstituteHP', decoy)
                    self.put(target + 'MonStatMods', [7] * 8)
                    b.set_hp(target + 'MonUnmodifiedDefense', 40)
                    b.set_hp(mon + 'Defense', 40)
                    b.set_hp(mon + 'HP', 40)
                    b.set_hp(mon + 'MaxHP', 40)
                    b.set_hp('wDamage', damage)
                    b.run(entry, 6)
                    self.assertEqual(b.get(target + 'MonDefenseMod'), 7 if decoy else 6)
                    self.assertEqual(b.get(target + 'SubstituteHP'), max(decoy - damage, 0))
                    self.assertEqual(b.hp(mon + 'HP'), 40 if decoy else 40 - damage)
                    self.assertEqual(b.get(target + 'MoveEffect'), 0x45)
            # Explosion, Pay Day, multi-hit, recoil, confusion and Hyper Beam (entry 100).
            for effect in (7, 0x10, 0x1d, 0x30, 0x4c, 0x50):
                b.reset(turn)
                b.set(attacker + 'MoveEffect', effect)
                b.set(target + 'BattleStatus2', SUBSTITUTE)
                b.set(target + 'SubstituteHP', 10)
                b.set_hp('wDamage', 10)
                b.run('AttackSubstitute', 3)
                self.assertEqual(b.get(attacker + 'MoveEffect'), effect)

    def test_trainer_medicine_cures_confusion(self):
        b = self.b
        self.stub('AIPlayRestoringSFX', 'DrawEnemyHUDAndHPBar', 'AIPrintItemUse_', 'UpdateHPBar2')
        for entry, item, status, confused in (
            ('BrockAI', 0x34, 0, True), ('BrockAI', 0x34, 16, True), ('BrockAI', 0x34, 16, False),
            ('BrockAI', 0, 0, False), ('AIUseFullRestore', 0x10, 64, True),
        ):
            with self.subTest(entry=entry, status=status, confused=confused):
                b.reset(1)
                b.set('wAICount', 2)
                b.set('wEnemyMonPartyPos', 1)
                b.set('wEnemyMon1Status', 8)
                b.set('wEnemyMon2Status', status)
                b.set('wEnemyMonStatus', status)
                self.put('wEnemyMonStatMods', [7] * 8)
                b.set('wEnemyBattleStatus1', 0x88 if confused else 8)
                b.set('wEnemyConfusedCounter', 3 if confused else 0)
                b.set_hp('wEnemyMonHP', 20)
                b.set_hp('wEnemyMonMaxHP', 40)
                b.run(entry, 5)
                self.assertEqual(b.get('wAIItem'), item)
                self.assertEqual(b.get('wAICount'), 1 if item else 2)
                self.assertEqual(b.get('wEnemyMon1Status'), 8)
                self.assertEqual(b.get('wEnemyMon2Status') | b.get('wEnemyMonStatus'), 0)
                self.assertEqual(b.get('wEnemyBattleStatus1'), 8)
                self.assertEqual(b.get('wEnemyConfusedCounter'), 0)
                self.assertEqual(b.hp('wEnemyMonHP'), 40 if item == 0x10 else 20)

    def test_player_medicine_cures_only_active_confusion(self):
        b = self.b
        self.stub('PlaySoundWaitForCurrent', 'UpdateHPBar2', 'ClearScreen', 'RedrawPartyMenu',
                  'WaitForTextScrollButtonPress', 'GBPalWhiteOut', 'RunDefaultPaletteCommand',
                  'ReloadMapData', 'ModifyPikachuHappiness')
        # Select party slot 1 from bag slot 0, clearing carry to confirm the choice.
        slot = b.address('wWhichPokemon')
        b.patch('DisplayPartyMenu', [0xaf, 0x3c, 0xea, slot & 255, slot >> 8, 0xc9])
        full_heal, full_restore, antidote = 0x34, 0x10, 0x0b
        for item in (full_heal, full_restore, antidote):
            for battle, active, confused, status, hp in (
                (2, 1, True, 0, 40), (1, 1, True, 0, 20), (1, 1, True, 8, 40), (1, 1, True, 8, 20),
                (1, 1, False, 0, 40), (1, 0, True, 0, 40), (1, 0, True, 8, 20),
                (0, 1, True, 0, 40), (0, 1, True, 8, 40),
            ):
                with self.subTest(item=item, battle=battle, active=active, confused=confused, status=status, hp=hp):
                    b.reset(0)
                    b.set('wIsInBattle', battle)
                    b.set('wPartyCount', 2)
                    b.set('wPlayerMonNumber', active)
                    b.set('wCurItem', item)
                    self.put('wNumBagItems', [1, item, 2, 255])
                    b.set('wActionResultOrTookBattleTurn', 1)
                    b.set_hp('wPartyMon2HP', hp)
                    b.set_hp('wPartyMon2MaxHP', 40)
                    b.set('wPartyMon2Status', status)
                    b.set('wBattleMonStatus', status if active else 16)
                    self.put('wPlayerMonStatMods', [7] * 8)
                    b.set('wPlayerBattleStatus1', 0x88 if confused else 8)
                    b.set('wPlayerConfusedCounter', 3 if confused else 0)
                    b.run('ItemUseMedicine', 8)
                    cure = confused and battle and active and item != antidote
                    used = bool(cure or status or (item == full_restore and hp < 40))
                    self.assertEqual(b.get('wActionResultOrTookBattleTurn'), int(used))
                    self.assertEqual(b.game.memory[b.address('wBagItems') + 1], 2 - used)
                    self.assertEqual(b.get('wPartyMon2Status'), 0)
                    self.assertEqual(b.get('wBattleMonStatus'), 0 if active else 16)
                    self.assertEqual(b.hp('wPartyMon2HP'), 40 if item == full_restore else hp)
                    self.assertEqual(b.get('wPlayerBattleStatus1'), 0x88 if confused and not cure else 8)
                    self.assertEqual(b.get('wPlayerConfusedCounter'), 3 if confused and not cure else 0)

    def test_trainer_switch_restores_status_penalty_once(self):
        b = self.b
        self.stub('DrawEnemyHUDAndHPBar', 'SlideTrainerPicOffScreen', 'PrintEmptyString',
                  'SaveScreenTilesToBuffer1', 'ClearSprites', 'ClearScreenArea', 'RunPaletteCommand',
                  'GBPalNormal', 'LoadMonFrontSprite', 'AnimateSendingOutMon', 'PlayCry')
        for status, stat, reduced, normal in ((16, 'Attack', 15, 30), (64, 'Speed', 17, 70)):
            b.reset(0)
            b.set('wTrainerClass', 0x15)  # Juggler 1, Kadabra and Mr. Mime
            b.set('wTrainerNo', 1)
            b.set('wIsInBattle', 2)
            b.set('wEnemyMonPartyPos', 255)
            b.set('wFirstMonsNotOutYet', 1)
            b.run('ReadTrainer', 20)
            b.run('EnemySendOutFirstMon', 20)
            b.set('wEnemyMonStatus', status)
            b.run('RebuildEnemyBattleStats', 4)
            self.assertEqual(b.hp('wEnemyMon' + stat), reduced)
            for slot in (1, 0):
                b.game.register_file.A = 0  # force the AI switch
                b.run('JugglerAI', 20)
                self.assertEqual(b.get('wEnemyMonPartyPos'), slot)
            self.assertEqual(b.get('wEnemyMonStatus'), status)
            self.assertEqual(b.hp('wEnemyMonUnmodified' + stat), normal)
            self.assertEqual(b.hp('wEnemyMon' + stat), reduced)
            b.run('AICureStatus', 4)
            self.assertEqual(b.hp('wEnemyMon' + stat), normal)

    def test_international_starter_ot(self):
        b = self.b
        name = [128, 129, 130, 131, 132, 133, 134, 80]
        b.set('wPartyCount', 1)
        b.set('wPartySpecies', 0x54)
        b.set_hp('wStarterPikachuDVs', 0x1234)
        for location in ('Party', 'Box'):
            mon = 'w' + location + 'Mon1'
            b.set(mon + 'Species', 0x54)
            b.set_hp(mon + 'DVs', 0x1234)
            for recorded in (0, 1):
                b.set('wStarterPikachuRecorded', recorded)
                for player, ot, match in (
                    (name, name, True), (name, name[:5] + [135, 134, 80], False),
                    (name, name[:6] + [135, 80], False), (name[:5] + [80], name, False),
                    (name, name[:5] + [80], False), ([128, 80, 129], [128, 80, 130], True),
                    ([128] * 8, [128] * 8, False),
                ):
                    with self.subTest(location=location, recorded=recorded, ot=ot):
                        self.put('wPlayerName', player)
                        self.put(mon + 'OT', ot)
                        b.run('IsThis' + location + 'MonStarterPikachu')
                        self.assertEqual(bool(b.game.register_file.F & 16), match)

    def test_switch_message_thresholds(self):
        b = self.b
        for maximum in (0, 1, 2, 3, 4, 11, 100, 255, 256, 511, 700, 999, 65535):
            b.set_hp('wEnemyMonMaxHP', maximum)
            values = {0, 1, maximum, maximum // 2}
            for threshold in (1, 10, 30, 40, 70):
                boundary = (maximum * threshold + 99) // 100
                values.update((max(0, boundary - 1), boundary))
            for hp in sorted(values):
                with self.subTest(maximum=maximum, hp=hp):
                    b.set_hp('wEnemyMonHP', hp)
                    b.run('PrintSendOutMonMessage')
                    pct = hp * 100 // maximum if maximum else 0
                    send = ('GoText' if not hp or not maximum or pct >= 70 else
                            'DoItText' if pct >= 40 else 'GetmText' if pct >= 10 else 'EnemysWeakText')
                    self.assertEqual(b.game.register_file.HL, b.address(send))
                    if hp:
                        self.assertEqual(b.hp('wLastSwitchInEnemyMonHP'), hp)
                    b.set_hp('wLastSwitchInEnemyMonHP', maximum)
                    b.set_hp('wEnemyMonHP', max(0, maximum - hp))
                    b.set('hMultiplicand', 0xff)  # stale high byte from text processing
                    b.run('PlayerMon2Text.chooseMessage')
                    recall = ('GoodText' if pct >= 70 else 'OKExclamationText' if pct >= 30
                              else 'ComeBackText' if pct else 'EnoughText')
                    self.assertEqual(b.game.register_file.HL, b.address(recall))
        b.set_hp('wLastSwitchInEnemyMonHP', 10)
        b.set_hp('wEnemyMonHP', 11)
        b.run('PlayerMon2Text.chooseMessage')
        self.assertEqual(b.game.register_file.HL, b.address('EnoughText'))

    def test_trainer_transition_uses_lead(self):
        b = self.b
        b.set('wTrainerClass', 0x23)  # Misty
        b.set('wTrainerNo', 1)
        b.set_hp('wTrainerBaseMoney', 1)
        b.run('ReadTrainer', 20)
        self.assertEqual((b.get('wEnemyMon1Level'), b.get('wCurEnemyLevel')), (18, 21))
        prize = b.address('wAmountMoneyWon')
        self.assertEqual(b.game.memory[prize:prize + 3], [0, 0, 0x21])
        b.set('wPartyCount', 1)
        b.set_hp('wPartyMon1HP', 10)
        for level, trainer, stronger in ((17, 1, False), (15, 1, True), (17, 0, True)):
            b.set('wPartyMon1Level', level)
            b.game.register_file.C = trainer
            b.run('GetBattleTransitionID_CompareLevels')
            self.assertEqual(b.game.register_file.C, trainer | (stronger << 1))
            self.assertEqual(b.get('wBattleTransitionSpiralDirection'), int(not stronger))
            self.assertEqual(b.get('wCurEnemyLevel'), 21)

    def test_rods_check_cerulean_gym_swimmer(self):
        b = self.b
        self.stub('ItemUseReloadOverworldData', 'PlaySound', 'FishingAnim', 'CloseStartMenu',
                  'ItemMenuLoop', 'GetItemName', 'CopyToStringBuffer')
        b.patch('Random', [0xaf, 0xc9])
        b.set('wCurMap', 0x41)
        b.set('wCurMapTileset', 7)
        b.set('wXCoord', 9)
        b.set('wYCoord', 7)
        b.set('wSpritePlayerStateData1FacingDirection', 8)  # left
        b.set('wSprite03StateData1PictureID', 1)
        b.set('wSprite03StateData1ImageIndex', 255)  # menu covers swimmer
        b.set('wSprite03StateData2MapX', 8 + 4)
        b.set('wSprite03StateData2MapY', 7 + 4)
        b.set('wToggleableObjectList', 255)
        mem = b.game.memory
        bank, blocks = b.game.symbol_lookup('CeruleanGym_Blocks')
        block = mem[bank, blocks + 3 * 5 + 4]
        bank, tiles = b.game.symbol_lookup('Gym_Block')
        mem[b.address('wTileMap') + 9 * 20 + 6] = mem[bank, tiles + block * 16 + 12]
        b.run('_GetTileAndCoordsInFrontOfPlayer')
        self.assertEqual(b.get('wTileInFrontOfPlayer'), 0x14)
        for rod in (0x4c, 0x4d, 0x4e):
            b.set('wCurItem', rod)
            for x, surfing, success in ((8, 0, 0), (7, 0, 1), (7, 2, 0)):
                b.set('wSprite03StateData2MapX', x + 4)
                b.set('wWalkBikeSurfState', surfing)
                b.set('wCurOpponent', 0)
                b.run('StartMenu_Item.useOrTossItem', 5)
                self.assertEqual(b.get('wActionResultOrTookBattleTurn'), success)
                if not success:
                    self.assertEqual(b.get('wCurOpponent'), 0)

    def test_encounter_species(self):
        b = self.b
        bank, dex = b.game.symbol_lookup('PokedexOrder')
        valid = {i + 1 for i in range(190) if b.game.memory[bank, dex + i]}
        self.assertEqual(len(valid), 151)
        b.set('wGrassTile', 1)
        for tile, terrain in ((1, 'Grass'), (20, 'Water')):
            b.set('w' + terrain + 'Rate', 255)
            b.game.memory[b.address('wTileMap') + 9 * 20 + 8] = tile
            for species in range(256):
                self.put('w' + terrain + 'Mons', [5, species])
                for label in ('wEnemyMonSpecies2', 'wCurPartySpecies', 'wCurEnemyLevel'):
                    b.set(label, 42)
                b.run('TryDoWildEncounter.next')
                self.assertEqual(bool(b.game.register_file.F & 128), species in valid)
                self.assertEqual(b.get('wCurEnemyLevel'), 5 if species in valid else 42)
                for label in ('wEnemyMonSpecies2', 'wCurPartySpecies'):
                    self.assertEqual(b.get(label), species if species in valid else 42)

    def test_slot_payout_does_not_restart_active_reward(self):
        b = self.b
        self.stub('SlotMachine_PrintCreditCoins', 'SlotMachine_PrintPayoutCoins', 'UpdateCGBPal_OBP0')
        # Restore DelayFrames' call and run one audio update per simulated frame.
        bank, update = b.game.symbol_lookup('Audio1_UpdateMusic')
        switch = b.address('Bankswitch')
        b.patch('DelayFrames', [0xcd])
        b.patch('DelayFrame', [0xc5, 0x06, bank, 0x21, update & 255, update >> 8,
                               0xcd, switch & 255, switch >> 8, 0xc1, 0xc9])
        channel = b.address('wChannelSoundIDs') + 4
        previous, ticks = [], []
        b.game.hook_register(*b.game.symbol_lookup('PlaySound'),
                             lambda _: previous.append(b.game.memory[channel]), None)
        b.game.hook_register(*b.game.symbol_lookup('DelayFrame'), ticks.append, 1)
        for symbol, delay in ((6, 4), (8, 8)):
            b.reset(0)
            previous.clear()
            ticks.clear()
            b.set('wAudioROMBank', b.game.symbol_lookup('SFX_Slots_Reward')[0])
            b.set('wSlotMachineWinningSymbol', symbol)
            b.set_hp('wPayoutCoins', 12)
            b.run('SlotMachine_PayCoinsToPlayer', 30)
            self.assertEqual(b.hp('wPlayerCoins'), 0x12)  # BCD
            self.assertEqual(b.hp('wPayoutCoins'), 0)
            self.assertEqual(len(ticks), 12 * delay)
            self.assertGreater(len(previous), 1)
            self.assertEqual(set(previous), {0})


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('rom', type=Path)
    ROM = parser.parse_args().rom.resolve()
    unittest.main(argv=[__file__], verbosity=2)
