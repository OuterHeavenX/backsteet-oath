class_name BtShow
extends Node
## The house of the Big Top (docs/AFTER_HOURS.md, The Big Top): a hundred and twenty people who remember the last two tricks, count what
## the stars ask for, throw peanuts, and Tess at her desk. bigtop.gd has one for every evening. This is the quiet house: it only keeps
## the books. The real one, bt_applause.gd, extends it; guests (bt_guest.gd) and rules (bt_rules.gd) know nothing but these functions.

var tent: AfterPart                  # bigtop.gd
var points := 20.0                   # applause, 0 to 100
var stars: Dictionary = {}           # what was counted this evening: {"pancake": 2, "bravo": 1}
var sign: Array = ["", ""]           # the last two tricks, the older one first
var told: Array = []                 # everything the house was told, in order: [["answer", "duke"], ..] (tests read it)
var room: Node:
	get: return tent.world.room if tent != null and tent.world != null and is_instance_valid(tent.world) else null

## A try begins (the first bout, or AGAIN): 20 points, an empty sign, the counters as they stood when this bout began.
func begin(kept: Dictionary = {}) -> void:
	points = 20.0
	sign = ["", ""]
	stars = kept.duplicate()

## What the sign calls one of his attacks (own.signs). "" = it counts as nothing: a light blow that only leads somewhere.
static func word(what: String) -> String:
	if what.begins_with("swing_"):
		return "PROP"
	if what == "thrown":
		return "THROW"
	return str(Content.after.get("bigtop", {}).get("signs", {}).get(what, ""))

## Does the house remember this trick? (Benny does as well.)
func knows(w: String) -> bool:
	return w != "" and w in sign

## Every tick of the fight.
func tick() -> void:
	pass

func add(n: float) -> void:
	points = clampf(points + n, 10.0, 100.0)

## The house is at least that warm from now on (the whistle in the corner, Tess's hand).
func warm(to: float) -> void:
	points = maxf(points, minf(to, 100.0))

## Tess has hit somebody (evening 8): whatever he does next counts as new.
func turn() -> void:
	told.append(["turn", "tess"])

## He has answered the guest's own trick: +20, and the trick clock of the guest goes on.
func answer(who: String) -> void:
	told.append(["answer", who])
	add(20.0)
	air("answer")

## The small answer to the rule of the evening: +8.
func small(what: String) -> void:
	told.append(["small", what])
	add(8.0)

## One more towards a star. The names are those of own.evenings: "b" and "c" are [what is counted, how many].
func count(star: String, n: int = 1) -> void:
	told.append(["count", star])
	stars[star] = int(stars.get(star, 0)) + n

## Something has happened that Tess may talk about: low trick answer win bravo floored lap down combo throw again half open wave, and
## the special ones return out above lamp dark relit round drop rally clock turn ours queue pair benny.
func air(trigger: String) -> void:
	told.append(["air", trigger])

## Something laid out in the ring before the bell (peanuts on the star from the second try on): pies mallet coins peanuts.
func lay(_gift: String, _at: Vector2) -> void:
	pass

## One row of own.air at once, whatever was said before: say("bt_bow", "1").
func say(table: String, id: String) -> void:
	told.append(["say", table, id])

## The evening is over: the house goes home.
func leave() -> void:
	pass
