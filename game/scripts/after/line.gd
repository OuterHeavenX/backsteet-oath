extends AfterPart
## LINE 4 TO THE SEA (docs/AFTER_HOURS.md, Line 4): under the harbor, station by station. A service goes from the landing to the sea:
## three doors, a stop, three doors .. a platform, the tube. This file is one service from the start to the sheet: who stands where, what
## it was worth, what is saved. The stops are stop_<id>.gd (see line_stop.gd), the platforms platform_<room>.gd, the inspectors' minute
## core/punctual.gd, the guardians boss_porter/signals/crisp/arthur.gd; the hands of doors are line_doors.gd, the bag line_bag.gd, the
## board and the three cards at the tube ui/line_board.gd and ui/line_cards.gd. Data and words: data/after/line.json, the figures in
## data/after/inspectors.json.
##
##   After.parts.line.open_board()                      where to begin, and how hot
##   After.parts.line.begin("landing", 0)               a service at once: "landing" or a station that is amber or green
##
## One piece by itself, without doors, bag and records:
##   After.parts.line.play_stop("check", {"sec": 2, "part": "B"})        or {"room": "sx_salt"}: on that platform
##   After.parts.line.play_platform("sx_salt", "guardian", {"sec": 1})   rush, dodgers, drill, quiet, guardian, guard: see line_platform.gd
##   await After.parts.line.stopped                 (for tests) a stop or a platform is over: what it was worth, {} = lost
##   await After.parts.line.home                    (for tests) a service is over and its sheet closed: {how, xp, cash, tickets, depth}
##
## The book. line = the service that runs, saved at every hand of doors, on entering a station, after its platform and after the tube:
##   on from sec stop seed hand took used bag through hp bun heat wish            step ("doors", "platform", "cards")  part  kinds  gangs
##   road (CLEAR ROAD)  out (kinds dealt)  mail (section)  letters (section of the last one, how many)  rec (LineRecords.state)  sent  hat
##   party  depth  kind (of the platform)  guard quiet (had one)  last (platforms by station)  hot (the heat chosen last)  whistle (blown)
##   brenda (she has lain there)
##   leave (see _landed())
## line_ever = for good: services depth bag heat late lost heard seen labels asleep tel wish wish_no; post = which of the four places have
##   given their letter

signal stopped(worth: Dictionary)
signal home(result: Dictionary)

const STOP := "res://scripts/after/stop_%s.gd"
const PLATFORM := "res://scripts/after/platform_%s.gd"
const PART_X := {"A": 60.0, "B": 760.0}
const PLATFORM_X := {"sx_salt": 390.0, "sx_canal": 570.0, "sx_kettle": 430.0, "sx_sea": 770.0}
const BENCH := Vector2(604, 222)
const TUBE := 128.0
const LETTERS := ["tea", "lost", "senior", "hush"]          # where a letter lies besides the sacks

var stop: LineStop = null
var sec := 1
var heat := 0
var records := LineRecords.new()
var watch := Punctual.new()
var bag := LineBag.new()
var doors := LineDoors.new()
var wishes := LineWishes.new(self)
var service := false                 # a whole service runs, not a single stop
var step := ""                       # "record", "doors", "stop", "platform", "cards", "home"
var signs: LineDoors.Signs = null
var show_: LineBag.Hud = null
var _kinds: Array = ["brawler", "flanker", "blocker", "thrower"]      # the four kinds of inspectors of this section
var _gangs: Array = ["rats", "saints"]                                # its two gangs, if it has dodgers
var _black: CanvasLayer = null
var _saving := false
var _back := false                   # a closed game goes on in this room
var _loaded := ""                    # the room a saved game has just been loaded in
var _west := 0                       # ticks he has been pushing into the mouth of the tunnel
var _whistle: BrassWhistle = null    # the friend it brings, once in a service
var up := {}                         # {xp, cash, tickets} the tube has paid on the way: the sheet at the end names it too

func _ready() -> void:
	records.line = self
	bag.line = self
	doors.line = self
	records.heard.connect(func(_id: String, count: int):       # twelve of the twenty light a lamp
		if count >= 12:
			GameState.set_flag("sx_records"))

func words(key: String) -> String:
	return str(own().get("words", {}).get(key, key))

func ever() -> Dictionary:
	return book("line_ever")

# ---------------------------------------------------------------- what the stops ask
## Opening Day is over: the roles have turned round, and own.stops.<id>.day says what a sign says now.
func day() -> bool:
	return GameState.has_flag("sx_day")

## This section is full of people without a ticket, from two old gangs, instead of inspectors who practice: after Opening Day every
## other one.
func dodging() -> bool:
	return day() and sec % 2 == 1

## One of the twelve letters lies in this stop (in the sack of THE MAIL as long as any are missing; in the tea urn, a pocket, a coat, a
## sleeper's coat once each): show the envelope, and say so in the result. One in a section, two in a service.
func letter_in(id: String) -> bool:
	if not letters_missing() or id != "mail" and (not id in LETTERS or id in ever().get("post", [])):
		return false
	var had: Array = book().get("letters", [0, 0])
	return not service or (int(had[0]) != sec and int(had[1]) < 2)

## Some of the twelve still lie about on the line, and he has seen the car they come from.
func letters_missing() -> bool:
	var story: Node = After.parts.get("story")
	return GameState.check("ah:canal") and story != null and int(story.next_letter()) > 0

## Who is lost next (a row of own.lost); when everybody has been found, one of them again: they do get lost.
func lost_next() -> Dictionary:
	var all: Array = own().get("lost", []).filter(func(l): return GameState.check(str(l.get("req", ""))))
	var found: Array = book("line_ever").get("lost", [])
	var left := all.filter(func(l): return not l.id in found)
	return left[0] if not left.is_empty() else all[randi() % all.size()]

## A hat out of a box: whoever is hit by one wears it, Nico until the next station.
func wear(who_: Actor, hat: String) -> void:
	who_.wear_hat(hat)
	if service and who_ is Player:
		if not book().has("hat"):
			toast("sx_hat")
		book()["hat"] = hat

