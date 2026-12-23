class_name BtRule
extends Node
## A rule of the Big Top (docs/after_hours/2_bigtop.md 6): what an evening plays by. bigtop.gd has one of these for every key in
## own.evenings[n].rules (in the open ring: of its block) as long as they are in force, and asks it every tick of a fight.
##
##   returns   their throws can be sent back           curb     whoever is knocked over the edge is out
##   above     blows from the air count double         lamps    no light, no applause
##   barrels   a barrel along his lane now and then    turns    after a hit by Tess everything is new
##   echo      only the guest of that evening          (own.num.<key> holds the numbers, own.short bt_hint_<n> the words)
##
## A rule is a class below with these functions; make() finds it by its key. A small answer to it is worth tent.show.small(key).

var tent: AfterPart                  # bigtop.gd
var key := ""
var resting := false                 # the guest of the evening brings the same trick along: until he is out the rule keeps quiet
var room: Node:
	get: return tent.world.room if tent != null and tent.world != null and is_instance_valid(tent.world) else null

static func make(k: String, t: AfterPart) -> BtRule:
	var x: BtRule = null
	match k:
		_:
			return null
	x.key = k
	x.tent = t
	x.name = "Rule_" + k
	return x

## The first bell of the evening, and again after AGAIN: the ring as this rule wants it.
func begin() -> void:
	pass

## Every tick of a bout or of a main event, unless it rests.
func tick() -> void:
	pass

## The evening is over, or the block: nothing of it stays behind.
func end() -> void:
	pass

func n(k: String, fallback: float = 0.0) -> float:
	return tent.num(key, k, fallback)
