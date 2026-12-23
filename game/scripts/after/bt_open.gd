class_name BtOpen
extends Node
## THE OPEN RING of the Big Top (docs/AFTER_HOURS.md, decisions; docs/after_hours/2_bigtop.md 9): one bout after the other until
## somebody sits down, 35 at the most. Five rounds are a block with one gang, one rule and one light; in the fifth the guest of that
## evening comes through the curtain, and after him Benny asks what it shall be. bigtop.gd has one of these while the open ring runs:
##
##   o.begin(6, {})                 from round 6; or with book().run, to go on with a run that was left open
##   await o.play(r)                everything up to the sheet
##   await o.over("out", r)         he is down ("bow" = he has had enough, "end" = there is nobody left)
##   o.pay("out")                   {xp, cash, tickets}: what is safe, and the share of the rest
##
## Data: own.open (the blocks), own.pattern (who comes in which round), own.num.open.

const LETTERS := "ABC"
const WAYS := ["W", "E", "C", "W", "E"]

var tent: AfterPart                  # bigtop.gd
var from := 1                        # where this run began: AGAIN begins there
var at := 1                          # the round that runs
var won := 0                         # the last one he has won, 0 = none
var record := 0                      # the best of all runs before this one
var safe: Dictionary = {"xp": 0, "cash": 0, "tickets": 0}
var rest: Dictionary = {"xp": 0, "cash": 0, "tickets": 0}
var wraps := 0                       # how often Benny has wrapped his hands
var whistle := 0                     # .. and whistled
var resumed: Dictionary = {}
var _bravos := 0
var _clocks: Dictionary = {}         # guest -> the clock of his trick, a tick ago
var _gone: Array = []                # guests who are on their way out

func n(key: String, fallback: float = 0.0) -> float:
	return tent.num("open", key, fallback)

func begin(first: int, run: Dictionary = {}) -> void:
	record = int(tent.book().get("open_best", 0))
	from = clampi(first, 1, last())
	at = from
	resumed = run
	if not run.is_empty():
		at = clampi(int(run.get("round", from)), 1, last())
		won = at - 1
		wraps = int(run.get("wraps", 0))
		whistle = int(run.get("whistle", 0))
		for k in safe:
			safe[k] = maxi(0, int(run.get("safe", {}).get(k, 0)))

func last() -> int:
	return int(n("last", 35.0))

## The first round of the block below his best one, 1 = there is none.
static func second_start(best: int) -> int:
	return maxi(1, ((best - 1) / 5 - 1) * 5 + 1)

func block() -> int:
	return (at - 1) / 5

func row() -> Dictionary:
	var all: Array = tent.own().get("open", [])
	return all[mini(block(), all.size() - 1)]

## One of five: 0 to 4, the fifth is the guest's.
func step() -> int:
	return (at - 1) % 5

func fifth() -> bool:
	return step() == 4

## Everybody who comes in this block, as sheets.
func faces() -> Array:
	return row().abc + row().guests

## The names of round `at`: [id, way in, options]. The first two rounds of a block have one A more from round 11 on.
func men() -> Array:
	var p := Pay.foes(7, block())
	var who := str(tent.own().get("pattern", [])[step()])
	if at > 10 and step() < 2:
		who = "A" + who
	var out: Array = []
	for i in who.length():
		out.append([row().abc[LETTERS.find(who[i])], WAYS[i % WAYS.size()], {"tier": p.tier, "hp_mult": p.hp / _hands(), "power_mult": p.power}])
	return out

## Benny's wraps: what makes him hit harder is taken off the others, so nothing in the fighters has to know about it.
func _hands() -> float:
	return 1.0 + n("wraps", 0.08) * wraps

# ---------------------------------------------------------------- the run
func play(r: int) -> void:
	tent.show.begin({})
	if not resumed.is_empty():
		tent.show.points = float(resumed.get("points", 20))
		tent.world.room.player.hp = clampi(int(resumed.get("hp", 1)), 1, tent.world.room.player.max_hp)
	else:
		if not tent.book().has("open_met"):
			tent.book()["open_met"] = 1
			tent.world.room.set_cutscene(true)
			if not await tent.say(tent.world.room, "bt_open_first") or not tent.mine(r):
				return
			tent.world.room.set_cutscene(false)
	var fresh := true
	while tent.mine(r):
		if fresh or step() == 0:
			if not await _new_block(r, not fresh):
				return
		fresh = false
		if not await _round(r) or not await _between(r):
			return
		at += 1

