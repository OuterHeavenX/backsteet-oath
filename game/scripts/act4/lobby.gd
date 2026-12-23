extends Act4Part
## The Atrium with the cake and the bell, Mr. Tuck's supper, the lift. Called by act4.gd; the words are in
## tools/content/act4/text_*.py, the plan is docs/ACT_FOUR.md, how scenes are made is in README.md beside this file.
##
## Flags of its own beside the plan's: a4_cake_offered (the porter has asked once), a4_cake_there (it reached the lifts, so the first
## bell never rings), a4_tuck_met and a4_lift_ride (these boxes have been read: whoever tries again gets on with it).
## All its clocks count ticks of the game (`tick`), so they stand still in menus and while a text box is open.

const Door := preload("res://scripts/act4/lift_door.gd")
const Lamps := preload("res://scripts/act4/desk_lamps.gd")
const Ride := preload("res://scripts/act4/lift_ride.gd")

const LATE := "a4_bell_out & !act4_done"
const GOLD := Color(1.0, 0.86, 0.36)
const GREEN := Color(0.66, 1.0, 0.74)
const CAKE_TO := 1080.0             # here he has arrived with it
const HATCH := Vector2(1400, 236)
const GUEST_LIFT := 1180.0
const FLOOR_DOOR := 870.0
const HOME_DOOR := 90.0
const SILVER := 3                  # so many cloches may lie about
## The men of the house while everybody is still polite: sheet, place. Afterwards they are the wave a1.
const STAFF := [["desk_brawler", Vector2(272, 238)], ["desk_blocker", Vector2(790, 238)], ["desk_brawler", Vector2(1108, 246)],
	["desk_thrower", Vector2(1288, 250)]]
const GUESTS := [["townb", Vector2(400, 246), "cake_tip_1"], ["townd", Vector2(620, 262), "cake_tip_2"], ["townb", Vector2(860, 252), "cake_tip_3"]]
const FLOORS := [[4, "f4"], [8, "f8"], [12, "f12"], [20, "f20"], [27, "f27"]]

var _staff: Array = []
var _guests: Array = []
var _door: Node2D = null            # the lift in the Atrium, or the door of the floors inside it
var _way_out: Node2D = null         # inside: the double doors to the Atrium
var _lamps: Node2D = null
var _ride: Node2D = null
var _cake := false                  # he carries it and everybody is lovely
var _run_end := ""                  # what came of the bellhop's run: "rung" or "stopped"
var _ring_from := 0                 # from this tick on Nico may ring again
var _jam := 0                       # Tess on the loudspeakers: 1 speaking, 2 he has answered, 3 all said
var _ajar := false                  # the door of the floors stands open: CLOSE does something
var _shut := false                  # CLOSE has been pressed

func enter(room: Node) -> void:
	_staff = []
	_guests = []
	_door = null
	_way_out = null
	_lamps = null
	_ride = null
	_cake = false
	_run_end = ""
	_ring_from = 0
	_jam = 0
	_ajar = false
	_shut = false
	match str(room.room_id):
		"up_lobby": _enter_lobby(room)
		"up_lift": _enter_lift(room)

func defeat(room: Node, _retrying: bool) -> void:
	if room and str(room.room_id) in ["up_lobby", "up_lift"]:
		Audio.duck_music(false)

## Once the switchboard is Tess's he gets up at Tuck's lift, and the lift begins its ride again.
func retry_up_lobby() -> String:
	return "x:1010" if GameState.check("stage==a4_tower & a4_bell_out & !a4_lobby_clear") else ""

func retry_up_lift() -> String:
	return "door:lobby" if GameState.check("stage==a4_tower & !a4_lift_done") else ""

# ---------------------------------------------------------------- small things both rooms need
## One tick of play. Menus, hit-stop of the whole tree and open text boxes do not count.
func tick(room) -> bool:
	if not valid(room):
		return false
	var t: int = room.ticks
	while true:
		await get_tree().physics_frame
		if not valid(room):
			return false
		if room.ticks != t and not world.dialogue_active():
			if room.ticks % 20 == 0:
				_clear_silver(room, SILVER)
			return true
	return false

## The waiters throw their cloches, and nobody picks them up: the oldest are the first to go.
func _clear_silver(room, keep: int) -> void:
	var lying: Array = room.pickups.filter(func(k): return is_instance_valid(k) and k.weapon_id == "cloche" and k.z <= 0.0)
	for i in lying.size() - keep:
		var k: Pickup = lying[i]
		room.pickups.erase(k)            # nobody bends down for it any more
		var tw := k.create_tween()
		tw.tween_property(k, "modulate:a", 0.0, 0.5)
		tw.tween_callback(k.queue_free)

func ticks(room, n: int) -> bool:
	for i in n:
		if not await tick(room):
			return false
	return valid(room)

## A pause while his hands are off, which a tap cuts short.
func beat(room, secs: float) -> bool:
	for i in int(secs * 60.0):
		if not await tick(room):
			return false
		if i > 12 and tapped():
			break
	return valid(room)

func tapped() -> bool:
	return ["ui_accept", "interact", "punch"].any(func(a): return Input.is_action_just_pressed(a))

## Captions under a fight. Once nobody is left to fight, a tap takes the next line.
func broadcast(room, id: String) -> bool:
	for row in Content.captions.get(id, []):
		world.hud.caption(Content.character_name(str(row[0])), Story.format_text(str(row[1])), float(row[2]))
		for i in int(float(row[2]) * 60.0):
			if not await tick(room):
				return false
			if i > 20 and room.enemies_alive() == 0 and tapped():
				break
	return valid(room)