## `count` fighters for this section: inspectors of the four kinds it has drawn, or people of its two gangs, in turn.
func who(count: int, heavies: int = 1) -> Array:
	var res: Array = []
	if dodging():
		for i in count:
			res.append("%s_%s" % [_gangs[i % 2], ["brawler", "flanker", "weapon"][(i / 2) % 3]])
		return res
	for i in 60:
		var k: String = _kinds[i % _kinds.size()]
		if res.size() >= count:
			break
		if (k == "heavy" and res.count("insp_heavy") >= heavies) or (k == "thrower" and res.count("insp_thrower") >= 2):
			continue
		res.append("insp_" + k)
	return res

func crew(section: int, hot: int) -> int:
	return mini(int(num("crew", "max", 6.0)), int(num("crew", "base", 3.0)) + (1 if section >= 2 else 0) + (1 if section >= 5 else 0) + (1 if hot >= 4 else 0))

func strength(hot: int) -> Dictionary:
	var p := Pay.foes(int(Content.enemies.district_tier.get("sea_line", 5)), hot)
	return {"tier": p.tier, "hp_mult": p.hp, "power_mult": p.power, "drops": []}

func has_record(id: String) -> bool:
	return records.has(id)

## A foe of this stop has an errand of its own: the stop knows what it means (AfterPiece.errand).
func errand_stop(_room: Node, e: Enemy, event: String, i: int) -> void:
	if stop != null and is_instance_valid(stop):
		stop.errand(e, event, i)

# ---------------------------------------------------------------- one stop, one platform
func play_stop(id: String, o: Dictionary = {}) -> void:
	var where := str(o.get("room", "sx_bore"))
	await _alone(_stop_of(id, where, str(o.get("part", "A"))), where, o)

## The platform of a station; `kind` as in line_platform.gd. He comes out of the tunnel in the east.
func play_platform(where: String, kind: String, o: Dictionary = {}) -> void:
	await _alone(_platform_of(where, kind), where, o)

func _stop_of(id: String, where: String, part_name: String) -> LineStop:
	var s: LineStop = load(STOP % (id if ResourceLoader.exists(STOP % id) else "check")).new()
	s.id = id
	s.part_name = "P" if where != "sx_bore" else part_name
	s.ox = PLATFORM_X.get(where, PART_X.get(part_name, 60.0))
	return s

func _platform_of(where: String, kind: String) -> LinePlatform:
	var own_rule := PLATFORM % where
	var p: LinePlatform = load(own_rule).new() if ResourceLoader.exists(own_rule) else LinePlatform.new()
	p.id = kind
	p.kind = kind
	p.part_name = "P"
	p.ox = PLATFORM_X[where]
	return p

static func _start_x(s: LineStop, where: String) -> float:
	return LinePlatform.ARRIVE[where] if s is LinePlatform else s.ox + LineStop.LENGTH - 20.0

func _alone(s: LineStop, where: String, o: Dictionary) -> void:
	if service or not After.start(self):
		s.free()
		return
	run += 1
	var r := run
	sec = int(o.get("sec", 1))
	heat = int(o.get("heat", 0))
	var x := _start_x(s, where)
	if world.room.room_id != where and not await world.change_room(where, "x:%d" % int(x)) or not mine(r):
		s.free()
		return
	_put_on(s, x, r)
	var worth: Dictionary = await s.play()
	if mine(r):
		_over(worth)

## The stop takes over the room: he stands at its eastern end, and its people are there.
func _put_on(s: LineStop, x: float, r: int) -> void:
	_drop_stop()
	stop = s
	s.name = "Stop"
	s.part = self
	s.r = r
	s.sec = sec
	s.heat = heat
	add_child(s)
	var room: Node = world.room
	room.player.position = Vector2(x, 281)
	if not s is LinePlatform:
		room.set_arena(s.ox, s.ox + LineStop.LENGTH)
	room.close_street()
	watch.begin(room)
	if not service:
		records.speak()
	Ahead.turn_to(s.ahead())
	s.setup()
	room._update_camera(true)                         # what a record says stays inside the picture, and this is the picture
	records.begin_stop(s)

## The first visit to a station: from now on a service can begin here, whatever becomes of him.
func station_seen(where: String) -> void:
	GameState.set_flag(where + "_seen")

## Its guardian has made way: the station is open for good.
func station_open(where: String) -> void:
	GameState.set_flag("boss_" + LinePlatform.GUARD[where])
	GameState.set_flag(where + "_open")

func tick(room: Node) -> void:
	if stop != null:
		watch.tick()
		stop.tick()
		records.tick()
	if service:
		_eat_bun(room)
		_blow_whistle(room)
		if book().get("party", false):
			for e in room.actors:
				if e is Enemy and e.gang == "insp" and not e.dead and not e.has_meta("party"):
					e.set_meta("party", true)
					e.wear_hat("party")

func _over(worth: Dictionary) -> void:
	_drop_stop()
	After.over(self)
	stopped.emit(worth)

func _drop_stop() -> void:
	records.end_stop()
	if stop != null and is_instance_valid(stop):
		if valid(world.room if world != null else null):
			stop.clear()
		stop.queue_free()
	stop = null
	watch.end()

# ---------------------------------------------------------------- a service: where it begins
const ROOMS := ["sx_bore", "sx_salt", "sx_canal", "sx_kettle", "sx_sea"]

## "dark" nobody has been there, "amber" the guardian is still there, "green" open. The landing is always open.
func glass(id: String) -> String:
	if id == "landing" or has(id + "_open"):
		return "green"
	return "amber" if has(id + "_seen") else "dark"

## The fourth name on the board lies under brown paper until he has stood there.
func wrapped() -> bool:
	return glass("sx_kettle") == "dark"

func station_name(where: String) -> String:
	return words("wrapped") if where == "sx_kettle" and wrapped() else str(Content.room(where).get("name", ""))

## What the board says about a glass.
func from_text(id: String) -> String:
	if id == "landing":
		return words("from_landing")
	match glass(id):
		"dark": return words("from_dark")
		"amber": return words("from_amber").replace("{name}", Content.character_name(LinePlatform.GUARD[id]))
	if id == "sx_sea":
		return words("from_loop" if day() else "from_end")
	return words("from_green").replace("{next}", station_name(LineDoors.STATIONS[LineDoors.STATIONS.find(id) + 1]))

## Where he began last, or the guardian who is waiting for him.
func last_from() -> String:
	for s in LineDoors.STATIONS:
		if glass(s) == "amber":
			return s
	var id := str(book().get("from", "landing"))
	return id if id == "landing" or (id in LineDoors.STATIONS and glass(id) != "dark") else "landing"

