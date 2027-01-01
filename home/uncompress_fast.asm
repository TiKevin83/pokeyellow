; B holds the unread bits followed by a 1. When that 1 shifts out, reload
; the byte and return its first bit in carry. Keep B across both planes.
MACRO next_sprite_bit
	sla b
	call z, ReadSpriteByte
ENDM

	call ReadSpriteByte
	ld a, 0
	rla
	ld [wSpriteLoadFlags], a ; bit 0 selects the first buffer

UncompressSpriteDataLoop::
	ld hl, sSpriteBuffer1
	ld a, [wSpriteLoadFlags]
	bit BIT_USE_SPRITE_BUFFER_2, a
	jr z, .gotBuffer
	ld hl, sSpriteBuffer2
.gotBuffer
	bit BIT_LAST_SPRITE_CHUNK, a
	jr z, .startPlane
	next_sprite_bit
	ld a, 0
	jr nc, .gotMode
	next_sprite_bit
	ld a, 0
	rla
	inc a
.gotMode
	ld [wSpriteUnpackMode], a
.startPlane
	ld a, [wSpriteWidth]
	ld [wSpriteCurPosX], a
	ld a, [wSpriteHeight]
	ld c, a
	next_sprite_bit
	jr nc, .zeros

; HL points to the next output byte, C counts rows left in this column.
.literal
	ld e, 0
	next_sprite_bit
	rl e
	next_sprite_bit
	rl e
	jr z, .zeros
	ld a, [wSpriteOutputBitOffset]
	and a
	jr z, .write
	dec a
	jr z, .shift2
	dec a
	jr z, .shift4
	rrc e
	rrc e
	jr .write
.shift4
	swap e
	jr .write
.shift2
	sla e
	sla e
.write
	ld a, [hl]
	or e
	ld [hli], a
	dec c
	jr nz, .literal
	ld de, 0 ; no zero run to carry into the next column
	jr .nextColumn

; N leading ones and a zero introduce N+1 bits. Prefix those bits with
; a 1 and subtract one to get the run length, including the offset.
.zeros
	push hl
	ld l, 1
.countOnes
	next_sprite_bit
	jr nc, .readLength
	inc l
	jr .countOnes
.readLength
	ld de, 1
.lengthBit
	next_sprite_bit
	rl e
	rl d
	dec l
	jr nz, .lengthBit
	pop hl
	dec de

; Both planes started cleared. Skip whole columns, then any partial column.
.skipZeros
	ld a, d
	and a
	jr nz, .wholeColumn
	ld a, e
	cp c
	jr nc, .wholeColumn
	ld a, c
	sub e
	ld c, a
	add hl, de
	jr .literal
.wholeColumn
	ld a, e
	sub c
	ld e, a
	jr nc, .advance
	dec d
.advance
	ld a, l
	add c
	ld l, a
	jr nc, .nextColumn
	inc h

; After four two-bit columns, HL already points at the next tile column.
.nextColumn
	ld a, [wSpriteHeight]
	ld c, a
	ld a, [wSpriteOutputBitOffset]
	sub 1
	jr c, .nextTile
	ld [wSpriteOutputBitOffset], a
	ld a, l
	sub c
	ld l, a
	jr nc, .resume
	dec h
	jr .resume
.nextTile
	ld a, 3
	ld [wSpriteOutputBitOffset], a
	ld a, [wSpriteCurPosX]
	sub 8
	ld [wSpriteCurPosX], a
	jr z, .planeDone
.resume
	ld a, d
	or e
	jr nz, .skipZeros
	jp .literal
.planeDone
	ld a, [wSpriteLoadFlags]
	bit BIT_LAST_SPRITE_CHUNK, a
	jp nz, UnpackSprite
	xor (1 << BIT_USE_SPRITE_BUFFER_2) | (1 << BIT_LAST_SPRITE_CHUNK)
	ld [wSpriteLoadFlags], a
	jp UncompressSpriteDataLoop

PURGE next_sprite_bit

ReadSpriteByte:
	push hl
	call ReadNextInputByte
	pop hl
	scf
	rla
	ld b, a
	ret

; The last buffer selected is the destination. Mode 0 decodes the two
; planes independently. Modes 1 and 2 XOR the first plane into the second.
UnpackSprite::
	ld a, [wSpriteUnpackMode]
	and a
	jr nz, .combine
	ld hl, sSpriteBuffer1
	call SpriteDifferentialDecode
	ld hl, sSpriteBuffer2
	jp SpriteDifferentialDecode

.combine
	ld hl, sSpriteBuffer1
	ld de, sSpriteBuffer2
	ld a, [wSpriteLoadFlags]
	bit BIT_USE_SPRITE_BUFFER_2, a
	jr nz, .gotBuffers
	ld hl, sSpriteBuffer2
	ld de, sSpriteBuffer1
.gotBuffers
	ld a, [wSpriteUnpackMode]
	cp 2
	jr nz, .decodeSource
; In mode 2 decode the destination first, leaving its flip to the XOR loop.
	push de
	push hl
	ld a, [wSpriteFlipped]
	push af
	xor a
	ld [wSpriteFlipped], a
	ld h, d
	ld l, e
	call SpriteDifferentialDecode
	pop af
	ld [wSpriteFlipped], a
	pop hl
	pop de
.decodeSource
	push de
	push hl
	call SpriteDifferentialDecode
	pop hl
	pop de
	ld a, [wSpriteWidth]
	ld b, a
.column
	ld a, [wSpriteHeight]
	ld c, a
.byte
	ld a, [wSpriteFlipped]
	and a
	ld a, [de]
	call nz, ReverseSpriteNybbles
	xor [hl]
	ld [de], a
	inc hl
	inc de
	dec c
	jr nz, .byte
	ld a, b
	sub 8
	ld b, a
	jr nz, .column
	ret

; Reverse each nybble in place by swapping adjacent bits, then bit pairs.
ReverseSpriteNybbles:
	push bc
	ld b, a
	rrca
	and %01010101
	ld c, a
	ld a, b
	rlca
	and %10101010
	or c
	ld b, a
	rrca
	rrca
	and %00110011
	ld c, a
	ld a, b
	rlca
	rlca
	and %11001100
	or c
	pop bc
	ret

; Decode one row at a time. Each output bit is the XOR of all bits to
; its left, including itself. Shifts of 1, 2 and 4 cover a whole byte.
; E extends the previous byte's last decoded bit across the next byte.
SpriteDifferentialDecode::
	ld a, [wSpriteHeight]
	ld c, a
.row
	push hl
	ld a, [wSpriteWidth]
	ld b, a
	ld e, 0
.byte
	ld a, [hl]
	ld d, a
	srl a
	xor d
	ld d, a
	srl a
	srl a
	xor d
	ld d, a
	swap a
	and $0f
	xor d
	xor e
	ld d, a
	rrca
	sbc a ; $ff if the last bit was set, $00 otherwise
	ld e, a
	ld a, [wSpriteFlipped]
	and a
	ld a, d
	call nz, ReverseSpriteNybbles
	ld [hl], a
	ld a, [wSpriteHeight]
	add l
	ld l, a
	jr nc, .noCarry
	inc h
.noCarry
	ld a, b
	sub 8
	ld b, a
	jr nz, .byte
	pop hl
	inc hl
	dec c
	jr nz, .row
	ret