## Behind the curtain other people get ready; the rule and the light are new, and a card says so.
func _new_block(r: int, change: bool) -> bool:
	tent.state = "curtain"
	var room: Node = tent.world.room
	if change:
		tent._sweep()
		room.vis.life.play("curtain", "bulge", "breathe")
		await room.change_cast(faces())
		if not tent.mine(r):
			return false
	tent.set_rules(row().rules)
	tent._spots_off(null)
	tent.spot(room.player, tent.GLOW.get(row().guests[0], tent.WARM))
	_label()
	var cards: Dictionary = tent.own().get("cards", {})
	var key := "bt_%d" % (block() + 1)
	var text := str(cards.get("open_%d" % (block() + 1), cards.get(key, "")))
	return await tent.rule_card(str(tent.own().get("posters", {}).get(key, [""])[0]), text, r)

func _label() -> void:
	tent.world.hud.job.slip("ROUND %d" % at)

func _round(r: int) -> bool:
	var room: Node = tent.world.room
	_label()
	_clocks = {}
	_gone = []
	tent.tries = 0
	tent.word("ROUND %d" % at)
	Audio.sfx("striker_bell", -3.0, 0.0)
	if fifth():
		tent.show.air("round_%d" % at)
		if not await _guest(r):
			return false
		tent.state = "guest"
		for g in tent.guests:
			g.b.hold = false
	else:
		if at == from:
			tent.show.air("open")
		tent.state = "bout"
	if not await tent._bout(men(), r):
		return false
	return await tent.until(room, func(): return not tent.mine(r) or tent.guests.all(func(g): return g.out)) and tent.mine(r)

## Through the curtain with the hat on, one line, and no more ado.
func _guest(r: int) -> bool:
	tent.state = "hello"
	var p := Pay.foes(7, block())
	tent.call_guests(row().guests, n("guest_hp", 0.6) * p.hp / _hands())
	for g in tent.guests:
		g.b.power_mult *= p.power
	if not await tent.come_in(r):
		return false
	tent.greet()
	return tent.mine(r)

## Every tick of a fight.
func tick() -> void:
	# their tricks come a third sooner: whenever a guest sets his clock again, it is shortened
	for g in tent.guests:
		if int(g.clock) > int(_clocks.get(g, 0)) + 1:
			g.clock = int(g.clock * n("guest_clock", 0.67))
		_clocks[g] = g.clock
		if g.out and not g in _gone:
			_gone.append(g)
			_home(g)
	# after BRAVO the house starts at 20 again, unless Benny has whistled
	var now := int(tent.show.stars.get("bravo", 0))
	var stay: Array = tent.own().get("lists", {}).get("open_whistle", [40, 60])
	if now > _bravos and whistle > 0 and tent.show.points < float(stay[mini(whistle, stay.size()) - 1]):
		tent.show.warm(float(stay[mini(whistle, stay.size()) - 1]))
	_bravos = now

## A guest who has tapped out gets up and goes back through the curtain while the others go on.
func _home(g: BtGuest) -> void:
	var b := g.b
	var r: int = tent.run
	if tent.guests.all(func(x): return x.out):
		tent.world.room.boss_active = false
		tent.world.room.boss_actors.clear()
		tent.world.boss_bar(null)
	if await tent.wait(tent.world.room, 1.1) and tent.mine(r) and is_instance_valid(b) and b.is_inside_tree():
		tent.send_out(b, 1, [Vector2(640, 244), Vector2(640, 222)])

## Won: pay, record, a breath; after a fifth Benny asks.
func _between(r: int) -> bool:
	tent.state = "pause"
	won = at
	_earn()
	Audio.sfx("applause", -5.0)
	tent.crowd("up", "clap")
	tent.show.add(tent.num("applause", "last_man", 10.0))
	tent._heal(n("heal", 0.12))
	_passed()
	if won >= last():
		await over("end", r)
		return false
	if not await tent.wait(tent.world.room, n("pause", 100.0) / 60.0) or not tent.mine(r):
		return false
	tent.guests = []
	tent.men = []
	return await _benny(r) if fifth() else true

