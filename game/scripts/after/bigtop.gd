extends AfterPart
## THE BIG TOP (docs/AFTER_HOURS.md, The Big Top): eight evenings in a circus tent on the pier, two bouts and a main event each, and the
## open ring behind them. This file is one evening from the curtain to the sheet. The guests are bt_<name>.gd (see bt_guest.gd), the
## house bt_show.gd / bt_applause.gd, the rules bt_rules.gd, the posters ui/bt_board.gd, the open ring bt_open.gd, the last evening
## bt_company.gd. Data and words: data/after/bigtop.json.
##
##   After.parts.bigtop.raise(1)                 evening 1 from its first bout
##   After.parts.bigtop.raise(1, 1)              GO ON: from its second bout
##   After.parts.bigtop.raise(1, 2, true)        ONLY THE GUEST: the main event by itself, and only that is paid (evening 8: raise(8, 1, true),
##                                               ONLY THE SECOND BOUT)
##   After.parts.bigtop.go_on()                  what was left open when the game was closed (book().run)
##   After.parts.bigtop.open_ring(6)             the open ring from round 6
##   After.parts.bigtop.program()                the posters
##   await After.parts.bigtop.ended              (for tests) the evening is over: true = won

signal ended(won: bool)

const BRAINS := {"duke": "duke", "rhea": "pikes", "lou": "pikes", "otto": "otto", "jett": "jett", "kowal": "kowal", "mae": "mae",
	"birdie": "birdie", "benny": "benny"}
const PATH := "res://scripts/after/bt_%s.gd"
const HOUSE := "res://scripts/after/bt_applause.gd"
const COMPANY := "res://scripts/after/bt_company.gd"
const MOOD := "show"
const CURTAIN := Vector2(640, 176)   # where the voice behind the curtain comes from
const STOOL := Vector2(330, 196)     # Benny in his corner
const AT_BOARD := Vector2(1090, 281)
const NO_OPEN := 9                   # the open ring counts as the ninth evening
const WARM := Color(1.0, 0.93, 0.78)
const GLOW := {"duke": Color("ff9a5c"), "rhea": Color("ffe25c"), "lou": Color("ffe25c"), "otto": Color("ffb03c"), "jett": Color("7fd6ff"),
	"kowal": Color("b9a0ff"), "mae": Color("ff8fc4"), "birdie": Color("ffd0a0"), "benny": Color("ff7a6a")}
const GATES := {"W": Vector2(322, 282), "E": Vector2(958, 282), "C": Vector2(640, 226)}

var show: BtShow
var state := ""                      # "" nothing runs, "curtain", "bout", "pause", "guest", "over"
var no := 0                          # which evening, 1 to 8, or 9 = the open ring
var bout := 0                        # 0 and 1 the bouts, 2 the main event
var only := false                    # ONLY THE GUEST: what was left out is not paid
var tries := 0                       # of this bout
var guests: Array = []               # BtGuest: the heads of those who stand in the ring for the main event
var company: BtCompany = null        # only in evening 8
var rules: Array = []                # BtRule: what this evening plays by
var men: Array = []                  # of this bout
var kept: Dictionary = {}            # the counters of the stars when this bout began
var given := 0.0                     # the share of a bar this evening has paid already: NOT TONIGHT pays, and AGAIN does not pay it twice
var victory := false                 # the evening is won, and not yet paid
var ring: BtOpen = null              # the open ring, while it runs
var blows := 0                       # of his without an answer, now and at the most
var top_blows := 0
var focus_no := 0                    # the poster somebody has asked for (the map of the lamps)
var _blow_t := 0
var _left: Dictionary = {}           # book().run when he goes on with it
var _spots: Array = []               # the follow lights
var _nuts: AfterThing = null
var _whistle: BrassWhistle = null    # the friend it brings, once an evening
var _leavers: Array = []             # beaten men on their way out
var _sum := 0
var _since := 0

# ---------------------------------------------------------------- one evening
func evening(i: int) -> Dictionary:
	var all: Array = own().get("evenings", [])
	return all[i - 1] if i >= 1 and i <= all.size() else {}

## Up with the curtain. `from`: 0, 1 the bouts, 2 the main event; alone = he chose to play only what is left from there.
func raise(i: int, from: int = 0, alone: bool = false) -> void:
	if evening(i).is_empty() or not After.start(self):
		_left = {}
		return
	_fresh(i, from, alone)
	var r := run
	if not await _black(r, _cast(0 if from < 2 else 2)):
		return
	_new_house()
	_take_place()
	await SceneFlow.fade_in(0.3)
	if mine(r):
		await _play(r)

## Where the last pause was: the browser has thrown the game away since.
func go_on() -> void:
	var was: Dictionary = left_open()
	if was.is_empty():
		return
	_left = was.duplicate(true)
	if int(was.no) == NO_OPEN:
		open_ring(int(was.get("from", 1)))
	else:
		raise(int(was.no), int(was.get("from", 0)), bool(was.get("alone", false)))

## What is left open, made safe: {} = nothing.
func left_open() -> Dictionary:
	var was = book().get("run")
	if not was is Dictionary or not (int(was.get("no", 0)) == NO_OPEN or not evening(int(was.get("no", 0))).is_empty()):
		return {}
	return was

func open_ring(from: int = 1) -> void:
	if not After.start(self):
		_left = {}
		return
	_fresh(NO_OPEN, 0, false)
	var r := run
	var o := BtOpen.new()
	o.name = "OpenRing"
	o.tent = self
	o.begin(from, _left)
	_left = {}                       # used up: AGAIN starts with empty hands
	if not await _black(r, o.faces()):
		o.free()
		return
	_new_house()
	ring = o
	add_child(o)
	_take_place()
	await SceneFlow.fade_in(0.3)
	if mine(r):
		await o.play(r)

func _fresh(i: int, from: int, alone: bool) -> void:
	run += 1
	no = i
	bout = from
	only = alone
	tries = 0
	kept = _left.get("stars", {}).duplicate()
	given = float(_left.get("given", 0.0))
	top_blows = int(_left.get("blows", 0))
	blows = 0
	victory = false
	state = "curtain"

