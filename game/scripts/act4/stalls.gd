extends Act4Part
## The stalls of the fair. Milk Bottle Alley is on the way of the evening (Tess bats, Nico throws, it cannot be failed); the
## high striker and the duck pond are open beside it, that night, at sunrise and ever after. The machinery they share is
## Act4Stall (stall.gd), what is drawn by hand is in stall_things.gd, the numbers are tuning.json act4.stalls.

const Things := preload("res://scripts/act4/stall_things.gd")
const DateThings := preload("res://scripts/act4/date_things.gd")

const LANES := [250.0, 285.0, 320.0]
const RACK_X := 215.0
const MOUND := Vector2(400, 285)         # from here he throws
const PLATE := Vector2(330, 285)         # here she bats, whatever the lane
const COUNTER := Vector2(470, 238)       # Cousin Gabby
const HOOK := Vector2(452, 236)          # under the smallest walrus, which hangs HOOK_UP above the boards
const HOOK_UP := 97.0
const SIREN := Vector2(250, 236)
const PAD := Vector2(560, 236)
const LEVER := Vector2(586, 243)
const NAME_BOARD := Vector2(592, 172)
const POND := Vector2(1242, 256)

var racks: Array = []
var plate := {}                            # Tess at the plate: lane, set (ticks since she stands ready), swing, since, stops
var hurry := false                         # SKIP: on to the next box
var owed := false                          # the walrus is his, but it still hangs on its hook
var tower: Things.Light
var pond: Things.Ducks

func enter(room: Node) -> void:
	racks = []
	owed = false
	if GameState.stage == "a4_date" and has("a4_bottles_done"):
		Things.Carried.give(room.player)     # he carries the walrus until the evening is over
	if room.room_id != "bw_midway":
		return
	if has("a4_striker_won"):
		Things.Board.put(room, NAME_BOARD)
	if await until(room, _lit):              # the light and the ducks go round by themselves whenever the fair is lit
		_fixtures(room)

func _lit() -> bool:
	return has("a4_lights_done") and not has("a4_dark")

func _fixtures(room: Node) -> void:
	if tower == null or not is_instance_valid(tower) or tower.get_parent() != room:
		tower = Things.Light.put(room, PAD.x)
	if pond == null or not is_instance_valid(pond) or pond.get_parent() != room:
		pond = Things.Ducks.put(room)

## May he play? On the evening itself not before she is there: the look at the stall says so.
func _open_to_him() -> bool:
	return _lit() and GameState.check("stage>=a4_date") and (GameState.stage != "a4_date" or has("a4_arch_done"))

## Tess if she is near enough to see what he does, else nobody.
func _she_watches(room: Node) -> NPC:
	var t: NPC = room.find_npc("tess")
	return t if t != null and t.position.distance_to(room.player.position) < 170.0 else null

## A moment of a scene that a press cuts short.
func _beat(room, secs: float) -> bool:
	var n := 0
	while n < int(secs * 60.0) and not hurry:
		await get_tree().physics_frame
		if not valid(room):
			return false
		if get_tree().paused:
			continue
		n += 1
		if n > 8 and ["ui_accept", "interact", "punch"].any(func(k): return Input.is_action_just_pressed(k)):
			break
	return valid(room)

## Bubbles of a scene, one after the other; a press goes on to the next.
func _lines(room, id: String, who: Dictionary) -> bool:
	for row in Content.bubbles.get(id, []):
		var a = who.get(str(row[0]))
		if hurry or a == null or not is_instance_valid(a):
			continue
		var words := Story.format_text(str(row[1]))
		room.call_out(a, words, reading(words))
		if not await _beat(room, reading(words) + 0.1):
			return false
		room.call_out(a, "")
	return valid(room)