## Like bubbles(), for people who may be gone before they have finished.
func says(room, id: String, who: Dictionary = {}) -> bool:
	for row in Content.bubbles.get(id, []):
		var k := str(row[0])
		if who.has(k) and not is_instance_valid(who[k]):
			return valid(room)
		if not await speak(room, who[k] if who.has(k) else k, str(row[1])):
			return false
	return valid(room)

## A bubble, but only when there is a place for it: three fit on the screen, and a fourth would be swallowed.
func speak(room, who, text: String, secs: float = 0.0) -> bool:
	for i in 240:
		if not valid(room):
			return false
		var up: Array = room.bubbles.filter(func(b): return is_instance_valid(b) and not b.is_queued_for_deletion())
		var him = who if who is Actor else figure(room, str(who))
		if up.size() < 3 or up.any(func(b): return b.who == him):
			break
		await get_tree().physics_frame
	return await bubble(room, who if not who is Object or is_instance_valid(who) else "", text, secs)

## Everybody stops talking.
func hush(room) -> void:
	for b in room.bubbles:
		if is_instance_valid(b):
			b.queue_free()

## One line of BUBBLES[id].
func one(room, id: String, i: int, who, secs: float = 0.0) -> bool:
	var row: Array = Content.bubbles.get(id, [])[i]
	return await speak(room, who if is_instance_valid(who) else str(row[0]), str(row[1]), secs)

## The first of these sounds that exists: the right one, or what stands in for it.
func sound(ids: Array, db: float = 0.0) -> void:
	for id in ids:
		if Audio.has_sfx(id):
			Audio.sfx(id, db, 0.0)
			return

func ding() -> void:
	sound(["lift_bell", "desk_bell", "perfect_guard"], -5.0)

## The first pose of these that his sheet has.
func pose_of(a, names: Array) -> void:
	for n in names:
		if is_instance_valid(a) and a.has_pose(n):
			a.scripted_anim = n
			return

func bow(room, a, secs: float = 0.7) -> void:
	pose_of(a, ["bow", "pickup"])
	if await wait(room, secs) and is_instance_valid(a):
		a.scripted_anim = ""

func turn_to(a, who) -> void:
	if is_instance_valid(a) and is_instance_valid(who) and absf(who.position.x - a.position.x) > 1.0:
		a.facing = 1 if who.position.x > a.position.x else -1

func near(a, b, dx: float, dy: float) -> bool:
	return is_instance_valid(a) and is_instance_valid(b) and absf(a.position.x - b.position.x) < dx and absf(a.position.y - b.position.y) < dy

## Somebody goes to a place that may move meanwhile, while the game goes on. False when he or the room is gone.
func go_after(room, a: Actor, to: Callable, speed: float, close_by: float = 4.0, limit: int = 1200) -> bool:
	for i in limit:
		if not await tick(room) or not is_instance_valid(a):
			return false
		var d: Vector2 = to.call() - a.position
		if d.length() <= maxf(close_by, speed / 60.0):
			break
		a.position += d.normalized() * speed / 60.0
		if absf(d.x) > 1.0:
			a.facing = 1 if d.x > 0.0 else -1
		pose_of(a, ["run"] if speed > 110.0 else ["walk"])
	if is_instance_valid(a):
		a.scripted_anim = ""
	return valid(room) and is_instance_valid(a)

## He is on his feet and has nothing in hand that has to be finished first.
func settled(room) -> bool:
	for i in 180:
		if room.player.dead:
			return false
		if room.player.state in ["idle", "walk", "run", "carry"]:
			return true
		if not await tick(room):
			return false
	return valid(room) and not room.player.dead

func man(room, wid: String) -> Enemy:
	for a in room.actors:
		if is_instance_valid(a) and a is Enemy and not a.dead and a.wave_id == wid:
			return a
	return null

func left(room, wid: String) -> int:
	return int(room.wave_alive.get(wid, 0)) if room.active_waves.has(wid) else 0

## Who comes with a wave in this round of the game, for those of them who stand there before it begins: New Game+ adds one man
## and gives another a club.
func faces(room, wid: String) -> Array:
	var out := []
	for e in room._wave_def(wid).get("enemies", []):
		for i in (int(e[1]) if e is Array else 1):
			out.append({"id": e[0]} if e is Array else e)
	return room.ngplus_wave(out) if GameState.ng_cycle > 0 else out

## A wave begins, and whoever of these people is on the screen is one of its men from now on, on the very spot. The others
## come in from the side as usual.
func swap_in(room, wid: String, people: Array) -> void:
	room.start_wave(wid)
	for n in people:
		if not is_instance_valid(n):
			continue
		if room.on_screen(n, 0):
			for q in room.wave_queue:
				if q[2] == wid and not q[1].has("x") and str(q[1].get("sprite", q[1].id)) == n.char_id:
					q[0] = room.ticks
					q[1]["x"] = n.position.x
					q[1]["y"] = n.position.y
					q[1]["facing"] = n.facing
					break
		if n.held != "" and n.held != "umbrella":
			room.spawn_weapon_pickup(n.held, room.clamp_ground(n.position + Vector2(20, 8)), -1, 2.0)
		room.remove_npc(n)
	room.wave_queue.sort_custom(func(a, b): return a[0] < b[0])
	people.clear()

func lift_door(room, x: float, is_open: bool, light: Color = Color(1.0, 0.86, 0.62)) -> Node2D:
	var d := Door.new()
	d.light = light
	d.setup(room, x, is_open)
	return d

func pay(room, n: int) -> void:
	GameState.add_cash(n)
	Audio.sfx("cash")
	room.float_text(room.player.position + Vector2(0, -66), "+$%d" % n, GOLD)

