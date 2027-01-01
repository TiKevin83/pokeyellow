ClearVariablesOnEnterMap::
	ld a, SCREEN_HEIGHT_PX
	ldh [hWY], a
	ldh [rWY], a
	xor a
	ldh [hAutoBGTransferEnabled], a
IF DEF(_BUGFIX)
; CWE-665 Resume the poison and Pikachu walking timers once after Continue.
	ld hl, wSavedStepCounterInverse
	ld a, [hl]
	ld [hl], $ff
	cpl
	ld [wStepCounter], a
	xor a
ELSE
	ld [wStepCounter], a
ENDC
	ld [wLoneAttackNo], a
	ldh [hJoyPressed], a
	ldh [hJoyReleased], a
	ldh [hJoyHeld], a
	ld [wActionResultOrTookBattleTurn], a
	ld [wUnusedMapVariable], a
	ld hl, wCardKeyDoorY
	ld [hli], a
	ld [hl], a
	ld hl, wWhichTrade
	ld bc, wStandingOnWarpPadOrHole - wWhichTrade
	call FillMemory
; CWE-459 Cancel stale trainer encounters on map entry after Trainer Fly.
IF DEF(_BUGFIX)
	ld hl, wStatusFlags5
	set 3, [hl] ; Tells the trainer encounter script to cancel any pending encounters
	ld hl, wMiscFlags
	res 0, [hl] ; Clear encountered trainer flag (avoid blocked buttons after a Trainer Fly)
ENDC
	ret
