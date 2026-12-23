extends AfterPart
## THE BIG TOP (docs/AFTER_HOURS.md, The Big Top): eight evenings in a circus tent on the pier, two bouts and a main event each, and the
## open ring behind them. This file is one evening from the curtain to the sheet. The guests are bt_<name>.gd (see bt_guest.gd), the
## house bt_show.gd / bt_applause.gd, the rules bt_rules.gd, the posters ui/bt_board.gd, the open ring bt_open.gd, the last evening
## bt_company.gd. Data and words: data/after/bigtop.json.
##
##   After.parts.bigtop.raise(1)                 evening 1 from its first bout
##   After.parts.bigtop.raise(1, 1)              GO ON: from its second bout
##   After.parts.bigtop.raise(1, 2, true)        ONLY THE GUEST: the main event by itself, and only that is paid
##   await After.parts.bigtop.ended              (for tests) the evening is over: true = won

signal ended(won: bool)

const BRAINS := {"duke": "duke", "rhea": "pikes", "lou": "pikes", "otto": "otto", "jett": "jett", "kowal": "kowal", "mae": "mae",
	"birdie": "birdie", "benny": "benny"}
const PATH := "res://scripts/after/bt_%s.gd"
const HOUSE := "res://scripts/after/bt_applause.gd"
const COMPANY := "res://scripts/after/bt_company.gd"
const GATES := {"W": Vector2(322, 282), "E": Vector2(958, 282), "C": Vector2(640, 226)}

var show: BtShow
var state := ""                      # "" nothing runs, "curtain", "bout", "pause", "guest", "over"
var no := 0                          # which evening, 1 to 8
var bout := 0                        # 0 and 1 the bouts, 2 the main event
var only := false                    # ONLY THE GUEST: what was left out is not paid
var tries := 0                       # of this bout
var guests: Array = []               # BtGuest: the heads of those who stand in the ring for the main event
var company: BtCompany = null        # only in evening 8
var rules: Array = []                # BtRule: what this evening plays by
var men: Array = []                  # of this bout
var kept: Dictionary = {}            # the counters of the stars when this bout began

# ---------------------------------------------------------------- one evening
func evening(i: int) -> Dictionary:
	var all: Array = own().get("evenings", [])
	return all[i - 1] if i >= 1 and i <= all.size() else {}

## Up with the curtain. `from`: 0, 1 the bouts, 2 the main event; alone = he chose to play only what is left from there.
func raise(i: int, from: int = 0, alone: bool = false) -> void:
	if evening(i).is_empty() or not After.start(self):
		return
	run += 1
	var r := run
	no = i
	bout = from
	only = alone
	tries = 0
	kept = {}
	state = "curtain"
	await SceneFlow.fade_out(0.3)
	if not mine(r):
		return
	_new_house()
	_take_place()
	await SceneFlow.fade_in(0.3)
	if mine(r):
		await _play(r)

func _new_house() -> void:
	if show != null and is_instance_valid(show):
		show.queue_free()
	show = load(HOUSE).new() if ResourceLoader.exists(HOUSE) else BtShow.new()
	show.name = "Show"
	show.tent = self
	add_child(show)
	_send_company_home()
	if no == 8 and ResourceLoader.exists(COMPANY):
		company = load(COMPANY).new()
		company.name = "Company"
		company.tent = self
		add_child(company)

func _send_company_home() -> void:
	if company != null and is_instance_valid(company):
		company.leave()
		company.queue_free()
	company = null

## Nico stands in the ring, fresh, with empty hands.
func _take_place() -> void:
	var room: Node = world.room
	clear_foes(room)
	var p: Player = room.player
	p.at_rest()
	p.position = Vector2(700, 296)
	p.get_up(GameState.max_hp())
	dress(room)

func dress(room: Node) -> void:
	if state == "" or room.room_id != "bw_bigtop":
		return
	var ring: Array = own().get("lists", {}).get("ring", [344, 936])
	room.set_arena(float(ring[0]), float(ring[1]))
	room.lock_exits(true, str(own().get("sheet", {}).get("locked", "")))
	room.token_cap = 2

func _play(r: int) -> void:
	show.begin(kept)
	set_rules(evening(no).get("rules", []))
	if company != null:
		company.begin()
		if tries == 0 and bout == 0 and not await company.opening(r):
			return
	while mine(r) and bout < 2:
		state = "bout"
		if company != null:
			company.bout(bout)
		if not await _bout(evening(no).bouts[bout], r):
			return
		state = "pause"
		_heal(num("pause", "heal", 0.3))
		if not await wait(world.room, num("pause", "ticks", 150.0) / 60.0) or not mine(r):
			return
		bout += 1
		tries = 0
		kept = show.stars.duplicate()
	if mine(r):
		await _main_event(r)

func _heal(part: float) -> void:
	var p: Player = world.room.player
	p.hp = mini(p.max_hp, p.hp + int(p.max_hp * part))