## Several people go to their places at the same time.
func _places(room, cast: Array, speed: float = 115.0) -> bool:
	for i in 480:
		var there := true
		for c in cast:
			there = Act4Stall.go(c[0], c[1], speed) and there
		if there or hurry:
			break
		await get_tree().physics_frame
		if not valid(room):
			return false
	for c in cast:
		if is_instance_valid(c[0]):
			c[0].position = c[1]
			pose(c[0], "")
	return true

# ================================================================ Milk Bottle Alley
## The event at x 480. Whoever comes in from the carousel hall has crossed that line already: he is asked when he gets there.
func a4_strikes(room: Node) -> void:
	var from_west: bool = room.player.position.x < MOUND.x
	var there := func() -> bool:
		var p: Player = room.player
		return has("a4_bottles_done") or (p.position.x < 530.0 and (p.position.x > MOUND.x or not from_west) and not p.dead
			and p.state in ["idle", "walk", "run"] and not Story.busy and not room.cutscene and not world.dialogue_active())
	if await until(room, there) and not has("a4_bottles_done"):
		if Act4.parts["date"].get("_fair_on"):
			open(room, 440.0, 1.12)
			if not await Act4.parts["date"].hear_out(room):
				return
		await _bottles(room)

func talk_strand_barker(room: Node, _npc: NPC) -> bool:
	if GameState.stage != "a4_date" or has("a4_bottles_done"):
		return false
	if not has("a4_arch_done"):
		return await Act4.look(room, "bottles")
	if not has("a4_booth_done"):             # first things first
		return await say(room, "a4_chat_tess_booth")
	await _bottles(room)
	return true

func _bottles(room: Node) -> void:
	owed = true
	flag("a4_bottles_done")                  # before the first box: whatever is skipped, the walrus is his
	GameState.give_gear("walrus_plush")
	var nico: Player = room.player
	nico.set_calm({})
	nico.drop_weapon()
	open(room, 440.0, 1.12)
	var gabby := person(room, "strand_barker", COUNTER)
	var came: bool = room.find_npc("tess") == null
	var tess: NPC = person(room, "tess", Vector2(420, 256), {"sprite": "tess_fair"}) if came else room.find_npc("tess")
	var note := Act4Stall.borrow(tess)
	# she has a bat in her hand already and looks along it
	if not await _places(room, [[tess, Vector2(420, 256)], [nico, Vector2(clampf(nico.position.x, 472.0, 504.0), 268.0)]]):
		return
	tess.equip_weapon("bat")
	face(tess, -1)
	face(nico, -1)
	face(gabby, 1)
	var first: int = await ask(room, "a4_strikes_ask", ["Step right up.", "You throw, I'll watch."])
	if not valid(room):
		return
	face(tess, -1)
	racks = LANES.map(func(y): return Things.Rack.put(room, Vector2(RACK_X, y), int(num("stalls", "refill", 90.0))))
	var how := await _pitch(room, gabby, tess) if first == 0 else "left"
	if not valid(room):
		return
	open(room, 330.0, 1.0)
	hurry = false
	var skipper := DateThings.Skipper.new()  # a touch screen has no buttons now that could cut a moment short
	skipper.quiet = true
	skipper.room = room
	skipper.pressed.connect(func(): hurry = true)
	room.add_child(skipper)
	match how:
		"won": await _siren(room, gabby)
		"time", "fight": await _scared(room, gabby, tess)
		_: await _watch(room, gabby, tess)       # he would rather watch, or he put the ball down
	if valid(room) and await _prize(room, gabby, tess):
		for r in racks:
			r.fold()
		racks = []
		skipper.queue_free()
		hurry = false
		Act4Stall.give_back(note)
		if came:                             # from here on she walks beside him
			tess.follow_target = nico
			tess.walk_speed = 95.0
			tess.mode = "follow"
		close(room)
		save()
		toast("a4_next_dance")