func top_heat() -> int:
	return clampi(int(ever().get("heat", 0)), 0, 10) if day() else 0

## Arthur's wish for the next service, a row of own.wishes; {} = none. The same one however often he looks at the board, or loads.
func wish_row() -> Dictionary:
	if not day():
		return {}
	var e := ever()
	if int(e.get("wish_no", -1)) != doors.services():
		wishes.deal(doors.services() + 1)
		e["wish_no"] = doors.services()
	elif wishes.id == "" and not service:
		wishes.restore(str(e.get("wish", "")), false)
	return wishes.rows().get(wishes.id, {})

## It may have come true just now.
func _wish_true() -> void:
	if wishes.done and str(book().get("wish", "")) != "":
		wish_done()

func open_board() -> void:
	var no := After.why_not()
	if no != "":
		world.toast(no)
		return
	var what := await LineBoard.choose(world, self)
	if not what.is_empty():
		begin(str(what.from), int(what.heat))

func use_sx_board(_room: Node, _prop: Node) -> void:
	await open_board()

func use_sx_handcar(_room: Node, _prop: Node) -> void:
	await open_board()

## Whoever simply walks out into the dark in the west rides from the landing, as hot as the last time.
func _physics_process(_d: float) -> void:
	if After.job != null or world == null or not is_instance_valid(world) or not valid(world.room) or world.room.room_id != "sx_landing":
		_west = 0
		return
	var p: Player = world.room.player
	_west = _west + 1 if p != null and p.position.x < 30.0 and Input.is_action_pressed("move_left") and world.can_open_menu() and not Story.busy else 0
	if _west == 8 and After.why_not() == "":
		begin("landing", mini(int(book().get("hot", 0)), top_heat()))

## A service. `from`: "landing", or a station: amber = its platform with the guardian on it, green = the tunnel behind it.
func begin(from: String, hot: int = 0) -> void:
	if glass(from) == "dark" or not After.start(self):
		return
	run += 1
	var r := run
	var last: Dictionary = book().get("last", {})
	var wish := wishes.id if not wish_row().is_empty() else ""
	GameState.after["line"] = {"on": true, "from": from, "sec": 1, "stop": 0, "seed": randi() % 100000 + 1, "hand": [], "took": [], "used": [],
		"out": [], "through": 0, "rec": {}, "bun": 0, "heat": hot, "hot": hot, "wish": wish, "last": last, "depth": 0, "step": "doors"}
	heat = hot
	service = true
	up = {}
	step = "record"
	records.end_service()
	records.deal(int(book().seed))
	wishes.restore(wish, false)
	var at := LineDoors.STATIONS.find(from)
	if at >= 0:
		var there := glass(from) == "amber" or (from == "sx_sea" and not day())
		book()["sec"] = at + 1 if there else at + 2
		if there:
			book()["stop"] = LineDoors.stops(at + 1)
			book()["step"] = "platform"
	_new_section(int(book().sec))
	world.room.close_street()
	if doors.services() == 0 and from == "landing":            # who sees him first, at the mouth of the tunnel (callers.gd)
		await After.on_event(world.room, "ah_salt")
		if not mine(r):
			return
	await records.choose("start")
	if not mine(r):
		return
	if from != "landing":
		Audio.sfx("train_horn", -14.0)
	await _ride(r)

func _new_section(section: int) -> void:
	sec = section
	var o := book()
	o["sec"] = section
	o["took"] = []
	o["hand"] = []
	var who_ := doors.people(section)
	o["kinds"] = who_.kinds
	o["gangs"] = who_.gangs
	_people()

## Who is at work here: a section keeps its four kinds, a station has its own.
func _people(where: String = "sx_bore") -> void:
	_kinds = LineDoors.KINDS.get(where, book().get("kinds", _kinds))
	_gangs = book().get("gangs", _gangs)

## True = it was not in the list yet.
func _once(key: String, id: String) -> bool:
	var list := doors.ever(key)
	if id in list:
		return false
	ever()[key] = list + [id]
	return true

# ---------------------------------------------------------------- .. and how it goes on
## This service still runs, and the world it runs in is still there.
func _on(r: int) -> bool:
	return mine(r) and is_instance_valid(world) and is_instance_valid(world.room)

func _ride(r: int) -> void:
	var going := true
	while going and _on(r):
		match str(book().get("step", "")):
			"platform": going = await _platform(r)
			"cards": going = await _cards(r)
			_: going = await _doors(r)

func _hud() -> LineBag.Hud:
	if show_ == null or not is_instance_valid(show_):
		show_ = LineBag.Hud.new()
		show_.line = self
		world.hud.add_child(show_)
	return show_

func _step(s: String) -> void:
	step = s
	book()["step"] = "doors" if s == "stop" else s

func _save() -> void:
	var o := book()
	o["rec"] = records.state()
	o["heat"] = heat
	if valid(world.room):
		o["hp"] = maxi(1, int(world.room.player.hp))
	_saving = true
	world.autosave()
	_saving = false

func saves_here() -> bool:
	return _saving

## Everything goes black for a moment, and only the sign he has chosen is still there. Whoever is moved is moved behind it.
## It lies over all that is written on the screen, but under the menus, and it opens under them too: they stop the game, and a sheet or
## the pause would lie in the dark until somebody presses a button he cannot see.
const BLACK_LAYER := 15

func _curtain(on: bool, secs: float = 0.13) -> void:
	if _black == null:
		if not on:
			return
		_black = CanvasLayer.new()
		_black.layer = BLACK_LAYER
		var c := ColorRect.new()
		c.color = Color(SceneFlow.DARK, 0.0)
		c.set_anchors_preset(Control.PRESET_FULL_RECT)
		c.mouse_filter = Control.MOUSE_FILTER_IGNORE
		_black.add_child(c)
		add_child(_black)
	var l := _black
	var tw := l.create_tween()
	tw.tween_property(l.get_child(0), "color:a", 1.0 if on else 0.0, secs)
	if on:
		await tw.finished
		return
	_black = null
	tw.set_pause_mode(Tween.TWEEN_PAUSE_PROCESS)
	tw.tween_callback(l.queue_free)