## It gets dark, and behind the dark everything changes at once: the picture, the people, the song. False = he has left meanwhile.
func _black(r: int, come: Array) -> bool:
	if ring != null and is_instance_valid(ring):
		ring.queue_free()
	ring = null
	await SceneFlow.fade_out(0.3)
	if not mine(r):
		return false
	var room: Node = world.room
	_crew(false)
	_sweep()
	await room.change_cast(come)
	if not mine(r):
		return false
	Ahead.turn_to(_ahead())
	_empty_hands(true)
	_write()
	room.vis.set_mood(MOOD, 0.01)
	if no >= 2 and no <= 6:
		Audio.prepare_music("bigtop_drums")            # in the last third of the main event somebody drums along (callers.gd)
	_lights(true)
	world.play_room_music(0.4)
	return true

func plays() -> String:
	return "" if state == "" else ("bigtop_drums" if has("ah_drum_on") or After.parts.callers.sits_in else "bigtop")

## The sheets of this evening from bout `from` on: those of the bouts and of the guest, unpacked on black. The last evening has too many
## people for that and fetches them bout by bout; its company brings its own.
func _cast(from: int) -> Array:
	var ids: Array = ["tess"] if no == 8 else []
	for i in range(from, 2 if no != 8 else mini(from + 1, 2)):
		for row in evening(no).bouts[i]:
			if row is Array:
				var id := str(row[2].get("sprite", row[0]) if row.size() > 2 else row[0])
				if not id in ids:
					ids.append(id)
	if no != 8:
		ids.append_array(evening(no).get("guests", []))
	return ids

## What this evening shows and plays beside its sheets (core/ahead.gd): the house, the rules, the guests with what they do, and what its
## men carry. The open ring has everybody.
func _ahead() -> Array:
	var res: Array = Ahead.of("bigtop") + Ahead.of("bt_applause") + Ahead.of("bt_rules") + Ahead.of("bt_guest")
	var guests_: Array = evening(no).get("guests", [])
	if no == NO_OPEN or no == 8:
		guests_ = BRAINS.keys()
		res.append_array(Ahead.of("bt_open") if no == NO_OPEN else Ahead.of("bt_company"))
	for g in guests_:
		res.append_array(Ahead.of("bt_" + str(BRAINS.get(g, g))))
	var gangs: Array = own().get("open", []).map(func(b): return b.abc) if no == NO_OPEN else evening(no).get("bouts", [])
	for list in gangs:
		for row in list:
			var id := str(row[0] if row is Array else row)
			res.append_array(Ahead.foe(id).filter(func(e): return str(e).begins_with("weapon:")))
	return res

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

## Nico stands in the ring, fresh, with empty hands, and nothing of the last try lies about.
func _take_place() -> void:
	var room: Node = world.room
	_sweep()
	_empty_hands(false)
	var p: Player = room.player
	room.set_cutscene(false)
	p.at_rest()
	p.position = Vector2(700, 296)
	p.z = 0.0
	p.vz = 0.0
	p.facing = -1
	p.get_up(GameState.max_hp())
	p.set_state("idle")
	blows = 0
	if not room.trick.is_connected(_on_trick):
		room.trick.connect(_on_trick)
		room.nico_hit.connect(_on_nico_hit)
	dress(room)

## Foes, men on their way out, what they dropped (cash goes into his pocket), what flies, the bag of peanuts.
func _sweep() -> void:
	var room: Node = world.room
	clear_foes(room)
	for a in room.actors.duplicate():
		if a is Enemy and not a.ally:      # those who still lie there
			room.remove_actor(a)
	for x in _leavers:
		if is_instance_valid(x):
			room.remove_npc(x)
	_leavers = []
	for x in room.projectiles.duplicate():
		room.remove_projectile(x)
	for x in room.pickups.duplicate():
		if x.kind == "cash" and not x.collected:
			GameState.add_cash(x.amount)
		room.remove_pickup(x)
	if _nuts != null and is_instance_valid(_nuts):
		_nuts.gone()
	_nuts = null
	room.clear_lane_hazards()
	_hush()

## No bubble hangs over the sheet, or over the next try.
func _hush() -> void:
	for x in world.room.bubbles:
		if is_instance_valid(x):
			x.queue_free()

## What he holds goes to Benny (`keep`), who gives it back whichever way the evening ends; what he picked up in the ring stays there.
func _empty_hands(keep: bool) -> void:
	var p: Player = world.room.player
	if p.carried_actor != null:
		p.release_carried()
	if p.held == "":
		return
	if keep and not book().has("coat") and not Content.weapon(p.held).has("gentle"):
		book()["coat"] = [p.held, p.held_dur]
	p.held = ""
	p.weapon_spr.visible = false
	if p.state == "carry":
		p.set_state("idle")

func _coat_back(room: Node) -> void:
	var c = book().get("coat")
	book().erase("coat")
	if c is Array and c.size() == 2 and not Content.weapon(str(c[0])).is_empty() and room.player.held == "":
		room.player.equip_weapon(str(c[0]), int(c[1]))

## Birdie and Benny stand about while the house is lit. In the show she is a voice behind the curtain, and he sits on his stool.
func _crew(here: bool) -> void:
	var room: Node = world.room
	for row in room.enc.get("npcs", []):
		var n: NPC = room.find_npc(str(row.id))
		if here and n == null and GameState.check(str(row.get("requires", ""))):
			room.spawn_npc(str(row.id), str(row.get("sprite", row.id)), Vector2(float(row.x), float(row.y)), row)
		elif not here and n != null:
			room.remove_npc(n)

# ---------------------------------------------------------------- light
## A light that follows somebody: the picture (RoomVisuals.add_follow_light) goes where this goes.
class Spot extends Node2D:
	var who: Actor
	var dead := false
	var facing := 1
	var z := 0.0

	func _process(_d: float) -> void:
		if who != null and is_instance_valid(who) and who.is_inside_tree():
			position = who.position

func _lights(on: bool) -> void:
	var room: Node = world.room
	room.vis.set_darkness(num("lights", "dark", 0.7) if on else 1.0, 0.05)
	_spots_off(null)
	if on:
		spot(room.player, WARM)

