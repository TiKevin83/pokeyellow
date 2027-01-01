"""Run the second audit regressions with python tests/review.py pokeyellow.gbc."""

import argparse
from pathlib import Path
import unittest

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


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('rom', type=Path)
    ROM = parser.parse_args().rom.resolve()
    unittest.main(argv=[__file__], verbosity=2)