## Nico throws along his lane; only what passes Tess while she stands ready is a strike. Returns how it ended (Act4Stall.why).
func _pitch(room: Node, gabby: NPC, tess: NPC) -> String:
	var every := int(num("stalls", "stop", 130.0))
	var reload := int(num("stalls", "ball", 21.0))
	var s := Act4Stall.new(self, room, {"id": "bottles", "spot": MOUND, "facing": -1, "cast": [[tess, PLATE]], "cam": 320.0,
		"lanes": LANES, "lane": 1, "secs": num("stalls", "secs", 35.0), "goal": int(num("stalls", "strikes", 10.0)), "hud": "a4_strikes",
		"who": {"tess_fair": tess, "strand_barker": gabby}})
	plate = {"lane": 1, "set": 0, "swing": 0, "since": 0, "stops": 1}
	var nico: Player = room.player
	var balls: Array = []
	var empty := 0                           # ticks until the next ball is in his hand
	var want := 0                            # a press a moment too early still counts
	var glad := 1                            # strikes until she says something about it
	var warned := false
	world.hud.toast(short("a4_strikes_keys"), UIKit.CREAM, 5.0)
	if await s.begin():
		face(tess, -1)
		s.tell("a4_strikes_ready")
		s.hold("baseball")
	while await s.tick():
		# --- his hand
		want = 14 if s.pressed() != "" else maxi(want - 1, 0)
		if empty > 0:
			empty -= 1
			if empty == 0:
				s.hold("baseball")
		elif want > 0 and s.standing:
			want = 0
			empty = reload
			s.hold("")
			nico.set_state("throw")
			Audio.sfx("throw")
			var fresh: Things.Ball = Things.Ball.put(room, nico.position + Vector2(-12, 0), Vector2(-5.0, 0), 28.0)
			fresh.lane = s.lane
			balls.append(fresh)
		# --- her feet: she never walks away from a ball that is on its way to her
		if s.running:
			plate.since += 1
		var coming := balls.any(func(b): return b.lane == plate.lane and b.position.x > PLATE.x)
		if plate.swing > 0:
			plate.swing -= 1
			tess.scripted_anim = "swing" if plate.swing > 0 else ""
		elif plate.since >= every and not coming:
			plate.since = 0
			plate.set = 0
			plate.stops += 1
			plate.lane = (plate.lane + 1 + randi() % 2) % LANES.size()
		elif Act4Stall.go(tess, Vector2(PLATE.x, LANES[plate.lane]), 170.0):
			plate.set += 1
			if plate.set == 4 or plate.set == 15:        # two taps on the boards: she is ready
				Things.Clatter.make(["bat_tap", "clack", "weapon_hit_blunt"], -14.0)
				room.spawn_fx("dust_step", tess.position + Vector2(-12, 1), 0.0)
		# --- the balls
		for b in balls.duplicate():
			var before: float = b.position.x
			b.step()
			if before > PLATE.x and b.position.x <= PLATE.x and b.lane == plate.lane and plate.set >= 10 and plate.swing == 0:
				b.struck = true
				b.v = Vector2(-9.0, 0)
				plate.swing = 18
				plate.set = -30                  # she looks after it before she taps her bat again: two strikes a stop at best
				tess.scripted_anim = "swing"
				Things.Clatter.make(["bat_crack", "weapon_hit_blunt"])
				room.spawn_fx("hit_light", b.position + Vector2(-4, 0), 28.0)
				room.impulse(Vector2(-1, 0), 1.5)
			elif b.position.x <= RACK_X + 6.0:
				balls.erase(b)
				_lands(room, s, b)
				if b.struck:
					glad -= 1
					if glad <= 0 and s.hits < s.goal and s.remark("a4_strikes_hit"):
						glad = randi_range(2, 3)
				else:
					s.remark("a4_strikes_miss", 1.4)
				b.queue_free()
		s.flying = balls.size()
		if not warned and s.left <= 600:
			warned = true
			s.tell("a4_strikes_time")
	for b in balls:
		if is_instance_valid(b):
			b.queue_free()
	s.hush()
	await s.finish()
	return s.why