func spot(who: Actor, col: Color) -> void:
	var s := Spot.new()
	s.who = who
	s.position = who.position
	world.room.add_child(s)
	world.room.vis.add_follow_light(s, num("lights", "r", 84.0), col, num("lights", "glow", 0.42), Vector2(0, 4), true)
	_spots.append(s)

## The light on `who` goes out, or on everybody (null).
func _spots_off(who: Actor) -> void:
	var stay: Array = []
	for s in _spots:
		if not is_instance_valid(s):
			continue
		if who != null and s.who != who:
			stay.append(s)
			continue
		for g in s.get_parent().vis.glows:
			if g.has("follow") and is_same(g.follow, s) and is_instance_valid(g.spr):
				g.spr.queue_free()
		s.get_parent().vis.glows = s.get_parent().vis.glows.filter(func(g): return not (g.has("follow") and is_same(g.follow, s)))
		s.queue_free()
	_spots = stay

## The crowd, as far as it is painted.
func crowd(act: String, then: String = "sit") -> void:
	for id in ["crowd_w", "crowd_e"]:
		world.room.vis.life.play(id, act, then)

func dress(room: Node) -> void:
	if state == "" or room.room_id != "bw_bigtop":
		return
	var curb: Array = own().get("lists", {}).get("ring", [344, 936])
	room.set_arena(float(curb[0]), float(curb[1]))
	room.lock_exits(true, str(own().get("sheet", {}).get("locked", "")))
	room.close_street()                  # nobody looks at the drums in the middle of a bout
	room.token_cap = 2

func _play(r: int) -> void:
	show.begin(kept)
	if _left.has("points"):
		show.points = float(_left.points)
	var hp := int(_left.get("hp", 0))
	if hp > 0:
		world.room.player.hp = mini(hp, world.room.player.max_hp)
	var going_on := not _left.is_empty()
	_left = {}
	set_rules(evening(no).get("rules", []))
	if company != null:
		company.begin()
	if tries == 0 and bout == 0 and not going_on:
		if not await _overture(r):
			return
		if company != null and not await company.opening(r):
			return
		await After.parts.callers.before_bout(world.room)      # she has forgotten to tell somebody something
		if not mine(r):
			return
	while mine(r) and bout < 2:
		if not await _bell(r):
			return
		state = "bout"
		if bout == 0 and tries == 0 and not going_on and no != 2 and GameState.has_prize("tuna"):      # Brenda (on the second evening Lou needs her)
			var at: Vector2 = world.room.player.position + Vector2(34, 12)
			world.room.spawn_weapon_pickup("tuna", world.room.clamp_ground(at), 0, 0.0)
		if company != null:
			company.bout(bout)
		if not await _bout(evening(no).bouts[bout], r):
			return
		if only and no == 8:
			await _won(r)
			return
		if not await _pause(r):
			return
	if mine(r):
		await _main_event(r)

## Lights, Birdie, the drum roll that is missing, and the card with the rule. Any button goes on to the next.
func _overture(r: int) -> bool:
	var seen: bool = _met(no) > 0
	crowd("clap")
	Audio.sfx("applause", -8.0)
	_ring_says(0)
	if not await tap_wait(2.4 if seen else 3.6, r):
		return false
	if not await _roll(r, seen):
		return false
	var p: Array = own().get("posters", {}).get("bt_%d" % no, ["", ""])
	return await rule_card(str(p[0]), str(own().get("cards", {}).get("bt_%d" % no, "")), r)

func _ring_says(i: int) -> void:
	var rows: Array = Content.bubbles.get("bt_e%d_ring" % no, [])
	if i < rows.size():
		behind(str(rows[i][1]))

## A voice behind the curtain.
func behind(text: String) -> void:
	world.room.call_from(CURTAIN, Story.format_text(text), reading(text) + 0.6)

## Nobody drums. From the second evening on Walter does it on the low notes. Once somebody sits there the roll comes, and nobody
## says a word about it.
func _roll(r: int, seen: bool) -> bool:
	var rows: Array = Content.bubbles.get("bt_roll", [])
	var which: Array = own().get("roll", {}).get(str(mini(no, 3)), [])
	if rows.is_empty() or which.is_empty():
		return mine(r)
	behind(str(rows[0][1]))
	if has("ah_drum_on"):
		Audio.sfx("drum_roll", -3.0, 0.0)
		world.room.vis.life.play("an_drummer", "play")
		return await tap_wait(3.0, r)
	if not await tap_wait(1.1, r):
		return false
	if no > 1:
		Audio.sfx("piano_run", -7.0, 0.0)
		world.room.vis.life.play("an_walter", "play")
		if not await tap_wait(1.0, r):
			return false
	if seen:
		return true
	for i in which.slice(1):
		var text := str(rows[i][1])
		if str(rows[i][0]) == "walter":
			world.room.call_from(Vector2(410, 172), text, reading(text))
		else:
			behind(text)
		if not await tap_wait(minf(reading(text), 2.0), r):
			return false
	return true

## BOUT 1. FIGHT! and the bell. After AGAIN only the last of it.
func _bell(r: int) -> bool:
	if tries == 0 and not only:
		_ring_says(bout + 1)
		word("BOUT %d" % (bout + 1))
		Audio.sfx("countdown_tick")
		if not await wait(world.room, 0.7) or not mine(r):
			return false
	bell()
	if tries == 0:
		show.air("open")
	return true

func bell() -> void:
	word("FIGHT!")
	Audio.sfx("striker_bell", -3.0, 0.0)

func word(text: String) -> void:
	world.room.big_word(text, Vector2(640, 132), 0.7)

## The last applause, a breath, and the evening is saved here: whoever closes the game now goes on from this place.
func _pause(r: int) -> bool:
	state = "pause"
	Audio.sfx("applause", -4.0)
	crowd("up", "clap")
	show.add(num("applause", "last_man", 10.0))
	_heal(num("pause", "heal", 0.3))
	bout += 1
	tries = 0
	kept = show.stars.duplicate()
	_note_run({"from": bout, "stars": kept, "given": given, "blows": top_blows, "alone": only})
	if not await wait(world.room, num("pause", "ticks", 150.0) / 60.0) or not mine(r):
		return false
	if no == 8:
		await world.room.change_cast(_cast(1) if bout == 1 else ["tess"])
	return mine(r)

