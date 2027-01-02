; Validators return carry on rejection. No WRAM scratch is shared with menus.

; CWE-129 Floor names occupy the gap between regular items and HMs.
ValidateItemUse:
	ld a, [wCurItem]
ValidateItemID:
	and a
	jr z, InvalidData
	cp NUM_ITEMS + 1
	jr c, .valid
	cp HM01
	ret c
	cp TM01 + NUM_TMS
	ccf
	ret
.valid
	and a
	ret

InvalidData:
	scf
	ret

; CWE-20 HL points to count, B is capacity. Check exactly count pairs,
; followed by a terminator in the next ID slot, even for a full inventory.
ValidateItemList:
	ld a, [hli]
	cp b
	jr z, .countOK
	jr nc, InvalidData
.countOK
	ld c, a
.loop
	ld a, c
	and a
	jr z, .end
	ld a, [hli]
	call ValidateItemID
	ret c
	ld a, [hli]
	dec a
	cp 99
	jr nc, InvalidData
	dec c
	jr .loop
.end
	ld a, [hl]
	cp $ff
	ret

ValidateBag:
	ld de, wNumBagItems
ValidateInventory:
	ld h, d
	ld l, e
	ld b, BAG_ITEM_CAPACITY
	ld a, d
	cp HIGH(wNumBagItems)
	jr nz, .pc
	ld a, e
	cp LOW(wNumBagItems)
	jr z, ValidateItemList
.pc
	ld b, PC_ITEM_CAPACITY
	ld a, d
	cp HIGH(wNumBoxItems)
	jr nz, InvalidData
	ld a, e
	cp LOW(wNumBoxItems)
	jr nz, InvalidData
	jr ValidateItemList

; CWE-20 Both additions and removals require quantities from 1 through 99.
ValidateAddition:
	call ValidateItemUse
	ret c
ValidateInventoryChange:
	ld a, [wItemQuantity]
	dec a
	cp 99
	jr nc, InvalidData
	jr ValidateInventory

ValidateTransfer:
	call ValidateRemoval
	ret c
	dec hl ; ID immediately before the quantity
	ld a, [wCurItem]
	cp [hl]
	ret z
	scf
	ret

; CWE-191 A removal must fit in the selected stack.
ValidateRemoval:
	call ValidateInventoryChange
	ret c
	ld h, d
	ld l, e
	ld a, [wWhichPokemon]
	cp [hl]
	jr nc, InvalidData
	add a
	ld c, a
	ld b, 0
	add hl, bc
	inc hl
	inc hl
	ld a, [wItemQuantity]
	ld b, a
	ld a, [hl]
	cp b
	ret

; CWE-129 Only writable item menus use bag/PC storage. The tutorial uses
; its own constant list in the battle bank. Cancel is a valid cursor position.
ValidateListMenu::
	ld a, [wListMenuID]
	cp ITEMLISTMENU
	jr nz, .skip
	ld a, [wBattleType]
	cp BATTLE_TYPE_OLD_MAN
	jr z, .tutorial
	cp BATTLE_TYPE_PIKACHU
	jr z, .tutorial
	call ValidateMenuCursor
	ret nc
.cancel
	xor a
	ld [wListScrollOffset], a
	ld [wCurrentMenuItem], a
	ld [wBagSavedMenuItem], a
	ld a, CANCELLED_MENU
	ld [wMenuExitMethod], a
	scf
	ret
.tutorial
	ld a, [wListPointer]
	cp LOW(SimulatedInputBattleItemList)
	jr nz, .cancel
	ld a, [wListPointer + 1]
	cp HIGH(SimulatedInputBattleItemList)
	jr nz, .cancel
	xor a
	ld [wCurrentMenuItem], a
	ld [wListScrollOffset], a
.skip
	and a
	ret

ValidateItemSwap:
	call ValidateMenuCursor
	ret c
	ld a, [wMenuItemToSwap] ; one-based, zero means no pending swap
	ld b, a
	ld a, [de]
	cp b
	ret

