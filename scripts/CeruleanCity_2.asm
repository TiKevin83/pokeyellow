CeruleanHideRocket:
; code similar to this appears in a lot of banks; this particular
; one is called after you beat the Rocket that gives you TM28 DIG.
; the screen then fades out, he disappears, and fades back in
	call GBFadeOutToBlack
; CWE-670 Share the guard move with the full-bag path.
IF DEF(_BUGFIX)
	call CeruleanMoveGuard
ELSE
	ld a, TOGGLE_CERULEAN_GUARD_1
	ld [wToggleableObjectIndex], a
	predef ShowObject
	ld a, TOGGLE_CERULEAN_GUARD_2
	ld [wToggleableObjectIndex], a
	predef HideObject
ENDC
	ld a, TOGGLE_CERULEAN_ROCKET
	ld [wToggleableObjectIndex], a
	predef HideObject
	call GBFadeInFromBlack
	ret

IF DEF(_BUGFIX)
CeruleanMoveGuard:
	ld a, TOGGLE_CERULEAN_GUARD_1
	ld [wToggleableObjectIndex], a
	predef ShowObject
	ld a, TOGGLE_CERULEAN_GUARD_2
	ld [wToggleableObjectIndex], a
	predef HideObject
	ret
ENDC
