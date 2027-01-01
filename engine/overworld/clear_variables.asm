ClearVariablesOnEnterMap::
	ld a, SCREEN_HEIGHT_PX
	ldh [hWY], a
	ldh [rWY], a
	xor a
	ldh [hAutoBGTransferEnabled], a
	ld [wStepCounter], a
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
