CallFunctionInTable::
; Call function a in jumptable hl.
; de is not preserved.
; CWE-129 Bound zero-based script IDs before doubling the offset.
IF DEF(_BUGFIX)
	cp [hl]
	ret nc
ENDC
	push hl
; CWE-129 Skip the length byte while preserving the caller's table pointer.
IF DEF(_BUGFIX)
	inc hl
ENDC
	push de
	push bc
	add a
	ld d, 0
	ld e, a
	add hl, de
	ld a, [hli]
	ld h, [hl]
	ld l, a
	ld de, .returnAddress
	push de
	jp hl
.returnAddress
	pop bc
	pop de
	pop hl
	ret

IsInArray::
; Search an array at hl for the value in a.
; Entry size is de bytes.
; Return count b and carry if found.
	ld b, 0

IsInRestOfArray::
	ld c, a
.loop
	ld a, [hl]
	cp -1
	jr z, .notfound
	cp c
	jr z, .found
	inc b
	add hl, de
	jr .loop

.notfound
	and a
	ret

.found
	scf
	ret