## book().run: what GO ON goes on with.
func _note_run(d: Dictionary) -> void:
	var p: Player = world.room.player
	d.merge({"no": no, "tries": 0, "hp": p.hp, "points": roundi(show.points)})
	book()["run"] = d
	_write()

## Saves in the middle of the job. Whoever loads this stands on the beach before the tent, with everything he had.
func _write() -> void:
	_hat(no)
	var was := [GameState.room, GameState.spawn, GameState.hp]
	GameState.room = "bw_under"
	GameState.spawn = "door:bigtop"
	GameState.hp = GameState.max_hp()
	SaveService.save_game()
	GameState.room = was[0]
	GameState.spawn = was[1]
	GameState.hp = was[2]

## Waits, or until he presses something (not before 40 ticks): nobody has to hear a joke twice.
func tap_wait(sec: float, r: int, least: int = 40) -> bool:
	for i in int(sec * 60.0):
		if not mine(r) or not valid(world.room):
			return false
		while get_tree().paused:
			await get_tree().physics_frame
			if not mine(r):
				return false
		if i >= least and ["punch", "kick", "jump", "interact"].any(func(a): return Input.is_action_just_pressed(a)):
			break
		await get_tree().physics_frame
	return mine(r) and valid(world.room)

## The card with the rule of the evening.
func rule_card(title: String, sub: String = "", r: int = -1) -> bool:
	var c := BtBoard.RuleCard.new()
	c.title = title
	c.rule = sub
	c.under = world.hud.plate.get_global_rect()
	world.ui_layer.add_child(c)
	world.ui_layer.move_child(c, world.hud.get_index())      # it slides in behind his health
	Audio.sfx("cloth", -6.0)
	var ok := await tap_wait(num("pause", "card", 180.0) / 60.0, r if r >= 0 else run)
	if is_instance_valid(c):
		c.leave()
	return ok

func _heal(part: float) -> void:
	var p: Player = world.room.player
	p.hp = mini(p.max_hp, p.hp + int(p.max_hp * part))
	GameState.hp = p.hp
	After.prizes.sip(world.room)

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
		e.guard_chance *= num("men", "guard", 0.6)      # two raised guards at once are a wall for somebody who only kicks
		men.append(e)
		if tries == 0:
			_named_says(e, 0)
		if not await wait(world.room, 0.5) or not mine(r):
			return false
	return await until(world.room, func(): return not mine(r) or up().is_empty()) and mine(r)

## Tully, Brick, Little Ed and Mr. Tuck have something to say when they come in; Little Ed also when he has had enough.
func _named_says(who: Actor, i: int) -> void:
	var rows: Array = Content.bubbles.get("bt_gym", []).filter(func(row): return row[0] == who.display_name)
	if who.display_name == "Mr. Tuck":
		rows = Content.bubbles.get("bt_tuck", [])
	if i < rows.size():
		make_room(world.room, who)
		world.room.call_out(who, str(rows[i][1]), reading(str(rows[i][1])))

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
	if tries == 0:
		_ring_says(3)
		if not await tap_wait(1.6, r):
			return
	call_guests(evening(no).get("guests", []))
	if not await come_in(r):
		return
	if not await _hello(r) or not mine(r):
		return
	bell()
	state = "guest"
	for g in guests:
		if is_instance_valid(g.b):
			g.b.hold = false
	if not await until(world.room, func(): return not mine(r) or guests.all(func(g): return g.out)) or not mine(r):
		return
	state = "over"
	_stars()
	_win()
	_ring_is_empty()
	world.room.set_cutscene(true)
	for g in guests:
		if not await g.goodbye(r):
			return
	if _met(no) < 2:
		_meet(2)
		if not await say(world.room, "bt_e%d_bye%s" % [no, _new()]) or not mine(r):
			return
	world.room.set_cutscene(false)
	await _won(r)

## Both sisters at once, not one after the other.
func come_in(r: int) -> bool:
	world.room.vis.life.play("curtain", "bulge", "breathe")
	Audio.sfx("cloth", -4.0)
	var there: Array = []
	for g in guests:
		spot(g.b, GLOW.get(g.id, WARM))
		(func(): there.append(await g.enter(r))).call()
	await until(world.room, func(): return not mine(r) or there.size() >= guests.size(), 8.0)
	if not mine(r):
		return false
	if there.size() < guests.size():       # whatever held them up: they stand where they belong, and the evening goes on
		push_warning("a guest of evening %d did not come through the curtain" % no)
		for g in guests.filter(func(g): return is_instance_valid(g.b)):
			g.b.position.y = 264.0
			g.b.modulate.a = 1.0
	return true

## The first time they talk, later there is one line of theirs.
func _hello(r: int) -> bool:
	if _met(no) < 1:
		_meet(1)
		if not await tap_wait(1.7, r, 20):      # the card with the name has its moment first
			return false
		world.room.call_from(CURTAIN, "")
		world.room.set_cutscene(true)
		var ok := await say(world.room, "bt_e%d_hello%s" % [no, _new()])
		if ok and mine(r):
			world.room.set_cutscene(false)
		return ok
	greet()
	return mine(r)

## The last row of their bubbles is the greeting for whoever knows them.
func greet() -> void:
	var rows: Array = Content.bubbles.get("bt_" + str(BRAINS.get(guests[0].id, guests[0].id)), [])
	if rows.is_empty():
		return
	for g in guests:
		if g.id == str(rows[-1][0]):
			make_room(world.room, g.b)
			world.room.call_out(g.b, Story.format_text(str(rows[-1][1])), 2.2)

## Mae talks differently to somebody who never got as far as her on the ladder.
func _new() -> String:
	return "_new" if no == 6 and not has("ladder_champion") else ""

## How well he knows the guest of evening i: 0 never met, 1 has said hello, 2 has shaken hands.
func _met(i: int) -> int:
	return int(book().met.get(str(i), 0)) if book().get("met") is Dictionary else 0

