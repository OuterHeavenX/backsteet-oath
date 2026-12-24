class_name LineStop
extends AfterPiece
## One stop of a service behind one of the three doors (docs/AFTER_HOURS.md, Line 4): TICKET CHECK, HIGH WATER, PEOPLE ASLEEP. A stop is
## a script res://scripts/after/stop_<id>.gd with `extends LineStop`; line.gd makes one for every stop, plays it and throws it away.
## Doors, bag, records and stations are the business of line.gd; time and people are in piece.gd.
##
## A stop is measured in `s`: 600 where he comes in (east) to 0 where the next doors are (west); at(s, y) is the place in the room. Part A
## of the bore begins at x 60, part B at x 760; the last stop of a section may lie on the platform of the next station (part "P"). All
## are 620 units wide, and that is the arena. Nobody may count on more than the floor: walls, tubes and pillars differ, see `part_name`.
##
## The order: setup() while the doors are shut; play() once; tick() in every tick of the fight; clear() when it is over, however it ended.
## Every stop ends by itself: whatever he does or does not do, after a while it is over.
##
## play() returns what it was worth, and the service writes it into the bag and the book; {} = lost, given up:
##   coins 2         with the door's own rules already counted; records and CLEAR ROAD are added by the service
##   letter true     the letter that lay here (line.letter_in(id)) is found
##   found "runner"  that person is at the lamp        asleep 5    so many sleepers still slept       right 4   LAST CALL: right shoulders
##   unseen true     nobody saw him in the dark        left 17.0   seconds to spare                   secs 31   how long it took
##   road true       CLEAR ROAD for the next doors     bun true    he has a bun in his pocket         party true   paper hats from now on
##   ahead true      straight on to the station, and the stops he skips count as two coins each

const LENGTH := 620.0

var id := ""
var ox := 60.0                       # x of s = 0
var part_name := "A"                 # "A" and "B" in the bore, "P" on the platform of the next station
var sec := 1                         # which section, 1 to 5
var said: Dictionary = {}            # shouts that have been used up
var line: AfterPart:                 # line.gd
	get: return part

# ---------------------------------------------------------------- to be overridden
func setup() -> void:
	pass

func play() -> Dictionary:
	return {"coins": 0}

func tick() -> void:
	pass

func clear() -> void:
	pass

## What is loaded behind the curtain (core/ahead.gd): what every ride needs, the list of its script, and whoever is at work in this section.
func ahead() -> Array:
	var res: Array = Ahead.of("line") + Ahead.of(self)
	if str(info().get("kind", "work")) != "rest":
		for id_ in ids(6):
			if not "foe:" + str(id_) in res:
				res.append("foe:" + str(id_))
	if "foe:insp_thrower" in res:      # whoever is hit by a hatbox wears what was in it, and Nico in a hat is another sheet
		res.append("who:nico_hat")
	return res

# ---------------------------------------------------------------- tools
func at(s: float, y: float = 281.0) -> Vector2:
	return Vector2(ox + s, y)

## Where he is, in s.
func s_of(a: Node2D) -> float:
	return a.position.x - ox

## Its row in own.stops: {sign, coins, say, ..}.
func info() -> Dictionary:
	return line.own().get("stops", {}).get(id, {})

## A number of this stop: own.num.<id>.<key>; pairs are [normal, relaxed].
func n(key: String, fallback: float = 0.0) -> float:
	return line.num(id, key, fallback)

## How many inspectors a fight of this section has: 3, more in the second and fifth, more with heat, six at most.
func crew() -> int:
	return line.crew(sec, heat)

func strength() -> Dictionary:
	return line.strength(heat)

## `count` fighters of this section, ready for fight() and put(): inspectors of the four kinds it has drawn, or, after Opening Day in
## every other section, fare dodgers of two old gangs. At most `heavies` heavy ones and two throwers.
func ids(count: int, heavies: int = 1) -> Array:
	return line.who(count, heavies)

## The people of this section have no ticket (after Opening Day, see line.dodging()): Nico asks, each answers once, whoever is beaten buys
## one. Nothing is to be done for it, fight() and put() see to it.
func dodging() -> bool:
	return line.dodging()

func _known(e: Enemy, opts: Dictionary) -> Enemy:
	_no_ticket(e)
	return super(e, opts)

func _no_ticket(e: Enemy) -> void:
	if not dodging() or not e.gang in line.own().get("dodgers", {}).get("dodge_says", {}):
		return
	if not said.has("tickets"):
		said["tickets"] = true
		room.call_out(nico, "Tickets, please.", 1.6)
	var words: Array = line.own().dodgers.dodge_says[e.gang]
	var i := randi() % words.size()
	var its := self
	get_tree().create_timer(1.2 + 0.9 * men.size(), false, true).timeout.connect(func():
		if is_instance_valid(its) and is_instance_valid(e) and not e.dead and its.alive():
			its.room.call_out(e, words[i], 1.6))
	e.defeated.connect(func(_who):
		if is_instance_valid(its) and its.alive():
			its.room.float_text(e.position + Vector2(0, -58), "TICKET", UIKit.MUSTARD)
			Audio.sfx("coin", -8.0), CONNECT_ONE_SHOT)

## They come and are beaten; see AfterPart.beat() for `opts`. False = this try is over.
func fight(who: Array, opts: Dictionary = {}) -> bool:
	var o := {"heat": heat, "floor": 5, "sides": [-1, 1], "gap": 0.35, "stop": func(): return not alive()}
	o.merge(opts, true)
	var mine: Callable = opts.get("on_spawn", Callable())
	o["on_spawn"] = func(e):
		_known(e, {})
		if mine.is_valid():
			mine.call(e)
	return await part.beat(room, who, o) and alive()

## One of the sentences of his kind over his head (`says` of his gang), or one of own.says_more; never the same twice in a stop.
func shout(e: Enemy, key: String = "") -> void:
	var k := key if key != "" else str(e.enemy_id).trim_prefix("insp_")
	var list: Array = Content.enemies.gangs.get("insp", {}).get("says", {}).get(k, line.own().get("says_more", {}).get(k, []))
	list = list.filter(func(t): return not said.has(t))
	if not list.is_empty() and is_instance_valid(e) and not e.dead:
		var t: String = list[randi() % list.size()]
		said[t] = true
		room.call_out(e, t, 1.6)

## Low on the screen while the game goes on.
func air(text: String, who: String = "tess_radio") -> void:
	Story.world.hud.caption(Content.character_name(who) if who != "" else "", Story.format_text(text), Act4Part.reading(text) + 0.6)