ValidateMenuCursor:
	ld hl, wListPointer
	ld a, [hli]
	ld d, [hl]
	ld e, a
	call ValidateInventory
	ret c
	ld a, [wCurrentMenuItem]
	cp 3
	jr nc, .invalid
	ld b, a
	ld a, [wListScrollOffset]
	add b
	ret c
	ld b, a
	ld a, [de]
	cp b
	ret
.invalid
	scf
	ret

; CWE-20 Verify the complete save before the first copy into WRAM. The marker
; and seed occupy the same bytes as in earlier Fort Knox saves.
ValidateSavedGame:
	ld a, [sSaveInProgress]
	cp 1
	jp z, InvalidData
	ld hl, sPlayerName
	ld de, sMainData
	call ValidateMainData
	ret c
	ld hl, sPartyData
	call ValidateParty
	ret c
	ld de, sCurBoxData
	jp ValidateBox

; CWE-20 Check the same invariants before overwriting an existing save.
ValidateLiveGame:
	ld hl, wPlayerName
	ld de, wMainDataStart
	call ValidateMainData
	ret c
	ld hl, wPartyCount
	call ValidateParty
	ret c
	ld de, wBoxCount
	jp ValidateBox

; HL = player name, DE = base of main data in SRAM or WRAM.
ValidateMainData:
	call ValidateName
	ret c
	ld hl, wRivalName - wMainDataStart
	add hl, de
	call ValidateName
	ret c
	ld hl, wCurMap - wMainDataStart
	add hl, de
	ld a, [hl]
	call ValidateMapID
	ret c
	ld hl, wNumberOfWarps - wMainDataStart
	add hl, de
	ld a, [hl]
	cp MAX_WARP_EVENTS + 1
	jp nc, InvalidData
	ld hl, wNumSigns - wMainDataStart
	add hl, de
	ld a, [hl]
	cp MAX_BG_EVENTS + 1
	jp nc, InvalidData
	ld hl, wNumSprites - wMainDataStart
	add hl, de
	ld a, [hl]
	cp NUM_SPRITESTATEDATA_STRUCTS
	jp nc, InvalidData
	ld hl, wCurrentBoxNum - wMainDataStart
	add hl, de
	ld a, [hl]
	and BOX_NUM_MASK
	cp NUM_BOXES
	jp nc, InvalidData
	ld hl, wNumBagItems - wMainDataStart
	add hl, de
	ld b, BAG_ITEM_CAPACITY
	call ValidateItemList
	ret c
	ld hl, wNumBoxItems - wMainDataStart
	add hl, de
	ld b, PC_ITEM_CAPACITY
	jp ValidateItemList

; CWE-129 Unused map slots have zero dimensions and no usable header.
ValidateCurrentMap::
	ld a, [wCurMap]
ValidateMapID:
	cp NUM_MAPS
	jp nc, InvalidData
	ld hl, .valid
	ld b, 0
	ld c, a
	add hl, bc
	ld a, [hl]
	and a
	jp z, InvalidData
	ret
.valid
	FOR i, NUM_MAPS
		db _VALID_MAP_{d:i}
	ENDR

; CWE-822 Most maps have exactly one ROM text table. Two scripts select
; an alternate table. Only honor that selection on the corresponding map.
ResolveMapTextTable::
	ld a, [wCurMap]
	ld hl, OaksLab_TextPointers2
	cp OAKS_LAB
	jr z, .alternate
	ld hl, ViridianMart_TextPointers2
	cp VIRIDIAN_MART
	jr nz, .primary
.alternate
	ld a, [wCurMapTextPtr]
	cp l
	jr nz, .primary
	ld a, [wCurMapTextPtr + 1]
	cp h
	ret z