func _meet(how: int) -> void:
	if not book().get("met") is Dictionary:
		book()["met"] = {}
	book().met[str(no)] = how

## They come through the curtain, and their bar stands there. They do nothing yet (hold) while the state is "hello".
func call_guests(ids: Array, share: float = 1.0) -> void:
	guests = []
	var bodies: Array = []
	for i in ids.size():
		var b := guest(str(ids[i]), Vector2(640 + (i - (ids.size() - 1) * 0.5) * 70.0, 226), share)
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
	var curb: Array = own().get("lists", {}).get("ring", [344, 936])
	var edge := float(curb[0] if side < 0 else curb[1])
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
	who.position.x = clampf(who.position.x, float(curb[0]) + 20.0, float(curb[1]) - 20.0)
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
	if company == null:              # in the last evening it is only over when Benny says so
		show.air("win")
	_stars()
	_spots_off(g.b)
	if g.b.is_inside_tree():
		g.b.invuln = 100000
		g.b.lie_time = 70
		g.b.set_state("knockdown")

func tick(room: Node) -> void:
	_see_out(room)
	if _whistle == null and GameState.has_prize("brass_whistle"):
		_whistle = BrassWhistle.new(self, "boardwalk")
	if _whistle != null:
		_whistle.tick(room, not fighting())
	if not fighting():
		return
	_stars()
	_stands_still(room)
	if _blow_t > 0:
		_blow_t -= 1
		if _blow_t == 0:
			blows = 0
	if _nuts != null and is_instance_valid(_nuts) and absf(_nuts.position.x - room.player.position.x) < 20.0 and absf(_nuts.position.y - room.player.position.y) < 14.0:
		_eat()
	if ring != null:
		ring.tick()
	if show != null:
		show.tick()
	for x in rules:
		if not x.resting:
			x.tick()
	if company != null:
		company.tick()

# ---- what is counted
func _on_trick(_what: String, target: Node, result: String, _floored: bool) -> void:
	if not fighting() or not result in ["hit", "armor"] or not target is Enemy:
		return
	blows += 1
	_blow_t = 100
	top_blows = maxi(top_blows, blows)

func _on_nico_hit(_who: Actor, result: String, _floored: bool, _blow: Dictionary) -> void:
	if result == "hit":
		blows = 0

func star(k: String) -> bool:
	return has("bt_%d%s" % [no, k])

## The second and the third star are his the moment he has earned them, even on an evening he loses.
func _stars() -> void:
	if show == null or evening(no).is_empty():
		return
	for k in ["b", "c"]:
		var want: Array = evening(no).get(k, [])
		if want.size() == 2 and not star(k) and int(show.stars.get(want[0], 0)) >= int(want[1]):
			flag("bt_%d%s" % [no, k])
			Audio.sfx("quest_complete", -4.0)
			world.toast(str(own().get("stars", {}).get("bt_%d%s" % [no, k], "")) + "!", UIKit.MUSTARD)
			_write()

func won(i: int) -> bool:
	return has("bt_%da" % i) or GameState.check("lamp:bt_%da" % i)

## Whoever has all three stars of an evening gets the hat of its guest, there and then (_write asks, wherever a star is written down): it
## hangs on the tree on the Midway, and the guest has a line about it on the sheet of that evening ("hat" and "gives" in the data).
var _gave := 0                       # the evening whose hat he got tonight

func _hat(i: int) -> void:
	var id := str(evening(i).get("hat", ""))
	if id == "" or GameState.has_prize(id) or not ["a", "b", "c"].all(func(k): return has("bt_%d%s" % [i, k])):
		return
	_gave = i
	After.prizes.give(id)
	world.toast(short("bt_hat", str(After.prizes.prize(id).name)), UIKit.MUSTARD)

## The first star, and nothing is left open any more. Before the first word, so whoever skips it or closes the game has it.
func _win() -> void:
	victory = true
	flag("bt_%da" % no)
	book().erase("run")
	book()["owed"] = _purse()
	_write()

## What a won evening brings. The sheet pays it; until then it stands in the book, and whoever closes the game on the handshake or the bow
## has it when he comes back.
func _purse() -> Dictionary:
	return {"xp": int(GameState.xp_needed(GameState.level) * _share() * GameState.ng_mult("reward")),
		"cash": 0 if only else int(num("pay", "cash_8" if no == 8 else "cash", 90.0) * (1.0 + GameState.level / 20.0)),
		"tickets": 0 if only else int(num("pay", "tickets_8" if no == 8 else "tickets", 6.0))}

# ---- people on their way out
## A man who is out sits up after a while and walks to the nearer gap. He wears the sheet he wore, so nothing is loaded.
class Leaver extends NPC:
	var way: Array = []
	var pace := 90.0
	var gone := false

	func think() -> void:
		vel = Vector2.ZERO
		if lying or not state in ["idle", "walk"]:
			return
		if way.is_empty():
			modulate.a = maxf(0.0, modulate.a - 0.05)
			gone = modulate.a <= 0.0
			return
		var d: Vector2 = way[0] - position
		if d.length() < 3.0:
			way.pop_front()
			return
		scripted_anim = "walk"
		if absf(d.x) > 1.0:
			facing = 1 if d.x > 0.0 else -1
		position += d.normalized() * minf(d.length(), pace / 60.0)

## He leaves the fight for good; `way` = the places he goes to, the nearest gap when it is empty. `lies` = ticks until he gets up.
func send_out(e: Enemy, lies: int = 1, way: Array = []) -> void:
	var room: Node = world.room
	var n: Leaver = room.spawn_npc("bt_out", e.char_id, e.position, {"body": Leaver, "talk": false, "facing": e.facing})
	n.display_name = e.display_name
	n.max_hp = 10
	n.hp = 10
	if e.hat != "":
		n.wear_hat(e.hat, e.hat_size)
	n.way = way
	if way.is_empty():
		var side := -1 if e.position.x < 640.0 else 1
		n.way = [Vector2(640 + side * 286.0, 282 + randf_range(-10, 10)), Vector2(640 + side * 344.0, 282)]
	if lies > 0:
		n.set_state("knockdown")
		n.lying = true
		n.lie_time = lies
	_leavers.append(n)
	room.remove_actor(e)
	if n.display_name == "Little Ed" and way.is_empty():
		_named_says(n, 1)