## Behind the curtain into another room, or to another place in this one. False = this try is over.
func _bring(where: String, x: float, r: int) -> bool:
	await _curtain(true)
	if not _on(r):
		return false
	_drop_stop()
	_no_signs(true)
	world.room.looks = false
	_pocket()
	var tone := doors.mood(sec)
	if where == "sx_bore" and str(RoomVisuals.asked.get("sx_bore", "none")) != tone or world.room.room_id != where:
		if where == "sx_bore":
			RoomVisuals.asked["sx_bore"] = tone
		while not await world.change_room(where, "x:%d" % int(x)):
			if not _on(r):
				return false
			await get_tree().physics_frame
		if not _on(r):
			return false
	else:
		_sweep()
	var p: Player = world.room.player
	p.position = Vector2(x, 281)
	p.vel = Vector2.ZERO
	p.facing = -1
	p.lock_input(8)
	return true

## Money he had no time to pick up is his, wherever the door leads.
func _pocket() -> void:
	for p in world.room.pickups.duplicate():
		if p.kind == "cash" and not p.collected:
			GameState.add_cash(p.amount)
			world.room.remove_pickup(p)

## The next stop finds the tunnel empty: whoever still stands there has gone home, and nothing lies on the floor.
func _sweep() -> void:
	var room: Node = world.room
	clear_foes(room)
	room.clear_lane_hazards()
	for p in room.pickups.duplicate():
		room.remove_pickup(p)
	for t in room.things.duplicate():
		room.remove_thing(t)
	room.withdraw()

func dress(room: Node) -> void:
	if not service:
		return
	room.close_street()
	var hat := str(book().get("hat", ""))
	if hat != "" and room.room_id in ROOMS:
		room.player.wear_hat(hat)
	if room.room_id in ROOMS:
		records.speak()
	if _back:
		_back = false
		_go_on.call_deferred(run)

## The newest record plays through the whole tunnel.
func plays() -> String:
	return records.track() if step != "home" else ""

func cast() -> Array:
	return ["nico"]

# ---------------------------------------------------------------- three doors
func _doors(r: int) -> bool:
	var o := book()
	_step("doors")
	_people()
	if (o.get("hand", []) as Array).is_empty():
		if valid(world.room):
			GameState.hp = maxi(1, int(world.room.player.hp))
		doors.deal()
	if not await _bring("sx_bore", 1838.0, r):
		return false
	var room: Node = world.room
	room.vis.set_darkness(1.0, 0.1)
	room.set_arena(1396, 1908)
	room.focus_camera(1630.0, 1.0)
	room._update_camera(true)
	var plate := LineDoors.Plate.new()
	plate.text = str(own().get("words", {}).get("from_landing_plate", "")) if sec == 1 else station_name(LineDoors.station(sec - 1)).to_upper()
	plate.position = Vector2(1890, 108)
	plate.z_index = -20
	room.add_thing(plate)
	_save()
	signs = LineDoors.Signs.new()
	world.add_child(signs)
	signs.open(self, room, o.hand)
	room.looks = true
	_hud().arrow(false)
	_curtain(false)
	var stop_no := int(o.get("stop", 0))
	var told := doors.ever("hints")
	if doors.services() == 0 and stop_no < 2 and not "sx_hint_doors" in told:
		_hint("sx_hint_doors")
	elif not bag.empty() and not "sx_hint_bag" in told:       # he has something to lose now, and he is still on his feet
		_hint("sx_hint_bag")
	elif room.player.hp < GameState.max_hp() * 0.4 and o.hand.any(func(id): return doors.info(id).kind == "rest"):
		_hint("sx_hint_rest")
	if stop_no == 0:
		_loudspeaker()
	if not await until(room, func(): return not _on(r) or signs == null or signs.taken != "") or not _on(r) or signs == null:
		return false
	var id: String = signs.taken
	room.player.lock_input(60)
	if not await wait(room, 0.2) or not _on(r):
		return false
	return await _play_stop(id, r)

## A voice in the wall, once in a section, while he is choosing.
func _loudspeaker() -> void:
	var list: Array = own().get("speaker", []).filter(func(row): return GameState.check(str(row[0])))
	if not list.is_empty():
		var t := str(list[(int(book().seed) + sec * 5) % list.size()][1])
		Audio.sfx("intercom", -12.0)
		world.hud.caption(words("speaker"), t, reading(t) + 1.6)

func _no_signs(keep_taken: bool = false) -> void:
	if signs != null and is_instance_valid(signs) and not keep_taken:
		signs.queue_free()
		signs = null
	elif keep_taken and signs != null and signs.taken == "":
		_no_signs()

# ---------------------------------------------------------------- the stop behind one of them
## Its sign and the one line that says what is to be done, for four seconds; "" = away with it.
func show_rule(id: String) -> void:
	if id == "":
		_hud().no_rule()
		return
	var row := doors.info(id)
	_hud().rule(str(row.get("sign", "")), Story.format_text(str(row.get("say", ""))))

func _play_stop(id: String, r: int) -> bool:
	var o := book()
	var row := doors.info(id)
	var pays := doors.coins(id) > 0
	var extra := doors.extra()
	var where := LineDoors.station(sec) if doors.on_platform(id) else "sx_bore"
	var half := doors.part_for(id)
	var s := _stop_of(id, where, half)
	_step("stop")
	signs.layer = LineDoors.Signs.HIGH
	if int(o.get("stop", 0)) == 0:
		world.hud.hint_t = minf(world.hud.hint_t, 0.3)       # "tap a door": he has, and now the rule of the stop is to be read
	if not await _bring(where, _start_x(s, where), r):
		s.free()
		return false
	var room: Node = world.room
	if where == "sx_bore":
		o["part"] = half
		_furnish(s)
	_people(where)
	room.release_camera()
	_put_on(s, _start_x(s, where), r)
	if s_kind(row) == "work":
		_brenda(room)
	room._update_camera(true)
	_once("seen", id)
	o["took"] = o.get("took", []) + [id]
	o["used"] = o.get("used", []) + [id]
	o["hand"] = []
	o["road"] = false
	if not await wait(room, 0.12) or not _on(r):
		return false
	_no_signs()
	_curtain(false, 0.18)
	show_rule(id)
	world.hud.refresh_objective()
	var worth: Dictionary = await s.play()
	if not _on(r):
		return false
	var got := float(worth.get("coins", 0))
	if got > 0.0 and pays:
		got += extra
	_pay_stop(id, row, worth, got)
	stopped.emit(worth)
	o["stop"] = int(o.get("stop", 0)) + 1
	if worth.get("ahead", false):                 # KNOCK FIRST: the stops he does not have to walk are paid like easy ones
		var left := LineDoors.stops(sec) - int(o.stop)
		if left > 0:
			_coins(2.0 * left, 0)
			o["stop"] = LineDoors.stops(sec)
	var ox := s.ox
	_drop_stop()
	_hud().no_rule()
	for e in room.actors.duplicate():
		if e is Enemy and not e.ally and not e.dead:
			e.lose_heart()
	After.prizes.sip(room)
	if got > 0.0:
		room.big_word(short("sx_clear"), Vector2(room.cam_x, 150), 0.8)
		Audio.sfx("desk_bell", -4.0)
	if int(o.stop) >= LineDoors.stops(sec):
		_step("platform")
	if where != "sx_bore":
		return await wait(room, 1.4) and _on(r)
	if randf() < 0.35 and s_kind(row) == "work":
		_goodbye(room)
	room.set_arena(ox, ox + LineStop.LENGTH)
	room.looks = true
	room.player.always_run = true
	_hud().arrow(true)
	if not await until(room, func(): return not _on(r) or room.player.position.x <= ox + 34.0) or not _on(r):
		return false
	room.player.always_run = false
	_hud().arrow(false)
	return true