.primary
	call GetMapHeaderPointer
	ld de, wCurMapTextPtr - wCurMapHeader
	add hl, de
	ldh a, [hMapROMBank]
	call GetFarByte
	ld e, a
	inc hl
	ldh a, [hMapROMBank]
	call GetFarByte
	ld h, a
	ld l, e
	ret

; CWE-20 Validate the decoded opponent before using any party slots.
ValidateLinkParty:
	ld hl, wLinkEnemyTrainerName
	call ValidateName
	ret c
	ld hl, wEnemyPartyCount
	ld a, [hl]
	and a
	jp z, InvalidData
ValidateParty:
	lb bc, PARTY_LENGTH, PARTYMON_STRUCT_LENGTH
	ld de, wPartyMonOT - wPartyCount
	call ValidateMonList
	ret c
	ld de, wPartyMonNicks - wPartyMonOT
	jr ValidateMonNames

ValidateBox:
	ld h, d
	ld l, e
	lb bc, MONS_PER_BOX, BOXMON_STRUCT_LENGTH
	ld de, wBoxMonOT - wBoxCount
	call ValidateMonList
	ret c
	ld de, wBoxMonNicks - wBoxMonOT

ValidateMonNames:
	ld a, b
	and a
	ret z
	push de
	push hl
	push bc
	call ValidateNames
	pop bc
	pop hl
	pop de
	ret c
	add hl, de
	jr ValidateNames

; CWE-129 B = capacity, C = stride, DE = OT offset. Only occupied slots
; need valid records. Empty lists are legal before the starter and in boxes.
; Return B = count and HL = first OT.
ValidateMonList:
	ld a, [hl]
	cp b
	jr z, .countOK
	jp nc, InvalidData
.countOK
	push hl
	add hl, de
	pop de
	push hl
	inc de
	ld h, d
	ld l, e
	push bc
	ld c, b
	ld b, 0
	add hl, bc
	inc hl
	pop bc
	ld b, a
	push bc
	call ValidateMonRecords
	pop bc
	pop hl
	ret

ValidateNames:
	push bc
	push hl
	call ValidateName
	pop hl
	pop bc
	ret c
	ld de, NAME_LENGTH
	add hl, de
	dec b
	jr nz, ValidateNames
	and a
	ret

; CWE-170 Require an in-field string terminator.
ValidateName:
	ld b, NAME_LENGTH
.loop
	ld a, [hli]
	cp '@'
	ret z
	dec b
	jr nz, .loop
	scf
	ret

; CWE-129 C is an internal species ID from a roster or a wild slot.
ValidateSpecies:
	ld a, c
	dec a
	cp NUM_POKEMON_INDEXES
	jp nc, InvalidData
	ld c, a
	ld b, 0
	ld hl, PokedexOrder
	add hl, bc
	ld a, BANK(PokedexOrder)
	call GetFarByte
	cp 1 ; unused species slots map to zero
	ret

ValidateMonRecords:
	ld a, b
	and a
	jr z, .end
	ld a, [de]
	cp [hl]
	jp nz, InvalidData
	push hl
	push bc
	ld c, a
	call ValidateSpecies
	pop bc
	pop hl
	ret c
	push hl
	push bc
	ld bc, MON_MOVES
	add hl, bc
	call ValidateMoves
	pop bc
	pop hl
	ret c
	inc de
	dec b
	jr z, .end
	push bc
	ld b, 0
	add hl, bc
	pop bc
	jr ValidateMonRecords
.end
	ld a, [de]
	cp $ff
	ret

; CWE-129 At least one move, followed by zero or more moves and zero padding.
ValidateMoves:
	ld b, NUM_MOVES
	ld c, NUM_ATTACKS + 1
	ld a, [hl]
	and a
	jp z, InvalidData
.loop
	ld a, [hli]
	cp c
	jp nc, InvalidData
	and a
	jr nz, .next
	ld c, 1
.next
	dec b
	jr nz, .loop
	and a
	ret