func _see_out(room: Node) -> void:
	for e in men:
		if is_instance_valid(e) and e.dead and e.state == "dead" and e.state_t >= 60 and room.actors.has(e):
			send_out(e)
	for x in _leavers:
		if is_instance_valid(x) and x.gone:
			room.remove_npc(x)
	_leavers = _leavers.filter(func(x): return is_instance_valid(x) and not x.gone)

## Nobody can hang up a bout: after 20 seconds without a blow they walk in again, after a minute the furthest has gone home.
func _stands_still(room: Node) -> void:
	var here := up()
	var now := int(room.player.hp)
	for e in here:
		now += 100000 + int(e.hp)
	_since = 0 if now != _sum or here.is_empty() else _since + 1
	_sum = now
	if _since >= int(Content.tune("after", "gone", 3600.0)):
		_since = 0
		here.sort_custom(func(a, b): return absf(a.position.x - room.player.position.x) > absf(b.position.x - room.player.position.x))
		send_out(here[0], 0)
	elif _since > 0 and _since % int(Content.tune("after", "still", 1200.0)) == 0:
		for e in here:
			e.start_afresh()

# ---- the end of an evening
func _won(r: int) -> void:
	state = "over"
	_stars()
	_win()
	_ring_is_empty()
	Audio.sfx("crowd_cheer", -4.0)
	crowd("up", "clap")
	if not await wait(world.room, 1.0) or not mine(r):
		return
	if not (only and no == 8) and not await _meanwhile(r):
		return
	var said := await _sheet(true)
	_done(said, true)

## Something may go on between the people here after a main event (story.gd), before the lights go up.
func _meanwhile(r: int) -> bool:
	var s: Node = After.parts.get("story")
	if s != null and s.has_method("after_bout"):
		if (company != null or not guests.is_empty()) and s._first(s.own().get("after_bout", []), 1) != "":      # nobody whom he has just beaten stands about in it, and the last evening fills the ring
			await dark(true, 0.4)
			if not mine(r) or not valid(world.room):
				return false
			_send_company_home()
			_sweep()
			_spots_off(null)
			spot(world.room.player, WARM)
			await dark(false, 0.3)
			if not mine(r) or not valid(world.room):
				return false
		await s.after_bout(world.room)
	return mine(r) and valid(world.room)

## No fight any more: the bar goes, whoever still stands goes with the others.
func _ring_is_empty() -> void:
	var room: Node = world.room
	room.boss_active = false
	room.boss_actors.clear()
	room.clear_lane_hazards()
	world.boss_bar(null)
	for e in up():
		send_out(e, 0)

## Everybody stops where he stands: Nico is down, and nobody wants to hurt him.
func _halt() -> void:
	for a in world.room.actors:
		if a is Enemy and not a.dead:
			a.hold = true
	world.room.clear_lane_hazards()
	world.room.boss_active = false
	world.room.boss_actors.clear()
	world.boss_bar(null)

## What the evening is worth so far, as a share of a bar, without what it has paid already.
func _share() -> float:
	var list: Array = own().get("lists", {}).get("xp_8" if no == 8 else "xp", [0.06, 0.08, 0.16])
	var sum := 0.0
	if only:
		sum = float(list[1 if no == 8 else 2]) if victory else 0.0
	else:
		for i in (3 if victory else mini(bout, 3)):
			sum += float(list[i])
	return maxf(0.0, sum * (1.0 if victory else num("pay", "given_up", 0.5)) - given)

func _xp(share: float) -> int:
	given += share
	var open_: Dictionary = left_open()
	if int(open_.get("no", 0)) == no:      # whoever closes the game on the sheet and goes on has had this already
		open_["given"] = maxf(float(open_.get("given", 0.0)), given)
	return int(GameState.xp_needed(GameState.level) * share * GameState.ng_mult("reward"))

func _sheet(won_it: bool) -> String:
	_hush()
	book().erase("owed")
	var purse := _purse()
	var s: Dictionary = own().get("sheet", {})
	var stars: Dictionary = own().get("stars", {})
	var n := int(show.stars.get("bravo", 0))
	var best: Dictionary = book().get("best") if book().get("best") is Dictionary else {}
	var was: Array = best.get(str(no), [0, 0])
	best[str(no)] = [maxi(n, int(was[0])), maxi(top_blows, int(was[1]))]
	book()["best"] = best
	var res := {"title": str(s.get("won" if won_it else "lost", "")),
		"sub": str(own().get("posters", {}).get("bt_%d" % no, [""])[0]) if won_it else str(s.get("lost_sub", "")), "lost": not won_it, "star": true,
		"marks": [[str(stars.get("bt_a", "")), star("a")], [str(stars.get("bt_%db" % no, "")), star("b")], [str(stars.get("bt_%dc" % no, "")), star("c")]],
		"for": "the evening", "xp": _xp(_share()),
		"cash": purse.cash if won_it else 0, "tickets": purse.tickets if won_it else 0,
		"rows": [["BRAVOS  %d" % n, "Best run of blows  %d" % top_blows]],
		"go": [str(s.get("next" if won_it else "again", "")), "next" if won_it else "again"],
		"stay": [str(s.get("stay" if won_it else "enough", "")), "stay"]}
	if won_it:
		if no == 8:
			res.go[0] = str(own().get("posters", {}).get("bt_open_ring", [""])[0])
		res["more"] = [str(own().get("board", {}).get("second_only" if no == 8 else "guest_only", "")), "only"]
	if _gave == no:
		res["quote"] = evening(no).get("gives", [])
	_gave = 0
	victory = false
	return await After.finish(self, res, ["next", "again", "only", "stay"])

func _done(said: String, won_it: bool) -> void:
	ended.emit(won_it)
	if said == "again":
		_again()
	elif said == "only":
		raise(no, 1 if no == 8 else 2, true)
	elif said == "next" and no == 8:
		open_ring(1)
	elif said == "next" and not evening(no + 1).is_empty():
		raise(no + 1)
	else:
		_house_lights()