## What a ball does at the racks: three plates for a strike, one for a stray.
func _lands(room: Node, s: Act4Stall, b: Things.Ball) -> void:
	var fell: int = racks[b.lane].knock(3 if b.struck else 1)
	if b.struck:
		s.hit()
	else:
		s.miss()
	if fell > 0:
		Things.Clatter.make(["plates", "bottle_break"], 0.0 if b.struck else -6.0)
	else:
		Things.Clatter.make(["clack", "crate_break"], -8.0)
	room.spawn_fx("hit_light", b.position, b.z)

func _siren(room: Node, gabby: NPC) -> bool:
	GameState.add_cash(int(num("stalls", "prize", 10.0)))
	Things.Clatter.make(["siren", "alarm"])
	Audio.sfx("crowd_cheer", -6.0)
	Things.Stars.rain(room, 330.0, 360.0 - world.playfield_visible_h())
	pose(room.player, "cheer")
	var on := await _lines(room, "a4_strikes_win", {"strand_barker": gabby})
	pose(room.player, "")
	return on

## The clock has run out. One last plate cannot stand the quiet.
func _scared(room: Node, gabby: NPC, tess: NPC) -> bool:
	if not await _beat(room, 0.7):
		return false
	for r in racks:
		if r.knock(1) > 0:
			Things.Clatter.make(["plates", "bottle_break"], -4.0)
			break
	return await _beat(room, 0.6) and await _lines(room, "a4_strikes_lose", {"strand_barker": gabby, "tess_fair": tess})

## Nico watches, hands in his pockets: four balls thrown up, four hit, three racks empty, and the last one rings the siren.
## A press and she is done at once.
func _watch(room: Node, gabby: NPC, tess: NPC) -> bool:
	for r in racks:
		r.again = 100000                     # they stay empty this time
	if not await _places(room, [[room.player, Vector2(440, 262)], [tess, PLATE]]):
		return false
	face(gabby, -1)
	face(tess, -1)
	face(room.player, -1)
	var quick := false
	for i in 4:
		if not quick:
			quick = not await _toss(room, tess, i)
			if not valid(room):
				return false
		if quick and i < 3 and racks[[1, 0, 2][i]].knock(8) > 0:
			Things.Clatter.make(["plates", "bottle_break"])
	pose(tess, "")
	Things.Clatter.make(["siren", "alarm"])
	if not await _beat(room, 0.7):
		return false
	var on := await say(room, "a4_strikes_skip")
	hurry = false
	return on

## One ball up, a crack, and where it went. False when a press cut it short.
func _toss(room: Node, tess: NPC, i: int) -> bool:
	var b := Things.Ball.put(room, PLATE + Vector2(-9, 1), Vector2.ZERO, 26.0)
	b.vz = 2.7
	b.fall = 0.135
	var to: Vector2 = SIREN if i == 3 else Vector2(RACK_X, LANES[[1, 0, 2][i]])
	for n in 72:
		await get_tree().physics_frame
		if not valid(room):
			return false
		if hurry or Input.is_action_just_pressed("ui_accept") or Input.is_action_just_pressed("interact") or Input.is_action_just_pressed("punch"):
			b.queue_free()
			pose(tess, "")
			return false
		if n == 32:
			pose(tess, "swing")
		if n == 40:
			b.struck = true
			b.fall = 0.0
			b.vz = (HOOK_UP - b.z) / 14.0 if i == 3 else 0.0
			b.v = (to - b.position) / 14.0
			Things.Clatter.make(["bat_crack", "weapon_hit_blunt"])
		if n == 54:
			pose(tess, "")
			b.queue_free()
			if i < 3:
				racks[[1, 0, 2][i]].knock(8)
				Things.Clatter.make(["plates", "bottle_break"])
		elif n < 54:
			b.step()
	return true