static func s_kind(row: Dictionary) -> String:
	return str(row.get("kind", ""))

## One of those who sit on the floor has something to say to his back.
func _goodbye(room: Node) -> void:
	var list: Array = own().get("says_more", {}).get("cleared", [])
	if not list.is_empty():
		room.call_from(room.player.position + Vector2(46, -30), str(list[randi() % list.size()]), 1.8)

## What this walk looks like: how much light there is, the door behind him that falls shut, now and then something to throw.
func _furnish(s: LineStop) -> void:
	var room: Node = world.room
	var g := RandomNumberGenerator.new()
	g.seed = hash("%d look %d %d" % [int(book().seed), sec, int(book().get("stop", 0))])
	room.vis.set_darkness([1.0, 0.92, 0.84][g.randi() % 3], 0.1)
	var light := LineDoors.BackLight.new()
	light.position = s.at(600.0, 281.0)
	light.z_index = -15
	room.add_thing(light)
	if s_kind(doors.info(s.id)) != "work" or s.id in ["tide", "gate"]:
		return
	var sets := [["crate", "crate"], ["barrel", "crate"], ["fish_crate"], []]
	var spots := [Vector2(150, 226), Vector2(470, 338)]
	var list: Array = sets[g.randi() % sets.size()]
	for i in list.size():
		AfterStand.put(room, list[i], s.at(spots[i].x, spots[i].y), {"contents": {"heal": 20} if g.randf() < 0.3 else {}})
	if int(book().get("tool", 0)) != sec:                # the wrench on the rack, the shovel by the props: once in a section
		book()["tool"] = sec
		room.spawn_weapon_pickup("wrench" if s.part_name == "B" else "shovel", Vector2(830 if s.part_name == "B" else 620, 230), 0, 0.0)

## Everything a stop can bring, into the bag and into the book.
func _pay_stop(id: String, row: Dictionary, worth: Dictionary, got: float) -> void:
	var o := book()
	if got > 0.0 or s_kind(row) != "rest":
		_coins(got, (0 if s_kind(row) == "rest" else 1) + (1 if int(row.get("coins", 0)) >= 3 and got >= 3.0 else 0))
	if worth.get("road", false):
		o["road"] = true
		toast("sx_road")
	if worth.get("bun", false):
		o["bun"] = 1
	if worth.get("party", false):
		o["party"] = true
	if worth.get("letter", false):
		var had: Array = o.get("letters", [0, 0])
		o["letters"] = [sec, int(had[1]) + 1]
		if id in LETTERS:
			_once("post", id)
		_tell_parts("letter_found")
	var found := str(worth.get("found", ""))
	if found != "" and _once("lost", found):
		var n := doors.ever("lost").size()
		toast("sx_found", UIKit.CREAM, str(n))
		if n >= 5:
			GameState.set_flag("sx_lost5")
		if n >= own().get("lost", []).size():
			GameState.set_flag("sx_lost10")
	if int(worth.get("asleep", 0)) >= 5 or (id == "lastcall" and int(worth.get("right", 0)) > 0 and int(worth.get("wrong", 0)) == 0 and float(worth.get("coins", 0)) >= float(row.get("coins", 3))):
		ever()["asleep"] = int(ever().get("asleep", 0)) + 1
		if int(ever().asleep) >= 3:
			GameState.set_flag("sx_asleep")
	wishes.book_stop(id, worth)
	_wish_true()

func _coins(count: float, tickets: int) -> void:
	bag.add(count, tickets)
	if count > 0.0 and valid(world.room):
		_hud().fly(ceili(count), world.room.player.position + Vector2(0, -40))

## Arthur's wish has come true (LineWishes.done): three coins and two tickets that need no tube.
func wish_done(text: String = "") -> void:
	var c := bag.coin()
	Pay.give({"xp": roundi(float(c[0]) * 3.0), "cash": roundi(float(c[1]) * 3.0), "tickets": 2})
	book()["wish"] = ""
	world.toast(text if text != "" else words("wish_done"), UIKit.MUSTARD)
	Audio.sfx("quest_complete")

## Tells every part that has a function of this name.
func _tell_parts(f: String, args: Array = []) -> void:
	for p in After.parts.values():
		if p != self and p.has_method(f):
			p.callv(f, args)

## Brenda (a prize) lies ready where the first work of a service begins.
func _brenda(room: Node) -> void:
	if GameState.has_prize("tuna") and not book().get("brenda", false):
		book()["brenda"] = true
		room.spawn_weapon_pickup("tuna", room.clamp_ground(room.player.position + Vector2(-34, 12)), 0, 0.0)

## The brass whistle (a prize): once in a service a friend comes running when he is low.
func _blow_whistle(room: Node) -> void:
	if _whistle == null and GameState.has_prize("brass_whistle") and not book().get("whistle", false):
		_whistle = BrassWhistle.new(self, "underline")
	if _whistle != null:
		_whistle.tick(room, stop == null)
		if _whistle.used:
			book()["whistle"] = true