## Two groups, "then" between them: the second comes when one man of the first is left. Rows: [id, gate, options].
func _bout(rows: Array, r: int) -> bool:
	men = []
	var p := Pay.foes(7, 0)
	for row in rows:
		if row is String:
			if not await until(world.room, func(): return not mine(r) or up().size() <= 1) or not mine(r):
				return false
			continue
		var o := {"tier": p.tier, "hp_mult": p.hp, "power_mult": p.power, "drops": []}
		o.merge(row[2] if row.size() > 2 else {}, true)
		var e: Enemy = world.room.spawn_enemy(str(row[0]), GATES.get(row[1], GATES.C) + Vector2(0, randf_range(-14, 14)), o)
		men.append(e)
		if not await wait(world.room, 0.5) or not mine(r):
			return false
	return await until(world.room, func(): return not mine(r) or up().is_empty()) and mine(r)

func up() -> Array:
	return men.filter(func(e): return is_instance_valid(e) and not e.dead and not e.counted)

# ---------------------------------------------------------------- the main event
func _main_event(r: int) -> void:
	if company != null:
		state = "guest"
		if not await company.main_event(r) or not mine(r):
			return
		state = "over"
		_ring_is_empty()
		if not await company.bow(r) or not mine(r):
			return
		await _won(r)
		return
	state = "hello"
	call_guests(evening(no).get("guests", []))
	for g in guests:
		if not await g.enter(r):
			return
	if not mine(r):
		return
	state = "guest"
	for g in guests:
		g.b.hold = false
	if not await until(world.room, func(): return not mine(r) or guests.all(func(g): return g.out)) or not mine(r):
		return
	state = "over"
	_ring_is_empty()
	for g in guests:
		if not await g.goodbye(r):
			return
	await _won(r)

## They come through the curtain, and their bar stands there. They do nothing yet (hold) while the state is "hello".
func call_guests(ids: Array) -> void:
	guests = []
	var bodies: Array = []
	for i in ids.size():
		var b := guest(str(ids[i]), Vector2(640 + (i - (ids.size() - 1) * 0.5) * 70.0, 240))
		b.hold = state == "hello"
		bodies.append(b)
		guests.append(b.brain)
	if bodies.size() == 2:
		bodies[0].partner = bodies[1]
		bodies[1].partner = bodies[0]
	world.room.begin_boss_fight({}, bodies)
	world.room.lock_exits(true, str(own().get("sheet", {}).get("locked", "")))

## The body of a guest: his row of own.guests with his level on top. New Game+ changes nothing here: this is where one comes to play.
func guest(id: String, at: Vector2, share: float = 1.0) -> Boss:
	var row: Dictionary = own().get("guests", {}).get(id, {}).duplicate()
	var over := GameState.level - num("level", "from", 18.0)
	row["hp"] = int(float(row.hp) * share * clampf(1.0 + num("level", "hp", 0.05) * over, num("level", "hp_min", 0.8), num("level", "hp_max", 1.6)))
	row["power"] = float(row.power) * clampf(1.0 + num("level", "power", 0.03) * over, num("level", "power_min", 0.9), num("level", "power_max", 1.36))
	row["xp"] = 0
	row["cash"] = 0
	row["band"] = false
	var brain := PATH % BRAINS.get(id, id)
	if not ResourceLoader.exists(brain):
		brain = "res://scripts/after/bt_guest.gd"
	var b: Boss = world.room.spawn_enemy(id, at, {"boss": row, "no_ng": true, "brain": brain, "min_hp": 1, "drops": []})
	var h: Array = BtGuest.HATS.get(id, ["", 1.0])
	b.wear_hat(str(h[0]), float(h[1]))
	return b

# ---------------------------------------------------------------- what rules and guests share
## These rules are in force from now on, the old ones no longer.
func set_rules(keys: Array) -> void:
	for x in rules:
		if is_instance_valid(x):
			x.end()
			x.queue_free()
	rules = []
	for k in keys:
		var x := BtRule.make(str(k), self)
		if x != null:
			rules.append(x)
			add_child(x)
			x.begin()

func rule(key: String) -> BtRule:
	for x in rules:
		if x.key == key:
			return x
	return null

## Over the curb with somebody who comes back (Nico, Otto): an arc of 34 ticks into the tiers on that side (-1 west, 1 east), the house
## holds him for `stay` ticks, then he climbs in again. Nobody reaches him meanwhile. False = the fight is over.
func over_the_curb(who: Actor, side: int, stay: int) -> bool:
	var r := run
	var ring: Array = own().get("lists", {}).get("ring", [344, 936])
	var edge := float(ring[0] if side < 0 else ring[1])
	who.set_state("knockdown")
	who.set_meta("scripted_freeze", true)
	who.frozen = true
	who.invuln = 100000
	who.vel = Vector2.ZERO
	var ok := await _fly(who, Vector2(edge + side * 62.0, who.position.y), 20.0, int(num("curb", "arc", 34.0)), 58.0, r)
	for i in stay:
		if not ok or not mine(r) or not is_instance_valid(who):
			break
		await get_tree().physics_frame
	if ok and mine(r) and is_instance_valid(who):
		who.set_state("jump")
		who.facing = -side
		ok = await _fly(who, Vector2(edge - side * 40.0, who.position.y), 0.0, 24, 30.0, r)
	if not is_instance_valid(who):
		return false
	who.z = 0.0
	who.vz = 0.0
	who.frozen = false
	who.remove_meta("scripted_freeze")
	who.invuln = 30
	if who.hp > 0:
		who.set_state("idle")
	who.position.x = clampf(who.position.x, float(ring[0]) + 20.0, float(ring[1]) - 20.0)
	return ok and mine(r) and fighting()