## A round pays like a minute, a fifth like two, and every block 15 percent more.
func _earn() -> void:
	var m := n("fifth", 2.0) if fifth() else 1.0
	rest.xp += Pay.xp(m, block())
	rest.cash += Pay.cash(m, block())
	rest.tickets += Pay.tickets(m, block())
	if fifth():
		for k in safe:
			safe[k] += int(rest[k])
			rest[k] = 0

## The names on the chalk board: whoever is passed for the first time has a word to say.
func _passed() -> void:
	var best := int(tent.book().get("open_best", 0))
	if won <= best:
		return
	tent.book()["open_best"] = won
	var names: Array = tent.own().get("lists", {}).get("open_names", [])
	var says: Array = Content.bubbles.get("bt_record", [])
	for i in mini(names.size(), says.size()):
		if best <= int(names[i][1]) and won > int(names[i][1]):
			Audio.sfx("quest_complete", -4.0)
			tent.world.toast(Content.character_name(str(names[i][0])) + "  %d" % int(names[i][1]), UIKit.MUSTARD)
			tent.behind(str(says[i][1]))

## Water, wraps, whistle, or a bow. What he has is safe now, and so is the run: it is saved first with the plain answer.
func _benny(r: int) -> bool:
	var room: Node = tent.world.room
	_note(at + 1)
	room.set_cutscene(true)
	var pick: int = await tent.ask(room, "bt_corner_open", tent.own().get("answers", {}).get("bt_corner_open", []))
	if not tent.mine(r):
		return false
	room.set_cutscene(false)
	match pick:
		0: tent._heal(n("water", 0.6))
		1: wraps += 1
		2:
			whistle += 1
			var stay: Array = tent.own().get("lists", {}).get("open_whistle", [40, 60])
			tent.show.warm(float(stay[mini(whistle, stay.size()) - 1]))
			Audio.sfx("whistle", -8.0)
		_:
			await over("bow", r)
			return false
	_note(at + 1)
	return true

func _note(next: int) -> void:
	tent._note_run({"from": from, "round": next, "wraps": wraps, "whistle": whistle, "safe": safe.duplicate()})

# ---------------------------------------------------------------- the end
func pay(how: String) -> Dictionary:
	var share := n("lost", 0.5) if how == "out" else 1.0
	var res := {}
	for k in safe:
		res[k] = int(safe[k]) + int(rest[k] * share)
		safe[k] = 0
		rest[k] = 0
	return res

func over(how: String, r: int) -> void:
	tent.state = "over"
	tent.book().erase("run")
	tent._ring_is_empty()
	var room: Node = tent.world.room
	if how == "out":
		tent.get_up(room)
	else:
		Audio.sfx("crowd_cheer", -2.0)
		Audio.sfx("applause", -2.0)
		tent.crowd("up", "clap")
		room.set_cutscene(true)
		tent.pose(room.player, "cheer")
		var ok: bool = await tent.tap_wait(3.0 if how == "end" else 1.4, r)
		if not tent.mine(r):
			return
		tent.pose(room.player, "")
		room.set_cutscene(false)
		if not ok:
			return
	if not await tent._meanwhile(r):
		return
	var s: Dictionary = tent.own().get("sheet", {})
	var best := int(tent.book().get("open_best", 0))
	var res := pay(how)
	tent._hush()
	res.merge({"title": "ROUND %d" % won if won >= from else str(s.get("lost", "")), "sub": str(tent.own().get("posters", {}).get("bt_open_ring", [""])[0]),
		"mark": "NEW BEST" if best > record and record > 0 else "", "lost": how == "out", "for": "the rounds", "third": ["BEST", str(best)],
		"rows": [["BRAVOS  %d" % int(tent.show.stars.get("bravo", 0)), "Best run of blows  %d" % tent.top_blows]],
		"go": [str(s.get("again", "")), "again"], "stay": [str(s.get("stay", "")), "stay"]})
	var said: String = await After.finish(tent, res, ["again", "stay"])
	tent._done.call_deferred(said, how != "out")