; CWE-787 Each escaped byte takes a slot, in addition to ten header bytes
; and the two part terminators. Check before patching the local party.
CheckOutgoingParty:
	ld hl, wPartyCount
	ld a, [hl]
	and a
	jp z, InvalidData
	call ValidateParty
	ret c
	ld hl, wPartyMons
	ld bc, wPartyMonOT - wPartyMons
	ld d, 200 - 10 - 2
.loop
	ld a, [hli]
	cp SERIAL_NO_DATA_BYTE
	jr nz, .next
	ld a, d
	and a
	jp z, InvalidData
	dec d
.next
	dec bc
	ld a, b
	or c
	jr nz, .loop
	ret

; CWE-125 The sender generates exactly ten bytes below $fd. Skip framing
; only within the seven-byte preamble. Zero is a valid random byte.
DecodeLinkData:
	ldh a, [hSerialConnectionStatus]
	cp USING_INTERNAL_CLOCK
	jr z, DecodeLinkParty
	ld hl, wSerialOtherGameboyRandomNumberListBlock
	ld de, wLinkBattleRandomNumberList
	ld b, SERIAL_RN_PREAMBLE_LENGTH + 1
	ld c, SERIAL_RNS_LENGTH
.random
	ld a, [hli]
	cp SERIAL_PREAMBLE_BYTE
	jr c, .store
	dec b
	jp z, InvalidData
	jr .random
.store
	ld [de], a
	inc de
	dec c
	jr nz, .random

; CWE-125 The transfer has six preamble bytes and three trailing bytes.
; After skipping three bytes, at most six more may be skipped in total.
DecodeLinkParty:
	ld hl, wSerialEnemyDataBlock + 3
	ld b, SERIAL_PREAMBLE_LENGTH + 1
.findName
	ld a, [hli]
	and a
	jr z, .skip
	cp SERIAL_PREAMBLE_BYTE
	jr z, .skip
	cp SERIAL_NO_DATA_BYTE
	jr nz, .found
.skip
	dec b
	jp z, InvalidData
	jr .findName
.found
	dec hl
	ld de, wLinkEnemyTrainerName
	ld c, NAME_LENGTH
	call .copy
	ret c
	ld de, wEnemyPartyCount
	ASSERT HIGH(wTrainerHeaderPtr - wEnemyPartyCount) == 1
	ld c, 0 ; first 256 bytes
	call .copy
	ret c
	ld c, LOW(wTrainerHeaderPtr - wEnemyPartyCount)
	call .copy
	ret c

; CWE-787 Each half uses one-based offsets relative to its own start.
	ld de, wSerialEnemyMonsPatchList
	ld hl, wEnemyMons
	ld b, 200
	ld c, SERIAL_PREAMBLE_BYTE - 1
.patch
	ld a, b
	and a
	jp z, InvalidData
	dec b
	ld a, [de]
	inc de
	and a
	jr z, .patch
	cp SERIAL_PREAMBLE_BYTE
	jr z, .patch
	cp SERIAL_NO_DATA_BYTE
	jr z, .patch
	cp SERIAL_PATCH_LIST_PART_TERMINATOR
	jr z, .nextPart
	dec a
	cp c
	jp nc, InvalidData
	push hl
	push bc
	ld c, a
	ld b, 0
	add hl, bc
	ld [hl], SERIAL_NO_DATA_BYTE
	pop bc
	pop hl
	jr .patch
.nextPart
	ld a, c
	cp SERIAL_PREAMBLE_BYTE - 1
	jp nz, ValidateLinkParty
	ld hl, wEnemyMons + (SERIAL_PREAMBLE_BYTE - 1)
	ld c, wEnemyMonOT - wEnemyMons - (SERIAL_PREAMBLE_BYTE - 1)
	jr .patch

.copy
	ld a, [hli]
	cp SERIAL_NO_DATA_BYTE
	jr nz, .store
	dec b
	jp z, InvalidData
	jr .copy
.store
	ld [de], a
	inc de
	dec c
	jr nz, .copy
	and a
	ret