## The lights go up: he stands at the board, everybody is back in his place, and what he held is in his hand again.
## Tess at her desk, Benny on his stool and Walter at the piano are painted in the picture of the show. Whoever steps into the ring
## leaves an empty place behind.
const PLACES := {"tess": "desk_empty", "benny": "stool_empty", "walter": "stand_empty"}

func painted(who: String, there: bool) -> void:
	var r: Node = world.room if world != null else null
	if not is_instance_valid(r) or r.vis == null:
		return
	r.vis.show_state(PLACES[who], not there, true)
	if r.vis.life != null:
		for x in r.vis.life.reels:
			if x.name == "an_" + who and is_instance_valid(x.spr):
				x.spr.visible = there

func _house_lights() -> void:
	run += 1
	var r := run
	state = "over"
	book().erase("run")
	await SceneFlow.fade_out(0.25)
	if not mine(r):
		return
	_clear()
	var room: Node = world.room
	if valid(room):
		_sweep()
		_empty_hands(false)
		_coat_back(room)
		_lights(false)
		room.set_cutscene(false)
		room.vis.set_mood("", 0.01)
		room.player.position = AT_BOARD
		room.player.facing = 1
		room.player.get_up(GameState.max_hp())
		room.player.set_state("idle")
	After.over(self)
	if valid(room):
		_crew(true)
		room.vis.refresh_state(0.01)
		world.play_room_music(0.6)
		world.autosave()
	await SceneFlow.fade_in(0.25)

func _clear() -> void:
	state = ""
	guests = []
	if _whistle != null:
		_whistle.gone()
	_whistle = null
	var room: Node = world.room if world != null and is_instance_valid(world) else null
	if valid(room):
		_ring_is_empty()
		clear_foes(room)
	men = []
	set_rules([])
	_send_company_home()
	if ring != null and is_instance_valid(ring):
		ring.queue_free()
	ring = null
	if show != null and is_instance_valid(show):
		show.leave()
		show.queue_free()
	show = null

# ---------------------------------------------------------------- losing
## Nobody is left who could have beaten him: a bout, a round, a guest or the whole evening is won, whatever became of him meanwhile.
func _is_his() -> bool:
	return victory or state == "pause" or (ring != null and state == "over") \
			or (company != null and state == "guest" and guests.all(func(g): return g.out))

func knocked_out(room: Node) -> bool:
	if company != null and state == "guest" and await company.fallen():
		return true
	if _is_his():                    # the last of them went down in the same moment: it is won, and he gets up for it
		get_up(room, maxf(num("pause", "heal", 0.3), float(room.player.hp) / GameState.max_hp()))
		return true
	run += 1
	var r := run
	state = "over"
	_halt()
	Audio.sfx("striker_bell", -3.0, 0.0)
	Audio.sfx("crowd_ooh", -3.0, 0.0)
	crowd("sit")
	if not await wait(room, 0.7) or not mine(r):
		return true
	Audio.sfx("applause", -3.0)
	crowd("clap")
	if not await wait(room, 0.8) or not mine(r):
		return true
	if ring != null:
		await ring.over("out", r)
		return true
	var said := await _sheet(false)
	get_up(room)
	_done.call_deferred(said, false)
	return true

## AGAIN: the bout he fell in, fresh. The lights blink once. From the button to the bell under two seconds.
func _again() -> void:
	if ring != null:
		open_ring(ring.from)
		return
	run += 1
	var r := run
	tries += 1
	state = "curtain"
	guests = []
	_spots_off(null)
	_take_place()
	men = []
	spot(world.room.player, WARM)
	world.room.vis.set_darkness(0.25, 0.1)
	Audio.sfx("lamp_off", -8.0)
	if not await wait(world.room, 0.25) or not mine(r):
		return
	world.room.vis.set_darkness(num("lights", "dark", 0.7), 0.1)
	Audio.sfx("lamp_on", -8.0)
	_help()
	if await wait(world.room, 0.25) and mine(r):
		await _play(r)

## From the second try on the front row sends peanuts, from the third Benny knows something.
func _help() -> void:
	var at: Array = own().get("lists", {}).get("star", [640, 281])
	_nuts = AfterThing.put(world.room, "peanuts", Vector2(float(at[0]), float(at[1])), {"size": Vector2(12, 16), "color": Color("c9823c"), "hit": func(_who): _eat()})
	if tries == 1:
		behind(str(Content.bubbles.get("bt_lost_peanuts", [["", ""]])[0][1]))
	var tips: Array = Content.lines("bt_tips")
	if tries >= 2 and no <= tips.size():
		world.room.call_from(STOOL, str(tips[no - 1][2]), 4.5)

func _eat() -> void:
	if _nuts == null or not is_instance_valid(_nuts):
		return
	_nuts.gone()
	_nuts = null
	var p: Player = world.room.player
	var n := int(p.max_hp * num("gift", "peanuts", 0.2))
	p.hp = mini(p.max_hp, p.hp + n)
	Audio.sfx("eat", -4.0)
	world.room.float_text(p.position + Vector2(0, -50), "+%d HP" % n, UIKit.CASHC)

func dropped() -> void:
	state = ""
	_gave = 0                       # another game may be opened now, and nobody gave him a hat there
	_left = {}
	men = []
	guests = []
	_leavers = []
	_spots = []
	_nuts = null
	for x in rules:
		if is_instance_valid(x):
			x.queue_free()
	rules = []
	if company != null and is_instance_valid(company):
		company.queue_free()
	company = null
	if ring != null and is_instance_valid(ring):
		ring.queue_free()
	ring = null
	if show != null and is_instance_valid(show):
		show.queue_free()
	show = null

## Nothing, once it is over: whoever lives here may have a word with him before the sheet comes, and that is no evening to give up.
func quit_word() -> String:
	return "" if state == "over" else str(own().get("sheet", {}).get("leave", ""))