# ---------------------------------------------------------------- the Atrium
func _enter_lobby(room: Node) -> void:
	if GameState.stage == "a4_uptown":
		stage("a4_tower")
	_door = lift_door(room, GUEST_LIFT, has("a4_lobby_clear"))
	_door.glass = _painted(room)
	_lamps = Lamps.new()
	room.glow_back.add_child(_lamps)
	if GameState.check(LATE):
		_lights_out(room, 0.01)
		_lamps.all_red()
	else:
		Audio.play_ambient("fountain_loop", -22.0)      # through the revolving doors
	if GameState.stage != "a4_tower":
		return
	if has("a4_lobby_clear"):
		_tuck_at_his_desk(room)
	elif not has("a4_bell_out"):
		var sheets: Array = faces(room, "a1").map(func(e): return str(e.id))
		for s in STAFF:
			var i := sheets.find(s[0])
			_staff.append(room.spawn_npc("desk", sheets.pop_at(maxi(i, 0)), s[1], {"talk": false, "facing": -1}))
		if not has("a4_cake_done"):
			for g in GUESTS:
				_guests.append(room.spawn_npc(g[0], g[0], g[1], {"talk": false, "facing": 1}))
			person(room, "porter", Vector2(322, 256), {"facing": -1})

func _painted(room) -> bool:
	return room.vis.moods.any(func(m): return m.name == "late")

## The picture 'late': no chandelier, forty red lamps. Until the room has that picture it is only darkened.
func _lights_out(room, secs: float) -> void:
	room.vis.refresh_state(secs)
	if not _painted(room):
		room.vis.set_darkness(0.62, secs)
	room.vis.add_follow_light(_lamps, 190.0, Color(1.0, 0.24, 0.18), 0.5, Vector2.ZERO)

# ---------------------------------------------------------------- the cake
func a4_cake(room: Node) -> void:
	var p: Player = room.player
	var again := has("a4_cake_offered")
	var porter := person(room, "porter", Vector2(322, 256))
	if not await go_after(room, porter, func(): return p.position, 165.0, 28.0) or not await settled(room):
		return
	turn_to(porter, p)
	flag("a4_cake_offered")
	p.drop_weapon()
	p.equip_weapon("cake_box", 1)
	p.set_calm({"speed": num("cake", "speed", 84.0), "act": false, "drop": false, "keys": ["interact", "punch", "kick", "guard"]})
	p.set_state("carry")
	p.overhead = 20.0                  # words stay above the box
	_cake = true
	toast("cake")
	_porter_trots(room, porter, "cake_again" if again else "a4_cake")
	var how := await _carry(room)
	_cake = false
	if is_instance_valid(p):
		p.overhead = 0.0
	if how != "":
		hush(room)
	if how == "cake_there":
		await _cake_arrives(room)
	elif how != "":
		flag("a4_cake_done")
		save()
		Story.busy = true          # the men wait until this has been said
		var who = _nearest(_staff, p)
		turn_to(who, p)
		if await says(room, how, {"desk": who} if who else {}):
			Story.busy = false

## He talks on the way, and then he has other troubles.
func _porter_trots(room, porter: NPC, id: String) -> void:
	porter.walk_speed = 100.0
	porter.follow_target = room.player
	porter.follow_gap = 30.0
	porter.overhead = 20.0             # what he says is not to hide the cake beside him
	porter.mode = "follow"
	for row in Content.bubbles.get(id, []):
		if not _cake or not is_instance_valid(porter):
			break
		if not await speak(room, str(row[0]), str(row[1])):
			return
	_hurry_off(porter, -1)

func _hurry_off(n, dir: int) -> void:
	if is_instance_valid(n):
		n.scripted_anim = ""
		n.pass_dir = dir
		n.mode = "pass"

func _nearest(list: Array, p: Actor) -> Actor:
	var best: Actor = null
	for n in list:
		if is_instance_valid(n) and (best == null or absf(n.position.x - p.position.x) < absf(best.position.x - p.position.x)):
			best = n
	return best

## With the box in his arms. Returns how it ended: "cake_there", or the bubbles for having thrown it, put it down, hit somebody
## with it in his arms or taken too long; "" when he has carried it out of the room.
func _carry(room) -> String:
	var p: Player = room.player
	var until_t: int = room.ticks + int(num("cake", "late", 3600.0))
	var paid := {}
	var bowed := false
	var mused := false
	while await tick(room):
		var x := p.position.x
		if p.held != "cake_box":
			_hands_back(p)
			return "cake_thrown"
		if x >= CAKE_TO:
			return "cake_there"
		if room.ticks > until_t:
			_hands_back(p)
			return "cake_late"
		if p.consume("guard"):
			_hands_back(p)
			p.drop_weapon()
			return "cake_down"
		var blow := "punch" if p.consume("punch") else ("kick" if p.consume("kick") else "")
		if blow != "":
			var victim := _in_front(p)
			_hands_back(p)
			if victim == null:
				p.throw_held()
				return "cake_thrown"
			p.start_attack("kick")
			_ouch(room, victim)
			return "cake_hit"
		if p.consume("interact"):
			var ctx: Dictionary = room.find_context(p)
			if not (ctx.get("node") is Prop) or not await Act4.look(room, str(ctx.node.talk)):
				_hands_back(p)
				p.throw_held()
				return "cake_thrown"
		if not bowed and x > 206.0 and not _staff.is_empty():
			bowed = true
			turn_to(_staff[0], p)
			bow(room, _staff[0], 1.4)
			says(room, "cake_rope", {"desk": _staff[0]})
		for i in _guests.size():
			if not paid.has(i) and is_instance_valid(_guests[i]) and absf(x - _guests[i].position.x) < 46.0:
				paid[i] = true
				turn_to(_guests[i], p)
				pay(room, 1)
				says(room, GUESTS[i][2], {GUESTS[i][0]: _guests[i]})
		if not mused and x > 980.0:
			mused = true
			says(room, "cake_nico")
	return ""

