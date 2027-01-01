"""Exercise BUGFIX=1 inventory, save, link and dispatch guards in PyBoy."""

import argparse
from pathlib import Path
import unittest

from substitute import BattleRoutines


class IntegrityTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cpu = BattleRoutines(ROM)
        cls.mem = cls.cpu.game.memory
        cls.reg = cls.cpu.game.register_file
        for label in ('ClearScreen', 'LoadFontTilePatterns', 'LoadTextBoxTilePatterns',
                      'PrintText', 'DisplayListMenuIDLoop', 'ExitListMenu', 'UpdateSprites',
                      'PlaySoundWaitForCurrent', 'WaitForSoundToFinish', 'YesNoChoice'):
            cls.cpu.patch(label, [0xc9])
        # Select the requested box without opening the UI. Let the original
        # ChangeBox code perform the SRAM exchange and save.
        src = cls.cpu.address('wParentMenuItem')
        dst = cls.cpu.address('wCurrentMenuItem')
        cls.cpu.patch('DisplayChangeBoxMenu', [0xfa, src & 255, src >> 8,
                                                0xea, dst & 255, dst >> 8, 0xc9])
        cls.cpu.patch('HandleMenuInput', [0xaf, 0xc9])

    @classmethod
    def tearDownClass(cls):
        cls.cpu.game.stop(save=False)

    def setUp(self):
        self.cpu.reset(0)

    def put(self, label, data):
        addr = self.cpu.address(label)
        self.mem[addr:addr + len(data)] = data

    def read(self, label, length):
        addr = self.cpu.address(label)
        return list(self.mem[addr:addr + length])

    def carry(self):
        return bool(self.reg.F & 0x10)

    def inventory(self, label, data, item, quantity, index=None):
        self.put(label, data)
        self.cpu.set('wCurItem', item)
        self.cpu.set('wItemQuantity', quantity)
        self.reg.HL = self.cpu.address(label)
        if index is None:
            self.cpu.run('AddItemToInventory')
        else:
            self.cpu.set('wWhichPokemon', index)
            self.cpu.run('RemoveItemFromInventory')
        return self.read(label, len(data))

    def test_inventory_failure_is_atomic(self):
        for label, limit in [('wNumBagItems', 20), ('wNumBoxItems', 50)]:
            full = [limit] + [1, 99] * limit + [255]
            for data in ([limit + 1] + full[1:], [0, 0], [1, 255, 1, 255],
                         [1, 0, 1, 255], [1, 4, 1, 0], [1, 84, 1, 255],
                         [1, 4, 0, 255], [1, 4, 100, 255], full):
                with self.subTest(label=label, data=data[:4]):
                    self.assertEqual(self.inventory(label, data, 4, 1), data)
                    self.assertFalse(self.carry())
            data = [1, 4, 2, 255, 19, 20]
            for index, qty in [(0, 0), (0, 3), (1, 1), (128, 1), (255, 1)]:
                self.assertEqual(self.inventory(label, data, 4, qty, index), data)
            for item, qty in [(0, 1), (84, 1), (195, 1), (251, 1), (255, 1),
                              (4, 0), (4, 100), (4, 255)]:
                self.assertEqual(self.inventory(label, data, item, qty), data)
                self.assertFalse(self.carry())
        data = [0, 255, 19, 20]
        self.assertEqual(self.inventory('wBagItems', data, 4, 1), data)
        self.assertFalse(self.carry())

    def test_stack_split_remove_and_full_capacity(self):
        for label, limit in [('wNumBagItems', 20), ('wNumBoxItems', 50)]:
            for item in (1, 83, 196, 250):
                start = [1, item, 98, 255, 0, 0]
                split = [2, item, 99, item, 1, 255]
                self.assertEqual(self.inventory(label, start, item, 2), split)
                self.assertTrue(self.carry())
                self.assertEqual(self.inventory(label, split, item, 99, 0)[:4],
                                 [1, item, 1, 255])
            full = [limit] + [1, 1] * limit + [255, 77]
            self.assertEqual(self.inventory(label, full, 1, 98)[2], 99)
            self.assertTrue(self.carry())
            self.assertEqual(self.inventory(label, full, 1, 1, limit - 1)[-4:],
                             [255, 0, 255, 77])

    def test_swap_indices_and_menu_scroll(self):
        self.cpu.set('wListMenuID', 3)
        ptr = self.cpu.address('wNumBagItems')
        self.put('wListPointer', [ptr & 255, ptr >> 8])
        data = [2, 1, 1, 2, 2, 255]
        for first, cursor, scroll in [(3, 1, 0), (1, 2, 0), (1, 2, 255), (1, 1, 0)]:
            self.put('wNumBagItems', data)
            self.cpu.set('wCurrentMenuItem', cursor)
            self.cpu.set('wMenuItemToSwap', first)
            self.cpu.set('wListScrollOffset', scroll)
            self.cpu.run('HandleItemListSwapping')
            expected = [2, 2, 2, 1, 1, 255] if (first, cursor, scroll) == (1, 1, 0) else data
            self.assertEqual(self.read('wNumBagItems', 6), expected)
        self.cpu.set('wListScrollOffset', 255)
        self.cpu.run('DisplayListMenuID')
        self.assertTrue(self.carry())

    def fixture(self, party=1, box=1):
        for label in ('wPlayerName', 'wRivalName'):
            self.put(label, [128, 80])
        self.put('wNumBagItems', [1, 4, 99, 255])
        self.put('wNumBoxItems', [0, 255])
        self.put('wRandomSeed', [1, 2, 3, 4])
        for group, count in [('wParty', party), ('wBox', box)]:
            self.put(group + 'Count', [count] + [1] * count + [255])
            for i in range(1, count + 1):
                name = f'{group}Mon{i}'
                self.cpu.set(name + 'Species', 1)
                self.put(name + 'Moves', [1, 165, 0, 0])
                for suffix in ('Nick', 'OT'):
                    self.put(name + suffix, [128] * 10 + [80])

    def sram(self, bank=1):
        self.mem[0] = 10
        self.mem[0x4000] = bank

    def test_elevator_destination_survives_continue(self):
        b = self.cpu
        # Let the selection in wWhichPokemon stand in for menu input.
        bank, addr = b.game.symbol_lookup('DisplayListMenuID')
        self.addCleanup(b.patch, 'DisplayListMenuID', list(self.mem[bank, addr:addr + 2]))
        for name, map_id in [('CeladonMart', 0x7f), ('RocketHideout', 0xcb), ('SilphCo', 0xec)]:
            b.reset(0)
            self.fixture()
            b.set('wCurMap', map_id)
            table = name + 'ElevatorWarpMaps'
            bank, addr = b.game.symbol_lookup(table)
            floors = list(self.mem[bank, addr:b.address(table + '.End')])
            self.put('wWarpedFromWhichWarp', floors[:2])
            self.put('wElevatorWarpMaps', floors)
            b.set('wWhichPokemon', len(floors) // 2 - 1)
            doors = self.read('wWarpEntries', 8)
            b.patch('DisplayListMenuID', [0x37, 0xc9])  # Cancel.
            b.run('DisplayElevatorFloorMenu')
            self.assertEqual(self.read('wWarpedFromWhichWarp', 2), floors[:2], name)
            self.assertEqual(self.read('wWarpEntries', 8), doors, name)
            b.patch('DisplayListMenuID', [0xaf, 0xc9])  # Confirm.
            b.run('DisplayElevatorFloorMenu')
            b.set('wCurrentMapScriptFlags', 0)  # Ride finished.
            b.run('SaveGameData', 60)
            b.reset(0)
            b.run('TryLoadSaveFile', 40)
            self.assertEqual(b.get('wSaveFileStatus'), 2)
            b.set('wCurrentMapScriptFlags', 1 << 5)  # Continue sets BIT_CUR_MAP_LOADED_1.
            b.run(name + 'Elevator_Script')
            warps = self.read('wWarpEntries', 8)
            self.assertEqual(warps[2:4], floors[-2:], name)
            self.assertEqual(warps[6:8], floors[-2:], name)

    def test_poison_step_survives_continue_once(self):
        b = self.cpu
        for label in ('ChangeBGPalColor0_4Frames', 'PlaySound', 'IncrementDayCareMonExp',
                      'UpdatePikachuHappinessAndMood'):
            bank, addr = b.game.symbol_lookup(label)
            self.addCleanup(b.patch, label, [self.mem[bank, addr]])
            b.patch(label, [0xc9])
        self.fixture()
        b.set('wPartyMon1Status', 8)
        b.set_hp('wPartyMon1HP', 10)
        b.set('wUnusedPlayerDataByte', 0xff)  # Initial value in legacy saves.
        b.run('ClearVariablesOnEnterMap')
        self.assertEqual(b.get('wStepCounter'), 0)
        for step in range(1, 13):
            b.run('StepCountCheck')
            b.run('ApplyOutOfBattlePoisonDamage')
            self.assertEqual(b.hp('wPartyMon1HP'), 10 - step // 4)
            if step % 3 == 0:
                b.run('SaveGameData', 60)
                b.run('ClearVariablesOnEnterMap')  # An ordinary warp still resets it.
                self.assertEqual(b.get('wStepCounter'), 0)
                b.reset(0)
                b.run('TryLoadSaveFile', 40)
                self.assertEqual(b.get('wSaveFileStatus'), 2)
                b.run('ClearVariablesOnEnterMap')
                self.assertEqual(b.get('wStepCounter'), (-step) & 255)
        b.run('ClearVariablesOnEnterMap')
        self.assertEqual(b.get('wStepCounter'), 0)

    def test_save_paths_and_interruption(self):
        for count, size in [(0, 0), (6, 20)]:
            self.fixture(count, size)
            self.put('wStarterPikachuDVs', [0x12, 0x34, 1])
            self.cpu.set('wRepelRemainingSteps', 173)
            self.cpu.run('SaveGameData', 60)
            self.cpu.reset(0)
            self.cpu.run('TryLoadSaveFile', 40)
            self.assertEqual(self.cpu.get('wSaveFileStatus'), 2)
            self.assertEqual(self.cpu.get('wPartyCount'), count)
            self.assertEqual(self.cpu.get('wBoxCount'), size)
            self.assertEqual(self.read('wRandomSeed', 4), [1, 2, 3, 4])
            self.assertEqual(self.read('wStarterPikachuDVs', 3), [0x12, 0x34, 1])
            self.assertEqual(self.cpu.get('wRepelRemainingSteps'), 173)
        for writer in ('SaveMainData', 'SaveCurrentBoxData', 'SavePartyAndDexData'):
            self.cpu.run('BeginSave')
            self.cpu.run('LoadMainData', 20)
            self.assertTrue(self.carry())
            self.cpu.run(writer, 35)
            self.assertTrue(self.carry())  # A partial writer cannot finish an interrupted save.
            self.cpu.run('SaveGameData', 40)
            self.put('wRandomSeed', [4, 3, 2, 1])
            self.cpu.run(writer, 35)
            self.assertFalse(self.carry())
            self.sram()
            self.assertEqual(self.cpu.get('sSaveInProgress'), 0)
            self.assertEqual(self.read('sRandomSeed', 4), [4, 3, 2, 1])
            self.mem[0] = 0

    def test_trade_is_saved_before_animation(self):
        b = self.cpu
        self.fixture()
        b.run('SaveGameData', 50)
        b.patch('TradeCenter_Trade.beforeAnimation', [0xc9])
        b.patch('TradeCenter_Trade.saveFailed', [0xc9])
        b.set('wPartyMon1Species', 2)
        b.run('TradeCenter_Trade.saveTrade', 40)
        self.assertTrue(self.carry())  # species disagrees with the party list
        b.set('wPartySpecies', 2)
        b.run('TradeCenter_Trade.saveTrade', 40)
        self.assertFalse(self.carry())
        b.reset(0)
        b.run('LoadMainData', 35)
        self.assertFalse(self.carry())
        self.assertEqual(b.get('wPartyMon1Species'), 2)

    def test_invalid_save_with_matching_checksum_does_not_load(self):
        for field, value in [('wNumBagItems', 21), ('wNumBoxItems', 51),
                             ('wBagItems', 0), ('wBoxItems', 3), ('wCurrentBoxNum', 140),
                             ('wPartyCount', 7), ('wBoxCount', 21), ('wCurMap', 11),
                             ('wCurMap', 255), ('wNumSprites', 16), ('wNumberOfWarps', 33),
                             ('wNumSigns', 17), ('wPartyMon1Species', 2),
                             ('wPartyMon1Moves', 0), ('wBoxMon1Moves', 166),
                             ('wPartyMon1Nick', 1), ('wBoxMon1OT', 1)]:
            with self.subTest(field=field):
                self.fixture()
                if field.endswith(('Nick', 'OT')):
                    self.put(field, [value] * 11)
                else:
                    self.cpu.set(field, value)
                # Normal writers reject the invalid input. Use the internal copy
                # entry to construct a damaged snapshot with a matching checksum.
                self.cpu.run('SaveGameData', 30)
                self.assertTrue(self.carry())
                self.cpu.run('BeginSave')
                self.cpu.run('SaveGameData.write', 40)
                self.cpu.reset(0)
                self.cpu.set('wPlayerName', 42)
                self.cpu.run('LoadMainData', 20)
                self.assertTrue(self.carry())
                self.assertEqual(self.cpu.get('wPlayerName'), 42)
                self.assertEqual(self.read('wRandomSeed', 4), [0] * 4)

    def test_checksum_failure_and_zero_seed(self):
        self.fixture()
        self.put('wRandomSeed', [0] * 4)
        self.cpu.run('SaveGameData', 40)
        self.cpu.run('LoadMainData', 25)
        self.assertFalse(self.carry())
        self.assertEqual(self.read('wRandomSeed', 4), [0, 0, 0, 1])
        self.sram()
        self.cpu.set('sMainDataCheckSum', self.cpu.get('sMainDataCheckSum') ^ 1)
        self.mem[0] = 0
        self.cpu.set('wPlayerName', 42)
        self.cpu.run('LoadMainData', 30)
        self.assertTrue(self.carry())
        self.assertEqual(self.cpu.get('wPlayerName'), 42)

    def test_rejected_write_preserves_previous_save(self):
        self.fixture()
        self.cpu.run('SaveGameData', 40)
        self.cpu.set('wPartyCount', 7)
        self.cpu.set('wPlayerName', 99)
        for writer in ('SaveGameData', 'SavePartyAndDexData', 'SaveCurrentBoxData', 'SaveMainData'):
            self.cpu.run(writer, 35)
            self.assertTrue(self.carry())
        self.cpu.run('LoadMainData', 25)
        self.assertFalse(self.carry())
        self.assertEqual(self.cpu.get('wPlayerName'), 128)
        self.assertEqual(self.cpu.get('wPartyCount'), 1)

    def test_link_switch_slots(self):
        for count in (1, 6):
            self.cpu.set('wEnemyPartyCount', count)
            for action in range(16):
                self.reg.A = action
                self.cpu.run('CheckLinkSwitch')
                self.assertEqual(self.carry(), 4 <= action < 4 + count)

    def test_box_change_round_trip_and_rejection(self):
        self.fixture()
        for target, count in [(6, 0), (0, 1)]:
            self.cpu.set('wCurrentMenuItem', 0)  # Yes
            self.cpu.set('wParentMenuItem', target)
            self.cpu.run('ChangeBox', 100)
            self.assertEqual(self.cpu.get('wCurrentBoxNum'), 128 + target)
            self.assertEqual(self.cpu.get('wBoxCount'), count)
            self.cpu.run('LoadMainData', 25)
            self.assertFalse(self.carry())
            self.assertEqual(self.cpu.get('wBoxCount'), count)
        self.sram(3)
        self.cpu.set('sBox7', 2)
        self.mem[0] = 0
        self.cpu.set('wCurrentMenuItem', 0)
        self.cpu.set('wParentMenuItem', 6)
        self.cpu.run('ChangeBox', 100)
        self.assertEqual(self.cpu.get('wCurrentBoxNum'), 128)
        self.assertEqual(self.cpu.get('wBoxCount'), 1)
        self.cpu.run('LoadMainData', 25)
        self.assertFalse(self.carry())
        self.assertEqual(self.cpu.get('wBoxCount'), 1)

    def test_inactive_box_checksums(self):
        self.cpu.run('EmptyAllSRAMBoxes', 50)
        for index in (0, 5, 6, 11):
            self.cpu.set('wCurrentMenuItem', index)
            self.cpu.run('CheckIncomingBox', 3)
            self.assertFalse(self.carry())
            self.sram(2 + index // 6)
            self.cpu.set(f'sBox{index + 1}', 1)
            self.mem[0] = 0
            self.cpu.run('CheckIncomingBox', 3)
            self.assertTrue(self.carry())

    def test_decoded_link_party(self):
        self.fixture()
        party = self.read('wPartyCount', 404)
        packet = [253] * 6 + self.read('wPlayerName', 11) + party + [0] * 3
        for patch, invalid in [([255, 255], False), ([255, 12, 255], False),
                               ([255, 13, 255], True), ([0] * 200, True),
                               ([1, 255, 255], True)]:
            self.put('wSerialEnemyDataBlock', packet)
            self.put('wSerialEnemyMonsPatchList', patch)
            self.cpu.run('DecodeLinkParty', 3)
            self.assertEqual(self.carry(), invalid)
        self.put('wSerialEnemyDataBlock', [254] * 424)
        self.cpu.run('DecodeLinkParty', 3)
        self.assertTrue(self.carry())

    def test_valid_link_data_preserves_zero_random_byte(self):
        self.fixture()
        packet = [253] * 6 + self.read('wPlayerName', 11) + self.read('wPartyCount', 404)
        self.put('wSerialEnemyDataBlock', packet + [0] * 3)
        self.put('wSerialEnemyMonsPatchList', [255, 255])
        self.put('wSerialOtherGameboyRandomNumberListBlock', [253] * 7 + list(range(10)))
        self.cpu.run('DecodeLinkData', 3)
        self.assertFalse(self.carry())
        self.assertEqual(self.read('wLinkBattleRandomNumberList', 10), list(range(10)))
        self.assertEqual(self.read('wEnemyPartyCount', 404), self.read('wPartyCount', 404))

    def test_outgoing_patch_capacity_and_incoming_framing(self):
        self.fixture()
        for length in (188, 189):
            # Fill unused records with bytes requiring an escape.
            self.put('wPartyMon2Species', [254] * length)
            self.cpu.run('CheckOutgoingParty')
            self.assertEqual(self.carry(), length > 188)
        self.put('wSerialOtherGameboyRandomNumberListBlock', [253] * 17)
        self.cpu.run('DecodeLinkData')
        self.assertTrue(self.carry())

    def test_invalid_item_move_and_effect_dispatch(self):
        for item in (0, 84, 195, 251, 255):
            self.cpu.set('wCurItem', item)
            self.cpu.set('wActionResultOrTookBattleTurn', 1)
            self.cpu.run('UseItem_')
            self.assertEqual(self.cpu.get('wActionResultOrTookBattleTurn'), 0)
            self.cpu.run('IsKeyItem_')
            self.assertEqual(self.cpu.get('wIsKeyItem'), 1)
        for turn, side in enumerate(('wPlayer', 'wEnemy')):
            self.cpu.set('hWhoseTurn', turn)
            for move in (0, 1, 165, 166, 255):
                self.cpu.set(side + 'SelectedMove', move)
                self.cpu.run('GetCurrentMove', 3)
                self.assertEqual(self.cpu.get(side + 'MoveNum'), 1 if move == 1 else 165)
            for effect in (0, 9, 17, 128, 255):
                self.cpu.set(side + 'MoveEffect', effect)
                self.cpu.run('_JumpMoveEffect')

    def test_map_dialogue_uses_only_its_own_tables(self):
        for map_id, name in [(0x28, 'OaksLab'), (0x2a, 'ViridianMart')]:
            bank, primary = self.cpu.game.symbol_lookup(name + '_TextPointers')
            alternate = self.cpu.address(name + '_TextPointers2')
            self.cpu.set('wCurMap', map_id)
            self.cpu.set('hMapROMBank', bank)
            for ptr in (primary, alternate, 0x4000, 0xc000):
                self.put('wCurMapTextPtr', [ptr & 255, ptr >> 8])
                self.cpu.run('ResolveMapTextTable')
                self.assertEqual(self.reg.HL, alternate if ptr == alternate else primary)

    def test_bad_npc_script_releases_controls(self):
        for table, function in [(4, 0), (255, 0), (1, 5), (2, 2), (3, 255)]:
            self.cpu.set('wNPCMovementScriptPointerTableNum', table)
            self.cpu.set('wNPCMovementScriptFunctionNum', function)
            self.cpu.set('wNPCMovementScriptBank', 255)
            self.cpu.run('RunNPCMovementScript')
            self.assertEqual(self.cpu.get('wNPCMovementScriptPointerTableNum'), 0)
            self.assertEqual(self.cpu.get('wNPCMovementScriptFunctionNum'), 0)

    def test_script_bounds_and_ram_text(self):
        for label, count in [('CeladonCity_ScriptPointers', 1), ('Route17_TextPointers', 17),
                             ('OaksLab_TextPointers2', 9), ('ViridianMart_TextPointers', 5),
                             ('RedsHouse2F_TextPointers', 0)]:
            bank, addr = self.cpu.game.symbol_lookup(label)
            self.assertEqual(self.mem[bank, addr], count)
        self.cpu.set('wCeladonCityCurScript', 255)
        self.cpu.run('CeladonCity_Script')
        for command in (8, 24, 255):
            self.put('wStringBuffer', [command, 0x18, 0xfe])
            self.reg.HL = self.cpu.address('wStringBuffer')
            self.cpu.run('TextCommandProcessor')
            self.assertEqual(self.cpu.get('wLetterPrintingDelayFlags'), 0)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('rom', type=Path)
    ROM = parser.parse_args().rom.resolve()
    unittest.main(argv=[__file__], verbosity=2)
