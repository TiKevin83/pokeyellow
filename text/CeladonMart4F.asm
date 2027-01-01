_CeladonMart4FSuperNerdText::
	text "I'm getting a"
	line "gift for COPYCAT"
; CWE-684 Copycat's house is in Saffron City.
IF DEF(_BUGFIX)
	cont "in SAFFRON CITY."
ELSE
	cont "in CERULEAN CITY."
ENDC

	para "It's got to be a"
	line "# DOLL. They"
	cont "are trendy!"
	done

_CeladonMart4FYoungsterText::
	text "I heard something"
	line "useful."

	para "You can run from"
	line "wild #MON by"
	cont "distracting them"
	cont "with a # DOLL!"
	done

_CeladonMart4FCurrentFloorSignText::
	text "Express yourself"
	line "with gifts!"

	para "4F: WISEMAN GIFTS"

	para "Evolution Special!"
	line "Element STONEs on"
	cont "sale now!"
	done