## The quiet walk is over; whatever he holds stays in his arms.
func _hands_back(p: Player) -> void:
	p.set_calm({})
	p.set_state("carry" if p.is_carrying_heavy() else "idle")

func _in_front(p: Player) -> Actor:
	for n in _staff + _guests:
		if near(n, p, 48.0, 20.0) and (n.position.x - p.position.x) * p.facing > -6.0:
			return n
	return null

func _ouch(room, n: Actor) -> void:
	if await ticks(room, 8) and is_instance_valid(n):
		Audio.sfx("kick_light")
		pose_of(n, ["hurt_high"])
		if await ticks(room, 22) and is_instance_valid(n):
			n.scripted_anim = ""

## A doorman takes the box, lifts the lid, smells it, and the house goes quiet.
func _cake_arrives(room) -> void:
	var p: Player = room.player
	flag("a4_cake_there")
	flag("a4_cake_done")
	_hands_back(p)
	open(room, CAKE_TO + 8.0, 1.12)
	p.held = ""
	p.weapon_spr.visible = false
	p.set_state("idle")
	pay(room, 5)
	save()
	var d: Actor = _nearest(_staff, p)
	if d:
		d.equip_weapon("cake_box", 1)
		turn_to(d, p)
		turn_to(p, d)
	if not await one(room, "cake_arrive", 0, d):
		return
	pose_of(d, ["pickup"])
	Audio.duck_music(true)
	if room.vis.life:
		room.vis.life.set_spin("chandelier", 0.0, 0.4)
	for n in _staff + _guests:
		turn_to(n, d)
	if not await beat(room, 1.1):
		return
	if is_instance_valid(d):
		d.scripted_anim = ""
	if not await one(room, "cake_arrive", 1, d):
		return
	Audio.duck_music(false)
	close(room)

# ---------------------------------------------------------------- the line and the bell
func a4_lobby(room: Node) -> void:
	lock(room, "up_lobby a4_lobby")
	if not has("a4_bell_out") and not await _the_line(room):
		return
	if await _tuck_comes(room) and await _tuck_fights(room):
		await _lift_is_free(room)

func _the_line(room) -> bool:
	for g in _guests:
		_hurry_off(g, -1 if is_instance_valid(g) and g.position.x < 720.0 else 1)
	if room.vis.life:
		room.vis.life.set_spin("chandelier", 6.0, 1.0)
	swap_in(room, "a1", _staff)
	var t0: int = room.ticks
	var told := false
	var first := bool(has("a4_cake_there"))      # the cake arrived: the first bell never rings
	var runs := int(num("bell", "max_calls", 3.0)) - (1 if first else 0)
	var next: int = t0 + int(num("bell", "first", 240.0)) + (int(num("bell", "every", 720.0)) if first else 0)
	var run := 0
	var stopped := 0
	var hop: Enemy = null
	var out := false                             # a bellhop is on his way
	while await tick(room):
		var age: int = room.ticks - t0
		if age < 70:                             # they form up before anybody lifts a hand
			for a in room.actors:
				if a is Enemy and a.wave_id == "a1" and not a.has_meta("lined_up"):
					a.set_meta("lined_up", true)
					a.hold = true
					if not told:
						told = true
						says(room, "lobby_start", {"desk": a})
		elif age == 70:
			_at_ease(room)
		if left(room, "a1") <= 1:
			break
		if out:
			if hop == null:
				hop = man(room, "hop")
				if hop:
					says(room, "bell_run_%d" % run, {"desk": hop})
					if run == 1:
						toast("bell")
				continue
			if _run_end == "" and is_instance_valid(hop) and near(hop, room.player, 16.0, 9.0) and not room.player.state in ["knockdown", "getup"]:
				_run_end = "stopped"
			if _run_end == "rung":
				_run_end = "back"
				sound(["desk_bell", "perfect_guard"])
				room.start_wave("bell%d" % run)
				_you_rang(room, "bell%d" % run)
			elif _run_end == "stopped" or not is_instance_valid(hop) or hop.dead:
				if is_instance_valid(hop):
					stopped += 1
					_resigns(room, hop, stopped)
				out = false
			elif _run_end == "gone":
				out = false
				room.on_enemy_defeated(hop)
				room.remove_actor(hop)
			if not out and run >= runs:
				break
		elif room.ticks >= next:
			run += 1
			next = room.ticks + int(num("bell", "every", 720.0))
			hop = null
			out = true
			_run_end = ""
			room.errand_done.erase("ring:0")
			room.errand_done.erase("back:0")
			room.start_wave("hop")
	if not valid(room):
		return false
	_at_ease(room)
	_tess_jams(room)
	room.close_wave("hop")
	if out and is_instance_valid(hop) and not hop.dead:      # there is no bell left to run for
		_resigns(room, hop, stopped + 1)
	while await tick(room):
		if room.player.dead:
			continue
		if room.enemies_alive() == 0 and room.wave_queue.is_empty() and _jam >= 2:
			return true
	return false

## The line has formed up: they may fight.
func _at_ease(room) -> void:
	for a in room.actors:
		if a is Enemy and a.wave_id == "a1" and a.has_meta("lined_up"):
			a.hold = false

## The errand of the bellhop (encounters.json, wave `hop`): to the bell, and when it has rung, back to the hatch.
func errand_ring(_room: Node, e: Enemy, event: String, _spot: int) -> void:
	if event == "broken":
		_run_end = "stopped"
		return
	_run_end = "rung"
	e.errand = {"kind": "back", "ticks": 1, "spots": [[HATCH.x - 8.0, HATCH.y]], "speed": 150.0}

func errand_back(_room: Node, _e: Enemy, event: String, _spot: int) -> void:
	_run_end = "stopped" if event == "broken" else "gone"