## The smallest walrus from the hook, from hand to hand, and three boxes.
func _prize(room: Node, gabby: NPC, tess: NPC) -> bool:
	open(room, 425.0, 1.15)
	var nico: Player = room.player
	var his := Vector2(408, 264)
	if not await _places(room, [[nico, his], [tess, Vector2(442, 260)]]):
		return false
	face(nico, 1)
	if not await _beat(room, 0.25):
		return false
	tess.held = ""                           # the bat goes back on its hook
	tess.weapon_spr.visible = false
	face(tess, 1)
	face(gabby, -1)
	var plush := Things.Plush.put(room, HOOK, HOOK_UP)
	pose(gabby, "offer")
	await _hand_on(room, plush, COUNTER + Vector2(-10, 1), 27.0, 0.5)
	await _hand_on(room, plush, Vector2(450, 261), 27.0, 0.45)
	pose(gabby, "")
	face(tess, -1)
	pose(tess, "offer")
	await _hand_on(room, plush, his + Vector2(8, 1), 27.0, 0.45)
	if not valid(room):
		return false
	plush.queue_free()
	Audio.sfx("pickup")
	Things.Carried.give(nico)
	owed = false
	# she pats its head and then, after a moment, his
	for i in 2:
		pose(tess, "")
		if not await _beat(room, 0.35):
			return false
		pose(tess, "offer")
		if not await _beat(room, 0.4):
			return false
	pose(tess, "")
	face(tess, -1)
	return await say(room, "a4_strikes_prize")

func _hand_on(room: Node, plush: Things.Plush, to: Vector2, up: float, secs: float) -> void:
	var from := plush.position
	var high := -plush.skin.position.y
	var n := int(secs * 60.0)
	for i in n:
		await get_tree().physics_frame
		if not valid(room):
			return
		if hurry:
			break
		var k := smoothstep(0.0, 1.0, (i + 1) / float(n))
		plush.position = from.lerp(to, k)
		plush.skin.position.y = -lerpf(high, up, k)
	if hurry:
		plush.position = to
		plush.skin.position.y = -up

# ================================================================ the high striker
## What sort of blow it is: 0 any, 1 the end of a chain, 2 a heavy move out of a manual. The better the blow, the more of the
## tower rings the bell.
const FINISHERS := ["punch_c", "kick_c", "kick_triple", "dropkick", "slam_land", "guard_counter", "shoulder"]
const HEAVY := ["oath_breaker", "dragon_uppercut", "rising_kick", "heel_drop", "back_breaker", "hurricane_kick", "slide_tackle", "spin_sweep"]
const TOPS := [0.25, 0.334, 0.5]

func _weight(blow: String) -> int:
	return 2 if blow in HEAVY else 1 if blow in FINISHERS else 0

func use_striker(room: Node, _prop: Prop) -> void:
	var ed: NPC = room.find_npc("strand_ed")
	if ed == null or not _open_to_him():
		await Act4.look(room, "striker")
		return
	await _striker(room, ed)