func _whistle_gone() -> void:
	if _whistle != null:
		_whistle.gone()
	_whistle = null

## The bun from Mrs. Finch: he eats it by himself when he needs it.
func _eat_bun(room: Node) -> void:
	var p: Player = room.player
	if int(book().get("bun", 0)) > 0 and p != null and p.hp > 0 and p.hp < GameState.max_hp() * 0.25:
		book()["bun"] = 0
		p.hp = mini(GameState.max_hp(), p.hp + int(GameState.max_hp() * 0.2))
		room.spawn_fx("heal", p.position, 0.0)
		Audio.sfx("eat")
		toast("sx_bun")

# ---------------------------------------------------------------- the station
func _platform(r: int) -> bool:
	var o := book()
	var where := LineDoors.station(sec)
	_step("platform")
	if str(o.get("kind", "")) == "":
		o["kind"] = doors.platform_kind()
	var kind := str(o.kind)
	# straight from a stop on this platform he does not come out of the tunnel again: the next shift finds him in the middle of it
	var x: float = minf(LinePlatform.SPAN[where].y + 110.0, LinePlatform.ARRIVE[where]) if world.room.room_id == where else LinePlatform.ARRIVE[where]
	if not await _bring(where, x, r):
		return false
	var room: Node = world.room
	_people(where)
	_save()
	var p := _platform_of(where, kind)
	room.release_camera()
	_put_on(p, x, r)
	_brenda(room)
	room._update_camera(true)
	_curtain(false, 0.2)
	_hud()
	if kind != "guardian":
		room.big_word(station_name(where).to_upper(), Vector2(room.cam_x, 140), 1.1)
	world.hud.refresh_objective()
	wishes.wears_hat(str(o.get("hat", "")))
	_wish_true()
	var falls := [0]
	var fell := func(_who, _how, floored: bool, _blow): falls[0] += int(floored)
	room.nico_hit.connect(fell)
	var worth: Dictionary = await p.play()
	if not _on(r):
		return false
	room.nico_hit.disconnect(fell)
	var first := kind == "guardian"
	stopped.emit(worth)
	_drop_stop()
	for e in room.actors.duplicate():
		if e is Enemy and not e.ally and not e.dead:
			e.lose_heart()
	room.clear_arena()
	o["kind"] = ""
	_coins(float(worth.get("coins", 0)), 1)
	o["depth"] = int(o.get("depth", 0)) + 1
	if o.has("hat"):
		o.erase("hat")
		room.player.lose_hat()
		room.dress_player()
	_heal(room, 1.0 if first or records.heals_fully() else (0.30 if kind == "quiet" else bag.n("station_heal", 0.25)))
	_milestones(where)
	wishes.book_platform(where, kind, falls[0])
	if worth.has("late"):
		wishes.book_late(int(worth.late))
	_wish_true()
	_step("cards")
	if not first:
		room.big_word(short("sx_clear"), Vector2(room.cam_x, 150), 0.8)
		Audio.sfx("desk_bell", -4.0)
		_save()
		return true
	return await _opened(where, r)

func _heal(room: Node, share: float) -> void:
	var p: Player = room.player
	p.hp = mini(GameState.max_hp(), p.hp + int(GameState.max_hp() * share))
	GameState.hp = p.hp
	room.spawn_fx("heal", p.position, 0.0)

## Depth, the whole line in one breath, how hot the next service may be.
func _milestones(where: String) -> void:
	var o := book()
	var deep := int(o.depth)
	if deep > int(ever().get("depth", 0)):
		ever()["depth"] = deep
		if deep >= 2:
			toast("sx_depth", UIKit.MUSTARD, str(deep))
	if deep >= 6:
		GameState.set_flag("sx_depth6")
	if where == "sx_sea":
		if sec == 4 and str(o.from) == "landing" and not o.get("sent", false):
			GameState.set_flag("sx_through")
		if day():
			ever()["heat"] = clampi(maxi(int(ever().get("heat", 0)), heat + 1), 0, 10)
	_tell_parts("depth_reached", [deep])

## A station is open for the first time: the tube takes the bag by itself, and then the story has the word.
func _opened(where: String, r: int) -> bool:
	var room: Node = world.room
	toast("sx_first_tube")
	if not await _tube(r, true):
		return false
	if where != "sx_sea":                  # (what Arthur has to say has a place of its own in the book of the story)
		book()["words"] = where            # what is said now is still owed to whoever closes the game in the middle of it
	_save()
	return await _parting(where, r)

## The guardian's last words and what the story has to say to them; heard once to the end, or once more after the game was closed.
func _parting(where: String, r: int) -> bool:
	var room: Node = world.room
	await After.boss_defeated(room, LinePlatform.GUARD[where])
	if not _on(r):
		return false
	book().erase("words")
	_save()
	var callers: Node = After.parts.get("callers")
	if callers != null and callers.has_method("station_opened"):
		await callers.station_opened(room, where)
	if not _on(r):
		return false
	toast("sx_open_" + where.trim_prefix("sx_"), UIKit.MUSTARD)
	return true

## The bag goes up, a second and a half; `pay` = it is his now (GO HOME pays on the sheet).
func _tube(r: int, pay: bool) -> bool:
	var room: Node = world.room
	_hud().rush(Vector2(maxf(TUBE, room.cam_left() - 20.0), 140))
	Audio.sfx("tube_whoosh")
	book()["sent"] = true
	book()["through"] = 0
	if pay:
		var level := GameState.level
		var d := bag.take()
		Pay.give(d)
		for k in ["xp", "cash", "tickets"]:
			up[k] = int(up.get(k, 0)) + int(d[k])
		if GameState.level > level:
			world.cheer_level()
		if d.xp > 0 or d.cash > 0:
			world.toast(short("sx_sent 1" if int(d.tickets) == 1 else "sx_sent", d.tickets).replace("{xp}", str(d.xp)).replace("{cash}", str(d.cash)), UIKit.CREAM)
		Audio.sfx("cash", -6.0)
	return await wait(room, 1.5) and _on(r)

## The station is open, everything has been said, and he has not come to the tube yet: now he may look around. Whatever waits for him in
## here offers itself only then (callers.gd), or two scenes would run at once.
var _lingers := false

func lingers() -> bool:
	return service and _lingers and step == "cards"