func _you_rang(room, wid: String) -> void:
	for i in 240:
		if not await tick(room):
			return
		var a := man(room, wid)
		if a:
			says(room, "bell_rung", {"desk": a})
			return

## Touched before he is back at his hatch, he is a free man: he says so and walks out by the front door.
func _resigns(room, hop: Enemy, n: int) -> void:
	var at: Vector2 = hop.position
	room.on_enemy_defeated(hop)
	room.remove_actor(hop)
	var b: NPC = room.spawn_npc("bellhop", "desk_flanker", room.clamp_ground(at), {"talk": false})
	turn_to(b, room.player)
	room.spawn_fx("dust", at, 40.0)          # his cap
	bow(room, b)
	if not await says(room, "bell_stopped_%d" % clampi(n, 1, 3), {"desk": b}):
		return
	if await go_after(room, b, func(): return Vector2(28, 292), 84.0, 6.0):
		room.remove_npc(b)

## Tess has the switchboard. The fight goes on under it; he only stops to listen when nobody is hitting him.
func _tess_jams(room) -> void:
	_jam = 1
	flag("a4_bell_out")
	save()
	_lamps.turn_red(1.5)
	_lights_out(room, 1.4)
	Audio.duck_music(true)
	Audio.play_ambient("", 0.0, 1.5)             # the fountain outside dies away
	sound(["lamp_off"], -4.0)
	if not await ticks(room, 50):
		return
	sound(["intercom"], -6.0)
	if not await broadcast(room, "a4_jam"):
		return
	var p: Player = room.player
	if p.state in ["idle", "walk", "run"] and not room.actors.any(func(a): return a is Enemy and not a.dead and near(a, p, 80.0, 30.0)):
		p.lock_input(30)
	if not await says(room, "a4_jam_nico"):
		return
	_jam = 2
	if not await broadcast(room, "a4_jam_hold"):
		return
	_lamps.blink = true
	_jam = 3

## The desk bell. Once the switchboard is Tess's it calls the house to attention for Nico; before and after there is only
## something to read.
func use_bell(room: Node, _prop: Node) -> void:
	if has("a4_bell_out") and room.enemies_alive() > 0:
		if room.ticks < _ring_from:
			Audio.sfx("ui_move", -4.0)
			return
		_ring_from = room.ticks + int(num("bell", "cooldown", 720.0))
		sound(["desk_bell", "perfect_guard"])
		_at_attention(room)
		return
	if has("a4_lobby_clear"):
		sound(["desk_bell", "perfect_guard"])
	await Act4.look(room, "bell")

## Every man of the house within reach runs into one line in Nico's lane and stands there, hands at his seams, for `snap` ticks. A blow
## that travels fells the whole line then, valets and waiters too. Whoever is hit is awake again.
func _at_attention(room) -> void:
	var p: Player = room.player
	var reach := num("bell", "radius", 320.0)
	var men: Array = room.actors.filter(func(a): return a is Enemy and not a.dead and a.gang == "desk" and a.errand.is_empty() and absf(a.position.x - p.position.x) < reach)
	if men.is_empty():
		return
	men.sort_custom(func(a, b): return absf(a.position.x - p.position.x) < absf(b.position.x - p.position.x))
	var side := 0
	for a in men:
		side += 1 if a.position.x > p.position.x else -1
	side = 1 if side > 0 or (side == 0 and p.facing > 0) else -1
	if p.position.x + side * (70.0 + room.manners.gap() * men.size()) > room.width - 20.0:
		side = -1
	elif p.position.x + side * (70.0 + room.manners.gap() * men.size()) < 20.0:
		side = 1
	var row := []
	for i in men.size():
		var a: Enemy = men[i]
		row.append([a, room.clamp_ground(Vector2(p.position.x + side * (70.0 + room.manners.gap() * i), p.position.y)), a.queues, _own_guard(a)])
		a.hold = true
		a.queues = true
		a.guard_chance = 0.0
	says(room, "bell_mine", {"desk": men[0]})
	for t in int(num("bell", "snap", 150.0)):
		if not await tick(room):
			return
		for r in row:
			if not is_instance_valid(r[0]) or r[0].dead or not r[0].hold or not r[0].state in ["idle", "walk", "run", "guard"]:
				continue
			var a: Enemy = r[0]
			var d: Vector2 = r[1] - a.position
			a.vel = Vector2.ZERO
			if a.state != "idle":
				a.set_state("idle")
			if d.length() > 5.0:
				a.position += d.limit_length(5.0)
				a.facing = 1 if d.x > 0.0 else -1
				pose_of(a, ["run"])
			else:
				a.position = r[1]
				a.facing = -side
				pose_of(a, ["attention", "stand", "idle"])
	for r in row:
		if is_instance_valid(r[0]) and not r[0].dead:
			r[0].queues = r[2]
			r[0].guard_chance = r[3]
			if r[0].hold:
				r[0].hold = false
				r[0].scripted_anim = ""

## How well he guards when nobody has called him to attention and he is not eating: the two may overlap.
func _own_guard(a: Enemy) -> float:
	if not a.has_meta("own_guard"):
		a.set_meta("own_guard", a.guard_chance)
	return float(a.get_meta("own_guard"))

# ---------------------------------------------------------------- Mr. Tuck
func _tuck_comes(room) -> bool:
	if not await settled(room):
		return false
	var p: Player = room.player
	_clear_silver(room, 0)
	open(room, 1055.0, 1.1)
	if absf(p.position.x - 1010.0) > 260.0:      # too far to walk: a cut
		await dark(true, 0.25)
		if not valid(room):
			return false
		p.position = Vector2(1010, 280)
		p.facing = 1
		room._update_camera(true)
		await dark(false, 0.25)
		if not valid(room):
			return false
	else:
		room.walk_to(p, Vector2(1010, 280), 110.0)
	ding()
	_door.slide(1.0, 0.6)
	var deep := 203.0 if _door.glass else 219.0          # a round lift has a floor of its own to stand on
	var tuck := person(room, "tuck", Vector2(GUEST_LIFT, deep), {"facing": -1})
	tuck.equip_weapon("umbrella")
	var men: Array = [tuck]
	var sheets := faces(room, "tuck1")
	for i in 2:
		men.append(room.spawn_npc("desk", str(sheets[i + 1].id), Vector2(GUEST_LIFT + 12.0 * (i * 2 - 1), deep), {"talk": false, "facing": -1}))
	if not await beat(room, 0.6):
		return false
	for i in 2:
		walk(room, men[i + 1], Vector2(1130 + 26 * i, 280), 62.0)
	if not await walk(room, tuck, Vector2(1100, 280), 74.0) or not await beat(room, 0.5):
		return false
	p.facing = 1
	for n in men:
		face(n, -1)
	_door.slide(0.0, 0.4)
	if not await until(room, func(): return _jam == 0 or _jam == 3, 12.0) and not valid(room):
		return false
	if not has("a4_tuck_met"):
		flag("a4_tuck_met")
		if not await say(room, "a4_tuck"):
			return false
	pose_of(tuck, ["guard"])                     # he opens it indoors
	Audio.sfx("weapon_swing")
	if not await beat(room, 0.5):
		return false
	men[1].position = Vector2(1130, 280)
	men[2].position = Vector2(1156, 280)
	swap_in(room, "tuck1", men)
	close(room)
	if has("a4_bell_out"):
		Audio.duck_music(true)               # the box has set it free
		toast("bell_yours")                  # now he can use it
	return true

func _tuck_fights(room) -> bool:
	var served := false
	while await tick(room):
		if not room.active_waves.has("tuck1"):
			if room.enemies_alive() == 0 and room.wave_queue.is_empty() and not room.player.dead:
				return true
			continue
		if served:
			continue
		for a in room.actors:
			if a is Enemy and a.char_id == "tuck" and not a.dead and a.hp <= a.max_hp * num("tuck", "supper_at", 0.5) and a.can_act():
				served = true
				_supper(room, a)
				break
	return false

## He snaps his fingers, and a waiter sets out from the hatch with a silver tray. Whoever meets him first has the trout.
func _supper(room, tuck: Enemy) -> void:
	var p: Player = room.player
	tuck.hold = true
	pose_of(tuck, ["throw"])
	sound(["finger_snap", "ui_confirm"])
	says(room, "tuck_supper", {"tuck": tuck})
	toast("supper")
	var w: NPC = room.spawn_npc("waiter", "desk_thrower", HATCH, {"talk": false, "facing": -1})
	w.equip_weapon("cloche", 1)
	var left_t := int(num("tuck", "supper_ticks", 390.0))
	while await tick(room):
		left_t -= 1
		var there := is_instance_valid(tuck) and not tuck.dead
		if there and tuck.hold and left_t == int(num("tuck", "supper_ticks", 390.0)) - 40:
			tuck.hold = false
			tuck.scripted_anim = ""
		if not there:
			_hurry_off(w, 1)                 # nobody is hungry any more
			return
		if near(w, p, 30.0, 16.0) and not p.dead and not p.state in ["knockdown", "getup"]:
			_heal_nico(room, num("tuck", "heal_you", 0.25))
			await _tray_taken(room, w, tuck)
			return
		var d: Vector2 = tuck.position + Vector2(18.0 * signf(w.position.x - tuck.position.x + 0.01), 1.0) - w.position
		if left_t <= 0 or (d.length() < 3.0 and left_t < 200):
			break
		w.position += d / maxf(left_t, 1.0) if d.length() / maxf(left_t, 1.0) < 6.0 else d.limit_length(6.0)
		if absf(d.x) > 2.0:
			w.facing = 1 if d.x > 0.0 else -1
		pose_of(w, ["walk"])
	if not valid(room) or not is_instance_valid(tuck):
		return
	w.scripted_anim = ""
	w.held = ""
	w.weapon_spr.visible = false
	Audio.sfx("eat")
	says(room, "supper_tuck", {"tuck": tuck})
	tuck.hp = mini(tuck.max_hp, tuck.hp + int(tuck.max_hp * num("tuck", "heal_him", 0.14)))
	room.float_text(tuck.position + Vector2(0, -62), "+%d" % int(tuck.max_hp * num("tuck", "heal_him", 0.14)), Color(0.5, 1.0, 0.5))
	var guard := _own_guard(tuck)
	for i in int(num("tuck", "napkin", 90.0)):         # the napkin is in, his hands are full: wide open
		if not await tick(room) or not is_instance_valid(tuck) or tuck.dead:
			break
		tuck.guard_chance = 0.0
		tuck.hold = true
		if tuck.state == "idle" and tuck.scripted_anim == "":
			pose_of(tuck, ["eat", "talk"])
	if valid(room):
		if is_instance_valid(tuck):
			tuck.guard_chance = guard
			tuck.hold = false
			tuck.scripted_anim = ""
		_hurry_off(w, 1)

func _heal_nico(room, share: float) -> void:
	var p: Player = room.player
	var n := GameState.heal(int(GameState.max_hp() * share))
	p.hp = GameState.hp
	Audio.sfx("eat")
	Audio.sfx("heal")
	room.float_text(p.position + Vector2(0, -62), "+%d" % n, Color(0.5, 1.0, 0.5))

func _tray_taken(room, w: NPC, tuck: Enemy) -> void:
	w.scripted_anim = ""
	w.held = ""
	w.weapon_spr.visible = false
	turn_to(w, room.player)
	await says(room, "supper_nico", {"desk": w, "tuck": tuck})
	_hurry_off(w, 1)

func _lift_is_free(room) -> void:
	flag("a4_lobby_clear")
	GameState.give_gear("white_gloves")
	save()
	if not await ticks(room, 50) or not await settled(room):
		return
	open(room)
	await dark(true, 0.3)
	if not valid(room):
		return
	gone(room, "waiter")
	for a in room.actors.duplicate():
		if a is Enemy:
			room.remove_actor(a)
	_tuck_at_his_desk(room)
	room.player.position = Vector2(706, 278)
	room.player.facing = -1
	Audio.duck_music(false)
	unlock(room)
	close(room)
	room._update_camera(true)
	_door.slide(1.0, 0.6)
	await dark(false, 0.3)
	# he may listen or walk to the lift
	if not await says(room, "tuck_down"):
		return
	toast(str(Content.item("white_gloves").get("name", "")), UIKit.MUSTARD)
	if not await says(room, "tuck_gloves"):
		return
	toast("lobby_clear")

## On the floor, the umbrella beside him, his gloves off finger by finger.
func _tuck_at_his_desk(room) -> void:
	var t := person(room, "tuck", Vector2(640, 264), {"facing": 1})
	t.held = ""
	t.weapon_spr.visible = false
	pose_of(t, ["gloves", "slump", "sit", "cower"])
	for k in room.pickups.duplicate():           # the one he lost in the fight is this one
		if is_instance_valid(k) and k.weapon_id == "umbrella":
			room.remove_pickup(k)
	room.spawn_weapon_pickup("umbrella", Vector2(610, 272), -1, 0.0)

# ---------------------------------------------------------------- the lift
func _enter_lift(room: Node) -> void:
	var done := has("a4_lift_done")
	var below: bool = not done or room.player.position.x < 400.0       # it stands where he gets in
	_way_out = lift_door(room, HOME_DOOR, done and below)
	_way_out.hall = 0
	_door = lift_door(room, FLOOR_DOOR, not below, GREEN if done else Color(1.0, 0.86, 0.62))
	_door.hall = FLOORS.size() + 1
	_ride = Ride.new()
	_ride.vis = room.vis
	_ride.home = _way_out
	_ride.level = 1.0 if below else Ride.TOP_FLOOR
	room.glow_back.add_child(_ride)
	if done:
		_goes_with_him(room)
	if done and figure(room, "walter") and GameState.stage != "a4_tell":
		_plays()

## Once the ride with the four halts is over it is a lift like any other: it goes to the door he walks up to, and only that one opens.
func _goes_with_him(room: Node) -> void:
	while await tick(room):
		var x: float = room.player.position.x
		var up: bool = x > 700.0 and _ride.level < 2.0
		if room.exits_locked or room.cutscene or not (up or (x < 230.0 and _ride.level > Ride.TOP_FLOOR - 1.0)):
			continue
		(_way_out if up else _door).slide(0.0)
		Audio.sfx("door", -8.0)
		if not await ticks(room, 14):
			return
		_ride.go(Ride.TOP_FLOOR if up else 1.0, 66)
		if not await ticks(room, 66):
			return
		ding()
		room.impulse(Vector2(0, 1), 40.0)
		(_door if up else _way_out).slide(1.0)

## His piano alone, when there is a piece of that name; until then the whole band.
func _plays() -> void:
	music("walk_me_west_piano" if ResourceLoader.exists("res://assets/audio/music/walk_me_west_piano.ogg") else "walk_me_west")

func a4_lift(room: Node) -> void:
	var p: Player = room.player
	lock(room, "up_lift a4_lift")
	_way_out.slide(0.0)
	if not has("a4_lift_ride"):
		flag("a4_lift_ride")
		open(room, 270.0, 1.15)
		Audio.stop_music(0.5)
		if not await beat(room, 0.6):
			return
		_plays()
		var at := Vector2(336, 270)       # beside Walter's stool, not in front of it
		room.walk_to(p, at, 66.0)
		if not await until(room, func(): return p.position.distance_to(at) < 5.0, 6.0) and not valid(room):
			return
		turn_to(p, figure(room, "walter"))
		if not await beat(room, 2.4) or not await say(room, "a4_lift"):      # four bars in all
			return
		close(room)
	else:
		_plays()
	if not await ticks(room, 40):
		return
	var alone := false            # has it happened yet that nobody at all got in
	for f in FLOORS:
		var came := await _floor(room, f[0], f[1], not alone)
		if came < 0:
			return
		alone = alone or came == 0
	if not await _rise_to(room, Ride.TOP_FLOOR, 200):
		return
	flag("a4_lift_done")
	unlock(room)
	save()
	ding()
	Audio.stop_music(0.06)        # in the middle of a bar
	_door.light = GREEN
	_door.hall = FLOORS.size() + 1
	_door.slide(1.0, 0.6)
	_goes_with_him(room)
	await says(room, "lift_31")

func _rise_to(room, to: float, n: int) -> bool:
	_ride.go(to, n)
	if not await ticks(room, n):
		return false
	room.impulse(Vector2(0, 1), 60.0)
	return true

## One floor (or a place between two): the bell, Walter's line, the door, the men, one after the other. Returns how many got in,
## -1 when the room is gone.
func _floor(room, no: float, wid: String, brisk: bool) -> int:
	if not await _rise_to(room, no, 150):
		return -1
	ding()
	var walter := figure(room, "walter")
	says(room, "lift_" + wid, {"walter": walter} if walter else {})
	var row: Array = []           # they stand in the doorway already
	var men := faces(room, wid)
	for i in men.size():
		row.append(room.spawn_npc("desk", str(men[i].id), Vector2(FLOOR_DOOR + (i - (men.size() - 1) * 0.5) * 17.0, 219), {"talk": false, "facing": -1}))
	for i in int(num("lift", "wait", 50.0)):
		_watch_the_door(room)
		if not await tick(room):
			return -1
	Audio.sfx("door", -4.0)
	var behind := FLOORS.map(func(f): return f[1]).find(wid)
	_door.hall = behind + 1 if behind >= 0 else -1      # between two floors there is no hall, and certainly not the Atrium
	_door.slide(1.0, 0.33)
	_ajar = true
	_shut = false
	var t0: int = room.ticks
	var from := 20 + int(num("lift", "step_out", 40.0))
	var begun := false
	var out := men.size()         # so many stay outside
	var last := 0
	while not _shut:
		if not await tick(room):
			return -1
		_watch_the_door(room)
		var t: int = room.ticks - t0
		if not begun:
			if t >= from:
				begun = true
				room.start_wave(wid)
			continue
		var waiting: int = room.wave_queue.filter(func(q): return q[2] == wid).size()
		while row.size() > waiting:
			room.remove_npc(row.pop_front())
		if waiting == 0:
			last += 1
			if last > 30:
				break
	_ajar = false
	if begun:
		out = room.close_wave(wid)
	room.release_camera()
	_shut_out(room, row, out, int(no))
	if out == men.size() and brisk:
		if not await ticks(room, 70):
			return -1
		says(room, "lift_brisk", {"walter": walter} if walter else {})
	elif int(no) == FLOORS[0][0] and not _shut:
		_hint(room, walter)
	while room.active_waves.has(wid) or room.player.dead:
		if not await tick(room):
			return -1
		_turns_the_page(room, walter)
	if not await ticks(room, maxi(int(num("lift", "gap", 240.0)) - 150, 1)):
		return -1
	return men.size() - out

## The picture takes in the door that is about to open, as far as Nico stays in it.
func _watch_the_door(room) -> void:
	var x: float = room.player.position.x
	room.focus_camera(clampf(600.0, x - 270.0, x + 270.0))

## The leaves close on whoever did not get in; one of them says so through the gap, bowing.
func _shut_out(room, row: Array, n: int, no: int) -> void:
	_door.slide(0.0, 0.4 if n > 0 else 0.25)
	Audio.sfx("door", -4.0)
	if n > 0:
		for a in row:
			pose_of(a, ["bow", "pickup"])
		voice(room, Vector2(FLOOR_DOOR, 158), str(Content.bubbles["lift_shut_%d" % (1 if no in [4, 12, 27] else 2)][0][1]))
	if await ticks(room, 26):
		for a in row:
			if is_instance_valid(a):
				room.remove_npc(a)

func _hint(room, walter) -> void:
	if await ticks(room, 30) and not _shut:
		says(room, "lift_hint", {"walter": walter} if walter else {})

## He never stops playing. When somebody lands beside the piano he turns the page.
func _turns_the_page(room, walter) -> void:
	if not is_instance_valid(walter) or walter.has_meta("page"):
		return
	if room.actors.any(func(a): return a is Enemy and a.state == "knockdown" and near(a, walter, 90.0, 60.0)):
		walter.set_meta("page", true)
		sound(["page_turn", "paper_slide"], -6.0)
		pose_of(walter, ["page", "talk"])
		if await ticks(room, 40) and is_instance_valid(walter):
			walter.scripted_anim = ""
			if await ticks(room, 120) and is_instance_valid(walter):
				walter.remove_meta("page")

## The brass button. With the door open it takes `button` ticks of a steady finger; otherwise there is only something to read.
func use_lift_button(room: Node, _prop: Node) -> void:
	if not _ajar or _shut:
		await Act4.look(room, "lift_button")
		return
	var p: Player = room.player
	var n := int(num("lift", "button", 30.0))
	if p.has_meta("pressing"):
		return
	p.set_meta("pressing", true)
	p.lock_input(n)
	pose_of(p, ["offer"])
	var held_on := true
	for i in n:
		if not await tick(room):
			return
		if not p.state in ["idle", "walk", "run", "guard", "carry"]:
			held_on = false          # somebody had other plans for him
			break
	p.remove_meta("pressing")
	p.scripted_anim = ""
	if held_on and _ajar:
		sound(["lift_button", "ui_confirm"])
		_shut = true

## The run to the telephone: five seconds of lift music. Whoever comes up from the Atrium finds a lift that stands still.
func a4_lift_down(room: Node) -> void:
	var p: Player = room.player
	if p.position.x < 400.0:
		_way_out.slide(1.0)
		return
	var ride := int(num("lift", "ride_back", 300.0))
	lock(room, "up_lift a4_lift")
	open(room, 520.0, 1.0)
	_door.slide(0.0)
	_ride.go(1.0, ride)
	_plays()
	_down_talk(room)
	room.walk_to(p, Vector2(600, 280), 150.0)
	var t0: int = room.ticks
	if not await until(room, func(): return p.position.distance_to(Vector2(600, 280)) < 5.0, 4.0) and not valid(room):
		return
	p.facing = -1
	pose_of(p, ["look_up"])
	if not await ticks(room, maxi(ride - (room.ticks - t0), 1)):
		return
	ding()
	_way_out.slide(1.0, 0.25)
	p.scripted_anim = ""
	unlock(room)
	close(room)
	# it opens by itself, and it lets a running man through without asking him to stop and push
	var d: Dictionary = room.data.doors.filter(func(x): return x.id == "lobby")[0]
	while await tick(room):
		if p.position.x < HOME_DOOR + 14.0 and p.control_enabled and not room.exits_locked:
			room.try_door(d)

func _down_talk(room) -> void:
	var secs := [1.0, 1.2, 2.3]          # quicker than they read elsewhere: he is in a hurry
	for i in secs.size():
		if not await one(room, "a4_lift_down", i, room.player if i == 1 else figure(room, "walter"), secs[i]):
			return
	Audio.music_speed(2.0)