## Nico keeps his hands and feet here (Act4Stall "free"): any blow of his on the pad counts.
func _striker(room: Node, ed: NPC) -> void:
	_fixtures(room)
	var nico: Player = room.player
	var every := num("stalls", "tower", 60.0)
	var s := Act4Stall.new(self, room, {"id": "striker", "free": true, "spot": PAD, "goal": 1, "secs": num("stalls", "patience", 45.0), "timer": false,
		"grace": 0.0, "who": {"strand_ed": ed, "tess_fair": _she_watches(room)}})
	var walrus := _sits(room, PAD + Vector2(-34, 6))
	var bad := 0
	var first := false                       # the bell of his life
	var was_out := false                     # his fist was out on the tick before
	var kind := 0
	var rest := 99                           # ticks since the last blow that counted
	toast("a4_striker_keys")
	if await s.begin():
		face(ed, -1)
		pose(ed, "offer")                    # with two fingers
		s.hold("mallet")
		tower.free = false
	while await s.tick():
		if s.t == 24:
			pose(ed, "")
		tower.at = pingpong(s.t / every, 1.0)
		var blow: bool = nico.state == "attack"
		var w := _weight(nico.atk_id) if blow else 0
		tower.good = TOPS[w]
		var out: bool = blow and nico.attack_phase() == 1
		var fresh := out and not was_out
		was_out = out
		rest += 1
		if nico.held != "mallet":            # he has thrown it away
			s.why = "left"
			break
		if not fresh or absf(nico.position.x - PAD.x) > 34.0 or nico.position.y > 268.0 or (rest < 36 and w <= kind):
			continue
		rest = 0
		kind = w
		var k := tower.at
		var rang: bool = k >= 1.0 - TOPS[w]
		tower.blow(k, rang)
		room.spawn_fx("dust_land", Vector2(PAD.x, PAD.y), 0.0)
		if rang:
			s.hits += 1
			_bell(room)
			s.tell("a4_striker_bell")
			first = _champion(room)
			for i in 45:                     # he stands there with the mallet in his hand and hears it
				if not await s.beat():
					break
			continue
		Things.Clatter.make(["board", "weapon_hit_metal"], -4.0)
		s.tell("a4_striker_low" if k < 1.0 / 3.0 else "a4_striker_mid" if k < 0.6 else "a4_striker_high")
		bad += 1
		if bad >= 3:
			s.why = "lever"
			break
	if s.why == "lever":
		s.hold("")
		await _lever(room, s)
	if tower != null and is_instance_valid(tower):
		tower.free = true
		tower.good = TOPS[0]
	if not await s.finish():
		return
	if walrus:
		walrus.queue_free()
	pose(ed, "")
	if first:
		save()                               # not before the mallet is back with Ed
		toast("a4_striker_won", UIKit.MUSTARD)
	if s.why == "won" and s.speaker("tess_fair") != null and await wait(room, 1.0):
		await bubbles(room, "a4_striker_bell_tess", {"tess_fair": s.speaker("tess_fair")})

func _bell(room: Node) -> void:
	Things.Clatter.make(["striker_bell", "lift_bell", "perfect_guard"])
	room.do_hitstop(4)
	room.impulse(Vector2(0, -1), 3.0)

## The first bell of his own: thirty dollars and his name on the board. False when it hangs there already.
func _champion(room: Node) -> bool:
	if has("a4_striker_won"):
		return false
	flag("a4_striker_won")
	GameState.add_cash(int(num("stalls", "bell", 30.0)))
	Things.Board.put(room, NAME_BOARD)
	return true

## Nobody plays with a walrus in his arms: it sits beside him and watches. Null when he has none.
func _sits(room: Node, at: Vector2) -> Things.Plush:
	return Things.Plush.put(room, at, Things.Plush.TALL * 0.5 - 0.5) if room.player.rest_pose == "hold_prize" else null

## Three misses: Birdie comes past, looks at the tower, looks at him, and taps the lever with one finger.
func _lever(room: Node, s: Act4Stall) -> void:
	var b: NPC = room.find_npc("birdie")
	var here := b != null
	var side := -1 if room.player.position.x > PAD.x else 1
	if not here:
		b = person(room, "birdie", Vector2(room.cam_right() + 24.0, LEVER.y), {"mode": "stall", "facing": -1})
	var note := Act4Stall.borrow(b)
	var home := b.position
	while not Act4Stall.go(b, LEVER, 118.0):
		if not await s.beat():
			return
	for look in [["look_up", -1, 36], ["", side * -1, 40], ["offer", -1, 9]]:
		face(b, look[1])
		pose(b, look[0])
		for i in look[2]:
			if not await s.beat():
				return
	tower.at = 1.0
	tower.blow(1.0, true)
	_bell(room)
	pose(b, "")
	face(b, 1 if room.player.position.x > b.position.x else -1)
	await bubbles(room, "a4_striker_birdie", {"birdie": b})
	if not valid(room) or not is_instance_valid(b):
		return
	Act4Stall.give_back(note)
	if here:                                 # back to where she sat
		walk(room, b, home, 60.0)
	else:
		b.walk_speed = 90.0
		b.pass_dir = -1
		b.mode = "pass"