## At the brass tube: SEND IT UP, RIDE ON, GO HOME.
func _cards(r: int) -> bool:
	var where := LineDoors.station(sec)
	if world.room.room_id != where:
		if not await _bring(where, 330.0, r):
			return false
	_curtain(false)
	var room: Node = world.room
	if str(book().get("words", "")) == where and (not await _parting(where, r) or not _on(r)):
		return false
	room.release_camera()
	room.set_arena(60, room.width)
	room.player.always_run = true
	_hud().arrow(true)
	_lingers = true
	var there: bool = await until(room, func(): return not _on(r) or room.player.position.x <= 206.0)
	_lingers = false
	if not there or not _on(r):
		return false
	_hud().arrow(false)
	room.player.always_run = false
	var on := where != "sx_sea" or day()
	var word := "home"
	if on:
		_hint("sx_hint_through" if ever().get("hints", []).has("sx_hint_tube") else "sx_hint_tube")
		word = await LineCards.choose(world, self, {"ride": true})
		if not _on(r):
			return false
	if word == "home":
		await _home(r)
		return false
	var o := book()
	if word == "send":
		if not await _tube(r, true):
			return false
		_save()
	elif not bag.empty():
		o["through"] = int(o.get("through", 0)) + 1
	else:
		o["through"] = 0
	if where == "sx_sea":                # round again, and a little hotter each time
		heat += 1
	o["stop"] = 0
	_new_section(sec + 1)
	_step("doors")
	Audio.sfx("door_iron", -8.0)
	return true

# ---------------------------------------------------------------- the end of a service
func _home(r: int) -> void:
	step = "home"
	var up: bool = not bag.empty()
	if up and not await _tube(r, false):
		return
	await _sheet("home", bag.take(), r)

## The sheet, wherever he stands; then the landing, or up the 41 steps once the hatch is open.
func _sheet(how: String, d: Dictionary, r: int) -> void:
	var o := book()
	var e := ever()
	e["services"] = doors.services() + 1
	e["bag"] = maxi(int(e.get("bag", 0)), int(d.cash))
	var res := d.duplicate()
	var result := d.duplicate()
	result.merge({"how": how, "depth": int(o.get("depth", 0)), "from": str(o.get("from", "")), "heat": heat})
	res.merge({"title": words("sheet"), "sub": words("service_no").replace("{n}", str(e.services)), "third": [words("depth"), str(int(o.get("depth", 0)))],
		"go": [words("again"), "next"], "stay": [words("done"), "stay"]})
	res["paid"] = up
	if how != "home":
		if int(d.xp) > 0 or int(d.cash) > 0 or int(d.tickets) > 0:      # (an empty bag cannot lose half of itself)
			res["rows"] = [[short("sx_wake"), ""]]
	elif heat > 0:
		res["rows"] = [[words("heat"), str(heat)]]
	if service:
		_put_away()
	o["on"] = false
	o["step"] = ""
	o["leave"] = world.room.room_id != "sx_landing"       # closed at the sheet: he wakes in the landing, see _landed()
	_tell_parts("service_over", [result])
	var word: String = await After.finish(self, res, [])
	if not is_instance_valid(world) or not valid(world.room) or After.job != null:
		return
	o["leave"] = false
	var below: bool = world.room.room_id.begins_with("sx_")           # or the story has taken him up into the daylight: there he stays
	if world.room.room_id == "sx_landing":
		After.parts.landing.furnish(world.room)            # one more service: the tally, the mugs, who sits there
	elif word == "stay" and below and has("sx_hatch"):
		await world.change_room("int_records", "x:520")
	elif word != "stay" or below:
		await world.change_room("sx_landing", "x:%d" % (400 if word == "next" else 640))
	home.emit(result)
	if word == "next":
		_again.call_deferred()

func _again() -> void:
	await get_tree().physics_frame
	if After.why_not() == "":
		await open_board()

## Everything of the service that is not in the room.
func _put_away() -> void:
	step = "home"
	service = false
	_whistle_gone()
	_drop_stop()
	_no_signs()
	records.end_service()
	if show_ != null and is_instance_valid(show_):
		show_.queue_free()
	show_ = null
	if _black != null:
		_curtain(false, 0.2)

func knocked_out(room: Node) -> bool:
	if not service and stop == null:     # he is on his way to the landing already (`step` stays "home" long after that)
		return true
	if records.knocked_out():
		return true
	run += 1
	var r := run
	if not service:
		if await wait(room, 1.2) and _on(r):
			get_up(room)
			clear_foes(room)
			_over({})
		return true
	_no_signs()
	if show_ != null:
		show_.no_rule()
		show_.arrow(false)
	Audio.stop_music(1.4)
	room.token_gate = func(_e): return 0
	_bend_over(room)
	if not await wait(room, 1.9) or not _on(r):
		return true
	await _wake("ko", r)
	return true

## White caps bend over him, and nobody means any harm.
func _bend_over(room: Node) -> void:
	var near: Array = room.actors.filter(func(e): return e is Enemy and not e.dead and not e.ally and not e.lying)
	near.sort_custom(func(a, b): return absf(a.position.x - room.player.position.x) < absf(b.position.x - room.player.position.x))
	var spots := [Vector2(-26, -8), Vector2(26, -6), Vector2(-34, 12), Vector2(36, 14), Vector2(4, -14)]
	for i in mini(near.size(), spots.size()):
		near[i].hold = true
		near[i].seek_spot = room.clamp_ground(room.player.position + spots[i])
	var list: Array = own().get("says_more", {}).get("down", [])
	if not near.is_empty() and not list.is_empty():
		get_tree().create_timer(0.7, false).timeout.connect(func():
			if valid(room) and is_instance_valid(near[0]):
				room.call_out(near[0], str(list[randi() % list.size()]), 1.6))

## The bench of the landing. Half of the bag was in his pockets; knocked out, he has a luggage label on his jacket.
func _wake(how: String, r: int) -> void:
	step = "home"
	var place := str(world.room.room_id)
	world.room.player.invuln = 999                    # nobody knocks him down on the way out: the bag is halved once
	var d := bag.take(bag.n("lost_share", 0.5))
	await _curtain(true, 0.25)
	if not _on(r):
		return
	_put_black_first()
	while not await world.change_room("sx_landing", "x:%d" % int(BENCH.x)):
		if not _on(r):
			return
		await get_tree().physics_frame
	if not _on(r):
		return
	var room: Node = world.room
	get_up(room)
	room.close_street()
	_curtain.call_deferred(false, 0.3)
	if how == "ko":
		await After.parts.landing.wake(room, place)       # the bench, a blanket, a label, one sentence
		if not _on(r):
			return
	await _sheet(how, d, r)