## CALL IT A NIGHT, from the pause menu: half of what he has won, and the lights go up.
func give_up() -> void:
	run += 1
	if valid(world.room) and is_instance_valid(world.room.player):
		world.room.player.get_up(maxi(1, world.room.player.hp))
	var res: Dictionary = ring.pay("out") if ring != null else (_purse() if victory else {"xp": _xp(_share())})
	book().erase("owed")
	victory = false
	Pay.give(res)
	if int(res.get("xp", 0)) > 0:
		world.toast("+%d XP" % int(res.xp), UIKit.XPC)
	_house_lights()

func objective() -> String:
	var room: Node = world.room if world != null and is_instance_valid(world) else null
	if not valid(room) or room.room_id != "bw_bigtop" or not GameState.check("gate:bigtop"):
		return ""
	if state != "":
		return str(own().get("posters", {}).get("bt_open_ring" if no == NO_OPEN else "bt_%d" % no, [""])[0])
	return short("bt_goal").replace("{name}", str(own().get("posters", {}).get("bt_%d" % due_no(), [""])[0])) if due_no() <= 8 and not won(due_no()) else ""

# ---------------------------------------------------------------- before the show
## What he held when the browser closed on him is at the cloakroom. The songs of the show are unpacked while the screen is black.
func enter(room: Node) -> void:
	if After.job == null and book().has("coat"):
		_coat_back(room)
	if After.job == null and book().has("owed"):
		var res = book().owed
		book().erase("owed")
		if res is Dictionary:
			Pay.give(res)
			world.toast("+%d XP" % int(res.get("xp", 0)), UIKit.XPC)
	if room.room_id == "bw_bigtop":
		Audio.prepare_music("bigtop_drums" if has("ah_drum_on") else "bigtop")

func open_no(i: int) -> bool:
	return i == 1 or won(i - 1)

## The first evening he has not won; then the first with a star missing; then the open ring.
func due_no() -> int:
	for i in range(1, 9):
		if not won(i):
			return i
	for i in range(1, 9):
		if not has("bt_%db" % i) or not has("bt_%dc" % i):
			return i
	return NO_OPEN

func stars_of(i: int) -> Array:
	return [won(i), has("bt_%db" % i), has("bt_%dc" % i)]

func star_count() -> int:
	var n := 0
	for i in range(1, 9):
		n += stars_of(i).count(true)
	return n

## The posters, and what he picks from them.
func program(focus: int = 0) -> void:
	var room: Node = world.room
	if After.job != null or not valid(room) or room.room_id != "bw_bigtop" or world.top_menu() != null:
		return
	var at := focus if focus > 0 else focus_no
	focus_no = 0
	var what: Dictionary = await BtBoard.choose(world, self, at if at > 0 else due_no())
	if what.is_empty() or not valid(room):
		return
	if Courier.active():
		await say(room, "bt_busy")
		return
	if After.why_not() != "":
		world.toast(After.why_not())
		return
	match str(what.do):
		"go_on": go_on()
		"open": open_ring(int(what.from))
		_: raise(int(what.no), int(what.get("from", 0)), bool(what.get("alone", false)))

func bt_first(room: Node) -> void:
	flag("bt_met")
	save()
	if await say(room, "bt_first"):
		program.call_deferred(1)

func use_bt_board(_room: Node, _prop: Prop) -> void:
	program.call_deferred()

func talk_birdie(room: Node, _npc: NPC) -> bool:
	if room.room_id != "bw_bigtop":
		return false
	program.call_deferred()
	return true

## The first time he has something to say about the ladder, whatever became of it; then he has his shop here.
func talk_benny(room: Node, npc: NPC) -> bool:
	if room.room_id != "bw_bigtop":
		return false
	if not book().has("benny"):
		book()["benny"] = 1
		var how := "champ" if has("ladder_champion") else ("part" if int(GameState.stats.get("ladder_best", 0)) > 0 else "none")
		return await say(room, "bt_benny_" + how) or true
	await Story._shopkeeper(room, npc)
	return true

func use_bt_tess(room: Node, _prop: Prop) -> void:
	room.vis.life.play("an_tess", "talk", "listen")
	await _look(room, "bt_tess")

func use_bt_walter(room: Node, _prop: Prop) -> void:
	await _look(room, "bt_walter")

func _look(_room: Node, id: String) -> void:
	for row in Content.looks.get(id, []):
		if GameState.check(str(row[0])):
			await Story._say(str(row[1]))
			return

## From the map of the lamps: into the tent, to the poster of that star. Without the tent the way leads to the next step towards it.
func lamp_way(lamp: Dictionary) -> Dictionary:
	var bus: Node = After.lamps
	if not GameState.check("gate:bigtop"):
		var story: Node = After.parts.story
		if not GameState.check("ah:tent"):
			return story.step_way("!ah:tent", ["bw_carousel", 1060])
		if GameState.check("quest:harold3=step1"):      # she has found it, and there is no pianist: Tess knows where he is
			return story.step_way("!bt_open", ["bw_carousel", 940])
		return story.step_way("!bt_open", ["up_lobby", 1180] if GameState.check("quest:harold3") else ["oq_kettle", 1030])
	var i := clampi(int(str(lamp.id).substr(3, 1)), 1, 8)
	var words := str(own().get("stars", {}).get(str(lamp.id), ""))      # what the star is for; the list only counts them
	var says := short("bt_next", due_no()) if not open_no(i) else ("%s %s." % [lamp.hint, words] if words != "" else str(lamp.hint))
	return {"text": bus.by_bus("bw_bigtop"), "says": says, "do": func():
		focus_no = i if open_no(i) else due_no()
		if world.room.room_id == "bw_bigtop":
			world.close_all_menus()
			program.call_deferred()
		else:
			bus.bus("bw_bigtop", int(AT_BOARD.x))}

func pause_card() -> Dictionary:
	if not GameState.check("gate:bigtop"):
		return {}
	var here: bool = valid(world.room) and world.room.room_id == "bw_bigtop"
	return {"text": "The Big Top", "sub": "%d of 24 stars" % star_count() + After.lamps.fare_word("  ·  bus $%d", "bw_bigtop"), "off": After.why_not() != "" or not After.lamps.can_pay("bw_bigtop"), "do": func():
		if here:
			world.close_all_menus()
			program.call_deferred()
		else:
			After.lamps.bus("bw_bigtop", int(AT_BOARD.x))}
