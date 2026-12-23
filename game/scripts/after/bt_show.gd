class_name BtShow
extends Node
## The house of the Big Top (docs/AFTER_HOURS.md, The Big Top): a hundred and twenty people who remember the last two tricks, count what
## the stars ask for, throw peanuts, and Tess at her desk. bigtop.gd has one for every evening. This is the quiet house: it only keeps
## the books. The real one, bt_applause.gd, extends it; guests (bt_guest.gd) and rules (bt_rules.gd) know nothing but these functions.

var tent: AfterPart                  # bigtop.gd
var points := 20.0                   # applause, 0 to 100
var stars: Dictionary = {}           # what was counted this evening: {"pancake": 2, "bravo": 1}
var told: Array = []                 # everything the house was told, in order: [["answer", "duke"], ..] (tests read it)
var room: Node:
	get: return tent.world.room if tent != null and tent.world != null and is_instance_valid(tent.world) else null

## A try begins (the first bout, or AGAIN): 20 points, an empty sign, the counters as they stood when this bout began.
func begin(kept: Dictionary = {}) -> void:
	points = 20.0
	stars = kept.duplicate()

## Every tick of the fight.
func tick() -> void:
	pass

func add(n: float) -> void:
	points = clampf(points + n, 10.0, 100.0)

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

## A line that a guest or a neighbour calls out: own bubbles of bigtop.json; see BtGuest.call_line().
func leave() -> void:
	pass