## The service is over for everything on the screen, but the screen stays dark until the landing is there.
func _put_black_first() -> void:
	var b := _black
	_black = null
	_put_away()
	_black = b

func quit_word() -> String:
	if service and step == "home":       # he is on his way out already, or his bag on its way up: leaving now would cost him the bag, or the rest of it
		return ""
	return words("leave") if (service or stop != null) and not Story.busy else ""      # not in the middle of a story in a station

func quit_note() -> String:
	return words("leave_note")

func quit_ask() -> String:
	return words("leave_ask")

func give_up() -> void:
	run += 1
	if not service:
		clear_foes(world.room)
		_over({})
		return
	_no_signs()
	await _wake("left", run)

func dropped() -> void:
	_put_away()
	if _black != null:
		_black.queue_free()
		_black = null
	step = ""

# ---------------------------------------------------------------- a closed game
func resumes(room_id: String) -> bool:
	_loaded = room_id
	if not book().get("on", false) or not room_id in ROOMS:
		return false
	var o := book()
	service = true
	up = {}                          # (After.began starts anew as well)
	_back = true
	sec = int(o.get("sec", 1))
	heat = int(o.get("heat", 0))
	step = str(o.get("step", "doors"))
	records.restore(o.get("rec", {}) if o.get("rec") is Dictionary else {})
	wishes.restore(str(o.get("wish", "")), false, o.get("took", []))
	RoomVisuals.asked["sx_bore"] = doors.mood(sec)
	_people()
	return true

func _go_on(r: int) -> void:
	await _curtain(true, 0.01)
	while mine(r) and (world.transitioning or not valid(world.room)):
		await get_tree().physics_frame
	if _on(r):
		await _ride(r)

func enter(room: Node) -> void:
	if _loaded == room.room_id:
		_landed.call_deferred(room)
	_loaded = ""

## A tunnel without a service is no place to wake up in: the landing is. (A station that is open has a way out, and may be visited.)
func _landed(room: Node) -> void:
	if After.job != null or not valid(room) or not room.room_id in ROOMS:
		return
	if room.room_id != "sx_bore" and has(room.room_id + "_open") and not book().get("leave", false):
		return
	book()["leave"] = false
	book()["on"] = false
	while world.transitioning:
		await get_tree().physics_frame
	await world.change_room("sx_landing", "x:640")

# ---------------------------------------------------------------- what is said about it elsewhere
## A hint, the first time it is of use.
func _hint(id: String) -> void:
	var list := doors.ever("hints")
	if not id in list:
		ever()["hints"] = list + [id]
		hint(id)

func objective() -> String:
	if After.job == null and GameState.room == "sx_landing" and GameState.check("gate:line & !ah:arthur>=2") and not GameState.check("sx_canal_open & !ah:canal | ah:arthur==1 & sx_sea_open"):
		return words("at_board")                 # he is down there: nobody tells him to take the cage
	if After.job != self or not service:
		return ""
	var where := LineDoors.station(sec)
	var left := LineDoors.stops(sec) - int(book().get("stop", 0))
	if str(book().get("step", "")) in ["platform", "cards"] or left <= 0:
		var mail: bool = where == "sx_canal" and GameState.check("sx_canal_open & !ah:canal")      # the first letters: he is not to walk past them
		var gate: bool = where == "sx_kettle" and GameState.check("sx_kettle_open & !sx_hatch")
		return words("at_mail" if mail else ("at_gate" if gate else "at_station")).replace("{name}", station_name(where))
	return words("next_stop" if left > 1 else "last_stop").replace("{name}", station_name(where)).replace("{n}", str(left))

func pause_card() -> Dictionary:
	if not GameState.check("gate:line"):
		return {}
	var sub := words("pause_sub").replace("{n}", str(doors.services())).replace("{d}", str(int(ever().get("depth", 0)))) if doors.services() > 0 else words("pause_new")
	return {"text": words("pause"), "sub": sub + After.lamps.fare_word("  ·  bus $%d", "sx_landing"), "off": After.why_not() != "" or not After.lamps.can_pay("sx_landing"), "do": _go_there}

func _go_there() -> void:
	if world.room.room_id == "sx_landing":
		world.close_all_menus()
		open_board.call_deferred()
	else:
		After.lamps.bus("sx_landing", 440)

## The way to a dark lamp of the line: as far down as he has come, and the words of the next step (docs/AFTER_HOURS.md, 4).
func lamp_way(lamp: Dictionary) -> Dictionary:
	if GameState.check("gate:line"):
		match str(lamp.get("id", "")):
			"sx_day":                        # the first train: from the ticket on that goes on above the ground
				if GameState.check("ah:arthur==1 & sx_sea_open"):
					return After.parts.story.step_way("ah:arthur==1", ["sx_sea", 582])
				if GameState.check("ah:arthur>=2 & !ah:price"):
					return After.parts.story.step_way("!ah:price", ["oq_kettle", 460])
				if GameState.check("ah:price"):
					return After.parts.story.step_way("!ah:asked" if not GameState.check("ah:asked") else "!ah:day", ["oq_kettle", 1030])
			"sx_late15":                     # he offers the drill at his own board
				return {"text": short("lamp bus"), "do": After.parts.opening.to_arthur} if has("sx_day") else lamp_way({"id": "sx_day"})
		return {"text": After.lamps.by_bus("sx_landing"), "do": _go_there}
	var card_: bool = GameState.check("ah:card")            # (in a story told again Number 9 may lie under the rubble once more)
	var want := "!ah:phone" if card_ else ("!ah:card" if GameState.check("quest:train4=done") else "!quest:train4=done")
	var to: Array = ["ul_vault", 380] if card_ else ["ul_station", 500]
	var res := {"text": After.lamps.by_bus(), "do": After.lamps.bus.bind(to[0], to[1])}
	for row in Content.after.get("story", {}).get("objectives", []):
		if want in str(row[0]):
			res["says"] = str(row[1])
			break
	return res