func _fly(who: Actor, to: Vector2, up: float, count: int, high: float, r: int) -> bool:
	var from := who.position
	var z0 := who.z
	for i in count:
		if not mine(r) or not is_instance_valid(who):
			return false
		var u := (i + 1.0) / count
		who.position = from.lerp(to, u)
		who.z = lerpf(z0, up, u) + 4.0 * high * u * (1.0 - u)
		await get_tree().physics_frame
	return true

## A hint of the tent (bt_hint_*) the first time it is of use, and never again.
func hint_once(id: String) -> void:
	if not book().get("seen") is Dictionary:
		book()["seen"] = {}
	if not book().seen.has(id):
		book().seen[id] = 1
		hint(id)

## Do blows count at this moment? What a guest does asks here before every step.
func fighting() -> bool:
	return After.job == self and state in ["bout", "guest"]

## One of the guests has tapped out.
func guest_out(g: BtGuest) -> void:
	show.air("win")
	if g.b.is_inside_tree():
		g.b.set_state("knockdown")

func tick(_room: Node) -> void:
	if not fighting():
		return
	if show != null:
		show.tick()
	for x in rules:
		if not x.resting:
			x.tick()
	if company != null:
		company.tick()

func _won(r: int) -> void:
	state = "over"
	_ring_is_empty()
	if not await wait(world.room, 1.2) or not mine(r):
		return
	var word := await _sheet(true)
	_done(word, true)

## No fight any more: the bar goes, whoever still stands goes with the others.
func _ring_is_empty() -> void:
	var room: Node = world.room
	room.boss_active = false
	room.boss_actors.clear()
	room.clear_lane_hazards()
	world.boss_bar(null)

func _sheet(won: bool) -> String:
	var s: Dictionary = own().get("sheet", {})
	var list: Array = own().get("lists", {}).get("xp_8" if no == 8 else "xp", [0.06, 0.08, 0.16])
	var paid := 0.0
	for i in 3:
		if (won and (not only or i == 2)) or (not won and not only and i < bout):
			paid += float(list[i])
	var res := {"title": str(s.get("won" if won else "lost", "")), "sub": str(own().get("posters", {}).get("bt_%d" % no, [""])[0]),
		"xp": int(GameState.xp_needed(GameState.level) * paid * GameState.ng_mult("reward")),
		"cash": int(num("pay", "cash_8" if no == 8 else "cash", 90.0) * (1.0 + GameState.level / 20.0)) if won and not only else 0,
		"tickets": int(num("pay", "tickets_8" if no == 8 else "tickets", 6.0)) if won and not only else 0,
		"go": [str(s.get("next" if won else "again", "")), "next" if won else "again"],
		"stay": [str(s.get("stay" if won else "enough", "")), "stay"]}
	return await After.finish(self, res, ["next", "again"])

func _done(word: String, won: bool) -> void:
	ended.emit(won)
	if word == "again":
		_again()
	elif word == "next" and no < own().get("evenings", []).size():
		raise(no + 1)
	else:
		_house_lights()

## The lights go up: he stands at the board, everybody else is gone.
func _house_lights() -> void:
	_clear()
	After.over(self)

func _clear() -> void:
	state = ""
	guests = []
	men = []
	var room: Node = world.room if world != null and is_instance_valid(world) else null
	if valid(room):
		_ring_is_empty()
		clear_foes(room)
	set_rules([])
	_send_company_home()
	if show != null and is_instance_valid(show):
		show.leave()
		show.queue_free()
	show = null

# ---------------------------------------------------------------- losing
func knocked_out(room: Node) -> bool:
	if company != null and state == "guest" and await company.fallen():
		return true
	run += 1
	var r := run
	state = "over"
	_ring_is_empty()
	if not await wait(room, 1.5) or not mine(r):
		return true
	var word := await _sheet(false)
	get_up(room)
	_done.call_deferred(word, false)
	return true

## AGAIN: the bout he fell in, fresh. From the button to the bell under two seconds.
func _again() -> void:
	run += 1
	var r := run
	tries += 1
	state = "curtain"
	_ring_is_empty()
	_take_place()
	if await wait(world.room, 0.5) and mine(r):
		await _play(r)

func dropped() -> void:
	state = ""
	set_rules([])
	_send_company_home()
	if show != null and is_instance_valid(show):
		show.queue_free()
	show = null

func quit_word() -> String:
	return str(own().get("sheet", {}).get("leave", ""))

func give_up() -> void:
	run += 1
	if valid(world.room) and is_instance_valid(world.room.player):
		world.room.player.get_up(maxi(1, world.room.player.hp))
	_house_lights()

func objective() -> String:
	return ""