# ================================================================ the duck pond
func use_ducks(room: Node, _prop: Prop) -> void:
	var oops: NPC = room.find_npc("strand_juggler")
	if oops == null or not _open_to_him():
		await Act4.look(room, "ducks")
		return
	if GameState.stage == "a4_sunrise":
		await Act4.look(room, "ducks")       # they are still going round
	await _ducks(room, oops)

## Cousin Oops stands so close to his ducks that ACTION finds him first.
func talk_strand_juggler(room: Node, npc: NPC) -> bool:
	if not _open_to_him():
		return await Act4.look(room, "ducks")
	if await say(room, "a4_post_juggler"):
		await _ducks(room, npc)
	return true

func _ducks(room: Node, oops: NPC) -> void:
	if await ask(room, "a4_ducks_ask", ["Five balls.", "Leave them be."]) != 0 or not valid(room):
		return
	_fixtures(room)
	var nico: Player = room.player
	var flight := int(num("stalls", "flight", 26.0))
	var walrus := _sits(room, POND + Vector2(-24, 4))
	# on a phone the top of the picture is cut off and the count covers the middle of the gallery: he stands to the left of it
	var aside := 70.0 if world.playfield_visible_h() < 330.0 else 0.0
	var s := Act4Stall.new(self, room, {"id": "ducks", "spot": POND, "facing": 1, "balls": 5, "hud": "a4_ducks", "lamps": true, "cam": POND.x + aside,
		"who": {"strand_juggler": oops, "tess_fair": _she_watches(room)}})
	var balls: Array = []
	var empty := 0
	var want := 0
	var thrown := 0
	if await s.begin():
		s.hold("baseball")
	while await s.tick():
		want = 14 if s.pressed() != "" else maxi(want - 1, 0)
		if empty > 0:
			empty -= 1
			if empty == 0 and s.balls > 0:
				s.hold("baseball")
		elif want > 0 and s.balls > 0 and s.standing:
			want = 0
			empty = int(num("stalls", "ball", 21.0))
			s.balls -= 1
			s.hold("")
			nico.set_state("throw")
			Audio.sfx("throw")
			var fresh: Things.Ball = Things.Ball.put(room, POND - Vector2(0, 1), Vector2.ZERO, 30.0)
			fresh.vz = (POND.y - Things.Ducks.HEIGHT - 30.0) / flight
			fresh.shrink = 0.012
			balls.append(fresh)
		for b in balls.duplicate():
			b.step()
			if b.t < flight:
				continue
			balls.erase(b)
			thrown += 1
			var d := pond.at(b.position.x, num("stalls", "duck", 9.0))
			if d >= 0:
				pond.flat[d] = 0
				GameState.add_cash(1)
				room.float_text(Vector2(b.position.x, POND.y - 100.0), "$1", UIKit.CASHC)
				Things.Clatter.make(["tin_hit", "metal_clang"], -4.0)
				s.hit("a4_ducks_hit" if thrown % 2 == 1 else "")
			else:
				Things.Clatter.make(["board", "clack", "weapon_hit_blunt"], -8.0)
				s.miss("a4_ducks_miss" if thrown % 2 == 1 else "")
			room.spawn_fx("hit_light", Vector2(b.position.x, POND.y), POND.y - Things.Ducks.HEIGHT)
			b.queue_free()
		s.flying = balls.size()
	for b in balls:
		if is_instance_valid(b):
			b.queue_free()
	if pond != null and is_instance_valid(pond):
		pond.up_again()
	if await s.finish():
		if walrus:
			walrus.queue_free()
		await bubbles(room, "a4_ducks_end", {"strand_juggler": oops})
