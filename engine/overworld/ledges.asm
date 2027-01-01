HandleLedges::
	ld a, [wMovementFlags]
	bit BIT_LEDGE_OR_FISHING, a
	ret nz
	ld a, [wCurMapTileset]
	and a ; OVERWORLD
	ret nz
	predef GetTileAndCoordsInFrontOfPlayer
	ld a, [wSpritePlayerStateData1FacingDirection]
	ld b, a
	lda_coord 8, 9
	ld c, a
	ld a, [wTileInFrontOfPlayer]
	ld d, a
	ld hl, LedgeTiles
.loop
	ld a, [hli]
	cp $ff
	ret z
	cp b
	jr nz, .nextLedgeTile1
	ld a, [hli]
	cp c
	jr nz, .nextLedgeTile2
	ld a, [hli]
	cp d
	jr nz, .nextLedgeTile3
	ld a, [hl]
	ld e, a
	jr .foundMatch
.nextLedgeTile1
	inc hl
.nextLedgeTile2
	inc hl
.nextLedgeTile3
	inc hl
	jr .loop
.foundMatch
	ldh a, [hJoyHeld]
	and e
	ret z
; CWE-754 Check the landing before scripted steps bypass normal collision checks.
IF DEF(_BUGFIX)
	call .checkLanding
	ret z
ENDC
	ld a, PAD_BUTTONS | PAD_CTRL_PAD
	ld [wJoyIgnore], a
	ld hl, wMovementFlags
	set BIT_LEDGE_OR_FISHING, [hl]
	call StartSimulatingJoypadStates
	ld a, e
	ld [wSimulatedJoypadStatesEnd], a
	ld [wSimulatedJoypadStatesEnd + 1], a
	ld a, $2
	ld [wSimulatedJoypadStatesIndex], a
	call LoadHoppingShadowOAM
	ld a, SFX_LEDGE
	call PlaySound
	ret

IF DEF(_BUGFIX)
; Z if occupied. Sprite map coordinates include a four-tile offset and
; already point to the destination of an NPC still animating a step.
.checkLanding
	lb bc, 4 + 2, 4
	cp PAD_DOWN
	jr z, .offset
	lb bc, 4, 4 - 2
	cp PAD_LEFT
	jr z, .offset
	ld c, 4 + 2
.offset
	ld a, [wYCoord]
	add b
	ld b, a
	ld a, [wXCoord]
	add c
	ld c, a
	ld hl, wSprite01StateData1PictureID
	ld d, NUM_SPRITESTATEDATA_STRUCTS - 1
.sprite
	push hl
	ld a, [hli]
	and a
	jr z, .next
	inc l
	ld a, [hli] ; image index
	inc a
	jr z, .next
	inc l
	inc h ; map Y in sprite state data 2
	ld a, [hli]
	cp b
	jr nz, .next
	ld a, [hl]
	cp c
	jr z, .occupied
.next
	pop hl
	ld a, l
	add SPRITESTATEDATA1_LENGTH
	ld l, a
	dec d
	jr nz, .sprite
	or 1 ; clear Z
	ret
.occupied
	pop hl
	ret
ENDC

INCLUDE "data/tilesets/ledge_tiles.asm"

LoadHoppingShadowOAM:
	ld hl, vChars1 tile $7f
	ld de, LedgeHoppingShadow
	lb bc, BANK(LedgeHoppingShadow), (LedgeHoppingShadowEnd - LedgeHoppingShadow) / TILE_1BPP_SIZE
	call CopyVideoDataDouble
	ld hl, LedgeHoppingShadowOAM
	ld de, wShadowOAMSprite36
	ld bc, LedgeHoppingShadowOAMEnd - LedgeHoppingShadowOAM
	call CopyData
	ld a, $a0
	ld [wShadowOAMSprite38YCoord], a
	ld [wShadowOAMSprite39YCoord], a
	ret

LedgeHoppingShadow:
	INCBIN "gfx/overworld/shadow.1bpp"
LedgeHoppingShadowEnd:

LedgeHoppingShadowOAM:
	dbsprite  9, 11,  0,  0, $ff, 0
	dbsprite 10, 11,  0,  0, $ff, OAM_XFLIP
LedgeHoppingShadowOAMEnd:
