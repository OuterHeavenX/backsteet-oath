extends Act4Part
## The date (docs/ACT_FOUR.md 8.4): the arch, the walk through the fair, the photo booth, the dance and the name of the song, the
## top of the wheel; and the record she gives him after the act. The words are in tools/content/act4/text_fair.py.
##
## From the arch to the wheel she walks beside him (beside.gd) and he strolls: _physics_process() sees to both whenever no scene
## has them. A stall that wants its own buttons only has to set Story.busy, as every scene does; afterwards the stroll goes on.
## Things nobody has a sheet for are in date_things.gd, the clock of the song is in our_song.gd.

const Beside := preload("res://scripts/act4/beside.gd")
const Things := preload("res://scripts/act4/date_things.gd")
const OurSong := preload("res://scripts/act4/our_song.gd")

const WITH_HER := ["bw_steps", "bw_midway", "bw_carousel", "bw_wheel"]      # elsewhere she waits at the door
const STROLL := 64.0
const BOOTH := Vector2(1390, 222)
const BOX := Vector2(760, 238)           # the ticket box of the carousel
const ORGAN := Vector2(880, 236)
const LIGHT := Vector2(560, 285)
const BENCH := Vector2(480, 246)         # the middle of the bench: there the pictures of the two are drawn
const ON_BENCH := [Vector2(463.4, 246), Vector2(496.6, 246)]     # where the picture of the two hands finds them
const WALRUS_SEAT := Vector2(526, 247)   # her other side: it has the window from the start
## Who is in the hall at five to twelve: the sheet, where they stand once there is a floor to dance on, which way they look and how
## much they rock with the organ. Two who stand together rock in step; the two pictures of couples dance themselves.
const GUESTS := [["townb", 300, 223, 1, 1.0], ["townd", 313, 225, 1, 1.0], ["gus", 350, 235, 1, 0.4], ["pair_townc_towna", 404, 231, 1, 0.0],
	["rosa", 463, 227, 1, 0.3], ["townc", 477, 229, -1, 0.3], ["pair_townb_townd", 546, 233, -1, 0.0], ["alvarez", 336, 233, 1, 0.4],
	["townd", 634, 229, -1, 1.0], ["townc", 647, 227, -1, 1.0], ["marv", 812, 225, 1, 0.5], ["towna", 827, 228, 1, 0.5],
	["rosa", 946, 226, -1, 0.0], ["townb", 960, 229, -1, 0.6]]

## What they say on the way: words, where, and what must have happened. Each once.
const FAIR := [["a4_fair_gate", 1820.0, ""], ["a4_fair_dodgems", 1660.0, ""], ["a4_fair_ducks", 1235.0, ""],
	["a4_fair_harold", 930.0, ""], ["a4_fair_taffy", 760.0, ""], ["a4_fair_waffles", 95.0, "a4_bottles_done"]]

var _beside = null               # she walks with him in this room (beside.gd)
var _walrus: Sprite2D = null     # under his arm
var _boxed: Sprite2D = null      # on the ticket box
var _fair_on := false            # an exchange on the way is running
var _fair_due := {}              # they passed the place while they were still talking about the last one
var _hearing := false            # the booth lets them finish what they are saying
var _later := false              # "In a minute.": the booth asks again after a while beside it, or when he comes back
var _later_t := 0
var _later_gone := false
var _bulbs = null
var _mouths := 0                 # bubbles that run beside a scene
var _skips := 0                  # how often something was skipped in a row; the second time the rest of the scene goes too
var _skipper = null
var _in_time := false            # a song is being followed bar by bar: it stands still with the game
var _cabin := false
var _tweens: Array = []          # what glides in a scene; a skipped scene must not go on gliding (_settle)
var _title_due := false          # the wheel is over, the next evening's first event waits for the title

func dating() -> bool:
	return GameState.stage == "a4_date" and has("a4_arch_done") and not has("a4_date_done")

# ---------------------------------------------------------------- rooms
func enter(room: Node) -> void:
	_beside = null
	_walrus = null
	_boxed = null
	_bulbs = null
	_skipper = null
	_fair_on = false
	_fair_due = {}
	_hearing = false
	_later = false
	_mouths = 0
	_skips = 0
	_in_time = false
	_cabin = false
	_hush(false)
	match str(room.room_id):
		"bw_midway":
			if _title_due:
				Story.busy = true
		"bw_carousel":
			if dating() and has("a4_bottles_done") and not has("a4_name_seen"):
				_ready_the_hall(room)
		"bw_gondola":
			if dating() and has("a4_dance_done"):
				_sit_down(room)
				return
	if dating() and room.room_id in WITH_HER:
		_join(room)
	elif room.room_id == "bw_steps" and GameState.stage == "a4_date" and not has("a4_arch_done") and room.player.position.x > 985.0:
		face(room.find_npc("tess"), -1)      # whoever comes by the street or the bus finds her looking at the fair

func leave(_room: Node) -> void:
	_in_time = false
	_hush(false)

func _notification(what: int) -> void:
	if what == NOTIFICATION_PAUSED and _in_time:
		Audio.hold_music(true)
	elif what == NOTIFICATION_UNPAUSED:
		Audio.hold_music(false)

func _physics_process(_delta: float) -> void:
	var room: Node = world.room if world and is_instance_valid(world) else null
	if room == null or not valid(room) or not is_instance_valid(room.player):
		return
	var p: Player = room.player
	var stall: bool = Act4Stall.now != null
	var free: bool = dating() and room.room_id in WITH_HER and not Story.busy and not room.cutscene and not world.dialogue_active() \
			and not stall and room.enemies_alive() == 0       # (there are no fights tonight; but if there were one, he would not stroll through it)
	if free and p.calm.is_empty():
		p.set_calm({"pose": "stroll", "speed": STROLL, "date": true})
	elif not free and p.calm.get("date", false):
		# somebody else's scene or stall: it finds him as he always is
		if p.scripted_anim == str(p.calm.get("pose", "")):
			p.scripted_anim = ""
		p.calm = {}
	if stall:                            # his hands belong to the stall, the walrus sits on the planks beside him
		if is_instance_valid(_walrus):
			_walrus.queue_free()
		_walrus = null
	else:
		_carry(room, p)
	if _beside == null or not is_instance_valid(_beside.who):
		return
	if not free:
		_beside.rest()
		return
	if _beside.who.mode == "idle":       # a stall has given her back
		_beside.who.mode = "beside"
	if _beside.who.mode == "beside":
		_beside.tick()
		if room.room_id == "bw_midway":
			_walk_talk(room)
			_booth_watch(room)

## She is beside him: ahead of him when he comes in by the edge of the room, so that nobody has to push past.
func _join(room: Node, side: int = 0) -> void:
	var p: Player = room.player
	if side == 0:
		side = 1 if p.position.x < 120.0 else -1 if p.position.x > room.width - 120.0 else -p.facing
	var t: NPC = room.find_npc("tess")
	if t == null:
		t = person(room, "tess", room.clamp_ground(p.position + Vector2(Beside.GAP * side, Beside.DEPTH)),
			{"sprite": "tess_fair", "mode": "beside", "facing": p.facing})
	t.mode = "beside"
	t.rest_pose = ""
	t.scripted_anim = ""
	t.talkable = true
	t.visible = true
	_beside = Beside.new(room, t, side)

## The plush walrus is under his arm from the bottles to the ticket box, and from there to the wheel: whoever stands still has it
## in his picture (hold_prize), whoever walks gets it drawn. The stalls hang it on him too; then theirs is the one.
func _carry(room: Node, p: Player) -> void:
	if not dating() or not has("a4_bottles_done") or _boxed != null or room.room_id == "bw_gondola" or Act4.parts["stalls"].owed:
		if p.rest_pose == "hold_prize":
			p.rest_pose = ""
		if is_instance_valid(_walrus):
			_walrus.queue_free()
		_walrus = null
		return
	p.rest_pose = "hold_prize" if p.has_pose("hold_prize") else ""
	if p.calm.get("date", false):
		p.calm["pose"] = "hold_prize" if p.vel.length() < 4.0 and p.rest_pose != "" else "stroll"
	if not is_instance_valid(_walrus):
		for c in p.get_children():
			if c is Sprite2D and "who" in c:
				return
		_walrus = Things.walrus(17.0)
		_walrus.position = Vector2(9, -23)
		p.visual.add_child(_walrus)
	_walrus.visible = p.anim != "hold_prize"

# ---------------------------------------------------------------- how a scene runs
func _begin(room: Node, quiet: bool = true) -> void:
	_skips = 0
	if is_instance_valid(_skipper):
		_skipper.queue_free()
	_skipper = Things.Skipper.new()
	_skipper.room = room
	_skipper.quiet = quiet
	_skipper.pressed.connect(func(): _skips += 1)
	room.add_child(_skipper)

func _over(room: Node) -> void:
	_settle()
	_hush(false)
	if is_instance_valid(_skipper):
		_skipper.queue_free()
	_skipper = null
	close(room)

func _glide() -> Tween:
	var tw := create_tween()
	_tweens.append(tw)
	return tw

func _settle() -> void:
	for tw in _tweens:
		if tw.is_valid():
			tw.kill()
	_tweens = []

## The buttons work again (a cutscene takes them away, the ones on a touch screen too), but no other event starts.
func _live(room: Node) -> void:
	room.set_cutscene(false)
	Story.busy = true
	_hush(true)
	if is_instance_valid(_skipper):
		_skipper.quiet = false

func _staged(room: Node) -> void:
	room.set_cutscene(true)
	Story.busy = true
	if is_instance_valid(_skipper):
		_skipper.quiet = true

## The next tick of the game. (The signal also comes while the game is paused; then a scene waits.)
func one(room) -> bool:
	await get_tree().physics_frame
	while get_tree().paused:
		await get_tree().physics_frame
	return valid(room)

## A pause of a scene. SKIP ends it; after a skipped conversation it is only as long as a blink.
func pause(room, secs: float) -> bool:
	if _skips >= 2:
		return valid(room)
	var was := _skips
	var t := int((minf(secs, 0.3) if _skips > 0 else secs) * 60.0)
	while t > 0 and _skips == was:
		if not await one(room):
			return false
		t -= 1
	return valid(room)

## A conversation with the gestures of the direction: `acts` = {number of the line: {who: pose}}, `on` = {number: something to do}.
## The words stay as they are written.
func talk(room, id: String, acts: Dictionary = {}, on: Dictionary = {}) -> bool:
	if not valid(room):
		return false
	if _skips >= 2:
		return true
	var lines: Array = Content.lines(id).duplicate(true)
	for i in acts:
		if i < lines.size():
			while lines[i].size() < 4:
				lines[i].append({})
			lines[i][3] = (lines[i][3] as Dictionary).merged({"act": acts[i]})
	if not on.is_empty():
		_on_lines(room, on, lines)
	await world.say_lines(lines)
	if not valid(room):
		return false
	_skips = _skips + 1 if world.dialogue.idx < world.dialogue.lines.size() else 0
	return true

func _on_lines(room, on: Dictionary, lines: Array) -> void:
	await get_tree().process_frame
	var last := -1
	while valid(room) and world.dialogue_active() and is_same(world.dialogue.lines, lines):      # not the next conversation's
		if world.dialogue.idx != last:
			last = world.dialogue.idx
			if on.has(last):
				on[last].call()
		await get_tree().process_frame

## Bubbles that run beside a scene; `gap` = a longer breath before the line of that number.
func _over_heads(room, id: String, gap: Dictionary = {}, secs: float = 0.0) -> bool:
	_mouths += 1
	var i := 0
	for row in Content.bubbles.get(id, []):
		if _skips >= 2 or not valid(room):
			break
		if gap.has(i):
			await pause(room, float(gap[i]))
		var who: Actor = _tess(room) if str(row[0]) == "tess_fair" else figure(room, str(row[0]))
		var text := Story.format_text(str(row[1]))
		var t := secs if secs > 0.0 else reading(text)
		if valid(room) and who != null:
			room.call_out(who, text, t)
		if not await pause(room, t + 0.15):
			break
		i += 1
	_mouths = maxi(_mouths - 1, 0)
	return valid(room)

func _tess(room) -> NPC:
	return room.find_npc("tess") if valid(room) else null

## Tess in her evening clothes, for a scene: she stands where she is told and looks where she is told.
func _her(room: Node, at: Vector2 = Vector2.INF, facing: int = 0) -> NPC:
	var t: NPC = room.find_npc("tess")
	if t == null:
		t = person(room, "tess", at if at != Vector2.INF else room.clamp_ground(room.player.position + Vector2(-26 * room.player.facing, -6)), {"sprite": "tess_fair"})
	elif at != Vector2.INF:
		t.position = at
	t.rest_pose = "stand"
	t.vel = Vector2.ZERO
	t.scripted_anim = ""
	if facing != 0:
		t.facing = facing
	return t

## Several people go at the same time, [who, where to, how fast, (walk)]. On when every walk has ended, not when they are nearly
## there: a walk that still runs would take back the place, the look or the pose the scene gives them next.
func _all_there(room, places: Array, limit: float = 14.0) -> bool:
	var left := [places.size()]
	for pl in places:
		_goes(room, pl, left)
	await until(room, func(): return left[0] <= 0, limit)
	return valid(room)

func _goes(room, pl: Array, left: Array) -> void:
	await walk(room, pl[0], pl[1], pl[2], str(pl[3]) if pl.size() > 3 else "walk")
	left[0] -= 1

## Backwards, without letting him out of her eyes.
func _back(room, a: Actor, to: Vector2, speed: float) -> bool:
	var look := a.facing
	a.scripted_anim = "stroll" if a.has_pose("stroll") else "walk"
	while valid(room) and a.position.distance_to(to) > speed / 60.0:
		a.position = a.position.move_toward(to, speed / 60.0)
		a.facing = look
		await one(room)
	if valid(room):
		a.scripted_anim = ""
	return valid(room)

## The first of these sounds that exists. New ones come with the music of the act; until then something close to it.
func _sound(ids: Array, db: float = 0.0) -> void:
	for id in ids:
		if Audio.has_sfx(id):
			Audio.sfx(id, db)
			return

func _dim(room: Node, level: float, secs: float) -> void:
	if room.get("vis"):
		room.vis.set_darkness(level, secs)

func _spin(room: Node, what: String, speed: float, secs: float) -> void:
	if room.get("vis") and room.vis.life:
		room.vis.life.set_spin(what, speed, secs)

func _hush(on: bool) -> void:
	if world and is_instance_valid(world) and world.get("hud"):
		world.hud.hush = on

## The part of the screen that shows the room (on a phone the buttons have the rest).
func _view() -> Rect2:
	return Rect2(0.0, maxf(world.playfield_top(), 0.0), get_viewport().get_visible_rect().size.x, world.playfield_visible_h())

# ================================================================ 1. the arch
func a4_arch(room: Node) -> void:
	_begin(room)
	open(room, 905.0)
	var p: Player = room.player
	var way := 1 if p.position.x < 985.0 else -1    # with her back to him: she watches the street he always comes from
	var t := _her(room, Vector2(960, 238), way)
	if not await walk(room, p, Vector2(960 - 55 * way, 262), STROLL, "stroll"):
		return
	face(p, way)
	if not await pause(room, 1.5):
		return
	flag("a4_arch_done")
	room.focus_camera(960.0 - 25.0 * way, 1.2, 225.0)
	var turns := func():
		await get_tree().create_timer(0.45, false).timeout
		if valid(room) and is_instance_valid(t):
			face(t, -way)
	if not await talk(room, "a4_arch", {2: {"tess_fair": "shy"}, 4: {"nico": "shy"}}, {1: turns}):
		return
	face(t, -way)
	stamps("PATRONS", 4.0)
	room.focus_camera(905.0, 1.0)
	# ahead of him through the gate, the first three steps backwards, so as not to miss his face
	if _skips < 2:
		if not await walk(room, t, Vector2(884, 250), 86.0):
			return
		face(p, -1)
		face(t, 1)
		if not await pause(room, 0.25) or not await _back(room, t, Vector2(846, 254), 42.0):
			return
	face(p, -1)
	face(t, -1)
	save()
	_over(room)
	_join(room, -1)

# ================================================================ 2. the walk through the fair
func _walk_talk(room: Node) -> void:
	var x: float = room.player.position.x
	var hers: float = _beside.who.position.x
	var next := ""
	for row in FAIR:
		if has(row[0]) or (row[2] != "" and not has(row[2])):
			continue
		if absf(x - row[1]) < 60.0 and absf(hers - row[1]) < 60.0:
			_fair_due[row[0]] = true         # also while they are still talking about the last thing
			next = row[0]
		elif _fair_due.has(row[0]) and absf(x - row[1]) < 230.0 and next == "":
			next = row[0]
	if next != "" and not _fair_on and not _later:
		_exchange(room, next)

## Nothing waits for them: he walks on, and they talk while walking.
func _exchange(room: Node, id: String) -> void:
	_fair_on = true
	flag(id)
	var t := _tess(room)
	var slate = null
	match id:
		"a4_fair_gate":
			_by_the_sleeve(room)
		"a4_fair_dodgems":
			_sound(["ride_motor", "cart"], -12.0)
		"a4_fair_taffy":
			slate = Things.Slate.new()       # Pepper, in the window beside the door
			slate.position = Vector2(808, 196)
			slate.z_index = -4
			room.add_child(slate)
	var i := 0
	for line in Content.bubbles.get(id, []):
		if not valid(room) or (Story.busy and not _hearing):
			break
		var text := Story.format_text(str(line[1]))
		if id == "a4_fair_dodgems" and i == 2:       # "Into things."
			_sound(["metal_clang"], -8.0)
			room.spawn_fx("sparks", Vector2(1640, 214), 14.0)
		if not await bubble(room, t if str(line[0]) == "tess_fair" else room.player, text, 1.6 if text.length() <= 27 else 2.6):
			return
		i += 1
	if is_instance_valid(slate):
		slate.want = 0.0
	if valid(room):
		_fair_on = false

## A scene has begun and they are still talking: it lets them finish. Whoever walks on without a stop is at the bottles before
## the taffy is through.
func hear_out(room: Node) -> bool:
	_hearing = true
	await until(room, func(): return not _fair_on, 5.0)
	if valid(room):
		_hearing = false
	return valid(room)

func _by_the_sleeve(room: Node) -> void:
	_beside.gap = 13.0
	_beside.pose = "stroll_hold"
	await wait(room, 1.1)
	if valid(room) and _beside:
		_beside.gap = Beside.GAP
		_beside.pose = "stroll"

# ================================================================ 3. the photo booth
## The event, on the way from the gate. Who comes from the other side passes `at` far away from it: _booth_watch() waits for him.
func a4_booth(room: Node) -> void:
	if absf(room.player.position.x - BOOTH.x) < 70.0:
		await _booth(room)

func use_booth(room: Node, _prop) -> void:
	if dating() and not has("a4_booth_done") and _beside:
		await _booth(room)
	else:
		await Act4.look(room, "booth")

func _booth_watch(room: Node) -> void:
	if has("a4_booth_done") or _beside.who.mode != "beside":
		return
	var d := absf(room.player.position.x - BOOTH.x)
	if not _later:
		if d < 24.0:
			_booth(room)
		return
	if d < 60.0:
		_later_t += 1
	if d > 90.0:
		_later_gone = true
	# she stays where the fun is; that also says where to go
	_beside.wait_at = Vector2(BOOTH.x + 22.0, 238.0) if d > 110.0 else Vector2.INF
	if _later_t >= 900 or (_later_gone and d < 40.0):
		_booth(room)

func _booth(room: Node) -> void:
	_later = false
	_later_t = 0
	_later_gone = false
	_beside.wait_at = Vector2.INF
	_begin(room)
	open(room, BOOTH.x, 1.2)
	if not await hear_out(room):
		return
	var p: Player = room.player
	var t := _her(room)
	var flip := figure(room, "strand_tumbler")       # he holds the curtain and looks discreetly at the sky
	if flip:
		pose(flip, "look_up")
	# she takes his sleeve and pulls; a step or two he did not plan, up to the curtain: there their faces are above the words
	var by := 1.0 if p.position.x < BOOTH.x else -1.0
	if not await walk(room, t, p.position + Vector2(15.0 * by, -3.0), 130.0):
		return
	face_each_other(p, t)
	pose(t, "hold_sleeve")
	if not await pause(room, 0.35):
		return
	pose(t, "")
	_sound(["cloth", "whoosh"], -14.0)
	if not await _all_there(room, [[t, Vector2(BOOTH.x + 11.0 * by, 246), 95.0], [p, Vector2(BOOTH.x - 11.0 * by, 249), 95.0]]):
		return
	face_each_other(p, t)
	var n := await ask(room, "a4_booth_ask", ["Get in.", "In a minute."])
	if not valid(room):
		return
	if n == 1:
		if flip:
			pose(flip, "")
		_later = true
		_over(room)
		_join(room, 1 if t.position.x > p.position.x else -1)
		return
	flag("a4_booth_done")
	GameState.give_gear("photo_strip")
	GameState.stats["a4_photo"] = "llll"
	if not await _all_there(room, [[t, Vector2(BOOTH.x + 6.0, 230), 90.0], [p, Vector2(BOOTH.x - 8.0, 232), 90.0]]) or not await pause(room, 0.15):
		return
	# ---- behind the curtain
	var c := Things.Curtain.new()
	c.position = BOOTH + Vector2(0, 1)
	room.world_node.add_child(c)
	c.setup(p, t)
	c.stand(-5.0, 1, 5.0, -1)
	p.visible = false
	t.visible = false
	_sound(["paper_slide", "whoosh"], -10.0)
	c.push[0] = 1.0
	if not await pause(room, 0.4):
		return
	c.push[1] = 1.0
	if not await pause(room, 0.4):
		return
	c.stand(-8.0, 1, 6.0, 1)
	var photo := await _four_flashes(room, p, c)
	if not valid(room):
		return
	GameState.stats["a4_photo"] = photo
	_staged(room)
	p.set_calm({})
	# the shoes do not come out at once
	if not await pause(room, 0.67):
		return
	c.want = 0.0
	p.position = Vector2(BOOTH.x - 12.0, 240)
	t.position = Vector2(BOOTH.x + 8.0, 244)
	p.visible = true
	t.visible = true
	face(p, 1)
	face(t, 1)
	_sound(["paper_slide", "whoosh"], -8.0)
	if not await _show_strip(room, p, t, photo):
		return
	if is_instance_valid(c):
		c.queue_free()
	if flip and is_instance_valid(flip):
		pose(flip, "")
	toast("a4_booth_got")
	toast("a4_next_bottles")
	save()
	_over(room)
	_join(room, 1)

## Not a cutscene: PUNCH, KICK and JUMP are poses, and whatever he is doing when it flashes is printed. Doing nothing means
## that he looks at her.
func _four_flashes(room: Node, p: Player, c) -> String:
	_live(room)
	p.set_calm({"speed": 0.0, "act": false, "keys": ["punch", "kick", "jump"], "drop": false})
	room.focus_camera(BOOTH.x, 1.3, 195.0)
	toast("a4_booth_keys")
	_over_heads(room, "a4_booth_in")
	var skips := _skips
	var photo := ""
	var doing := ""
	var left := 0
	var tick := 0
	while photo.length() < 4:
		if not await one(room):
			return "llll"
		if _skips > skips:
			return "llll"
		tick += 1
		left = maxi(left - 1, 0)
		var due := 210 + photo.length() * 90
		for k in [["punch", "p"], ["kick", "k"], ["jump", "j"]]:
			if p.consume(k[0]):
				doing = k[1]
				left = maxi(due - tick, 60) + 1         # he holds it until it flashes
				if doing == "p":
					c.push[0] = 1.0
				_sound(["whoosh"], -14.0)
		if left == 0:
			doing = ""
		c.lift[0] = move_toward(c.lift[0], 11.0 * absf(sin(tick * 0.11)) if doing == "j" else 4.0 if doing == "k" else 0.0, 1.5)
		if tick == due - 45 and photo.length() == 2:       # one shoe steps on another
			c.stand(-1.0, 1, 6.0, 1)
			_over_heads(room, "a4_booth_mid", {}, 1.4)
		if tick >= due:
			photo += doing if doing != "" else "l"
			left = mini(left, 20)
			c.flash = 1.0
			if photo.length() == 3:
				c.stand(-8.0, 1, 6.0, 1)
			world.hud.screen_flash(0.28)
			_sound(["camera_flash", "ui_confirm"], -6.0)
			get_tree().create_timer(0.35, false).timeout.connect(func(): _sound(["ride_motor", "paper_slide"], -20.0))
	return photo

## The strip, large: she holds it, he looks over her shoulder. Her thumb is beside the first picture in which he looks at her.
func _show_strip(room: Node, p: Player, t: NPC, photo: String) -> bool:
	pose(t, "offer")
	var sheet := Things.Sheet.new()
	room.add_child(sheet)
	var s: Control = Things.strip(photo)
	sheet.put(s)
	var v := _view()
	var big := minf((v.size.y - 12.0) / s.size.y, 1.1)
	s.scale = Vector2(big, big)
	s.position = Vector2(v.size.x * 0.5 + 74.0, v.end.y + 10.0)
	_glide().tween_property(s, "position:y", v.position.y + (v.size.y - s.size.y * big) * 0.5, 0.35).set_ease(Tween.EASE_OUT).set_trans(Tween.TRANS_BACK)
	if not await pause(room, 3.0):
		return false
	var looks := photo.find("l")
	if looks >= 0:
		s.point_at(looks)
	# smaller and up, out of the way of the words
	_settle()
	var tw := _glide().set_parallel(true)
	tw.tween_property(s, "scale", Vector2(0.8, 0.8), 0.25)
	tw.tween_property(s, "position", Vector2(v.size.x * 0.5 + 90.0, v.position.y + 8.0), 0.25)
	if not await talk(room, "a4_booth_look" if looks >= 0 else "a4_booth_posed", {0: {"tess_fair": "offer"}}):
		return false
	# inside his jacket, not into the bag
	face_each_other(p, t)
	pose(t, "")
	pose(p, "offer")
	_settle()
	_glide().tween_property(s, "position:y", v.end.y + 20.0, 0.45).set_ease(Tween.EASE_IN)
	if not await pause(room, 0.6):
		return false
	pose(p, "")
	sheet.queue_free()
	return true

# ================================================================ 4. the dance
## The hall as they find it: the ride stands still, one row of bulbs in four, Birdie at the organ, a dozen people along the glass.
func _ready_the_hall(room: Node) -> void:
	_spin(room, "carousel", 0.0, 0.01)
	var b := person(room, "birdie", ORGAN, {"facing": -1})
	b.home = ORGAN
	b.mode = "idle"
	b.rest_pose = "stand"
	b.facing = -1
	var danced := has("a4_dance_done")
	for i in GUESTS.size():
		var who: Array = GUESTS[i]
		var on_the_floor: bool = not danced and who[1] > 380 and who[1] < 740      # they make room for the two later
		var g := person(room, "guest_%d" % i, Vector2(who[1], who[2] + (9.0 + i % 3 * 4.0 if on_the_floor else 0.0)), {"sprite": who[0], "facing": who[3], "pose": "dance" if str(who[0]).begins_with("pair_") else "stand"})
		g.talkable = false
	_rock_them(room)
	_bulbs = Things.Bulbs.new()
	room.add_child(_bulbs)
	if has("a4_dance_done"):
		_bulbs.all_on()

## They rock from foot to foot with the organ, and the couples turn now and then.
func _rock_them(room: Node) -> void:
	var s := 0.0
	while valid(room) and room.find_npc("guest_0") != null:
		s += 1.0 / 60.0
		for i in GUESTS.size():
			var g: NPC = room.find_npc("guest_%d" % i)
			if g == null:
				continue
			g.lean = 0.055 * float(GUESTS[i][4]) * sin(TAU * s / (OurSong.BAR * 2.0) + GUESTS[i][1] * 0.02) if g.scripted_anim != "walk" else 0.0
			if str(GUESTS[i][0]).begins_with("pair_") and fposmod(s + i, OurSong.BAR * 4.0) < 1.0 / 60.0:
				g.facing = -g.facing
		await one(room)

func a4_dance(room: Node) -> void:
	_begin(room)
	open(room, 692.0, 1.15)
	var p: Player = room.player
	var t := _her(room)
	if _bulbs == null:
		_ready_the_hall(room)
	Audio.run_down(2.8)                # the fair outside runs down like a clock
	var way := func(a: Actor, to: Vector2) -> float: return clampf(a.position.distance_to(to) / 2.6, STROLL, 190.0)      # from Wheel Pier it is the whole hall
	var his := Vector2(732, 249)       # high enough for the box with the two answers
	var hers := Vector2(696, 252)
	if not await _all_there(room, [[p, his, way.call(p, his), "stroll"], [t, hers, way.call(t, hers)]]):
		return
	face(p, 1)                         # somewhere to put the walrus
	if not await pause(room, 0.6):
		return
	_set_down(room)
	if not await pause(room, 0.7):
		return
	face_each_other(p, t)
	var n := await ask(room, "a4_dance_ask", ["May I?", "I don't dance."])
	if not valid(room):
		return
	for i in GUESTS.size():            # they make room
		var g: NPC = room.find_npc("guest_%d" % i)
		if g != null and absf(g.position.y - GUESTS[i][2]) > 1.0:
			_steps_back(room, g, float(GUESTS[i][2]))
	if await _dance(room, n == 1):
		await _name(room)

## Backwards: nobody turns their back on a dance floor.
func _steps_back(room: Node, g: NPC, y: float) -> void:
	while valid(room) and is_instance_valid(g) and g.position.y > y:
		g.position.y = maxf(g.position.y - 0.4, y)
		await one(room)

func _set_down(room: Node) -> void:
	_boxed = Things.walrus(18.0)
	_boxed.position = BOX
	_boxed.offset.y -= 30.0 / _boxed.scale.y
	if _boxed.region_enabled:          # its face is turned to the floor
		_boxed.region_rect.position.x = _boxed.region_rect.size.x
	_boxed.scale.x = -absf(_boxed.scale.x)
	room.world_node.add_child(_boxed)

## The two of them in one picture, or, as long as nobody has drawn it, two people who hold each other's hands.
class Two:
	var room: Node
	var him: Player
	var her: NPC
	var pair: Couple = null
	var at := Vector2.ZERO
	var side := -1              # he is west (-1) or east (1) of her
	var gap := 10.0
	var lean := 0.0
	var spin := 0.0

	func _init(r: Node, a: Player, b: NPC) -> void:
		room = r
		him = a
		her = b

	func take(what: String) -> void:
		at = (him.position + her.position) * 0.5
		side = -1 if him.position.x <= her.position.x else 1
		gap = 6.5 if what == "forehead" else 10.0
		him.vel = Vector2.ZERO
		him.control_enabled = false
		pair = room.pair_start("nico", "tess", what, at)
		show(what)
		place()

	func show(what: String) -> void:
		if pair != null and is_instance_valid(pair):
			if pair.has_pose(what) and pair.scripted_anim != what:
				pair.show_pose(what)
			return
		for a in [him, her]:
			a.scripted_anim = "hold_hand" if a.has_pose("hold_hand") else ""

	func can(what: String) -> bool:
		return pair != null and is_instance_valid(pair) and pair.has_pose(what)

	func turn() -> void:
		side = -side
		if pair != null and is_instance_valid(pair):
			pair.turn()

	func place() -> void:
		Things.lit(room, [him, her, pair])
		if pair != null and is_instance_valid(pair):
			pair.position = at
			pair.lean = lean
			pair.spin = spin
			return
		him.position = at + Vector2(gap * side, 0.0)
		her.position = at + Vector2(-gap * side, -1.0)
		him.facing = -side
		her.facing = side
		him.lean = lean * 0.5
		her.lean = lean
		her.spin = spin

	func let_go(at_once: bool = false) -> void:
		if pair != null and is_instance_valid(pair):
			pair.lean = 0.0
			pair.spin = 0.0
			room.pair_end(at_once)
		pair = null
		for a in [him, her]:
			if is_instance_valid(a):
				a.lean = 0.0
				a.spin = 0.0
				a.scripted_anim = ""

## False when the room has gone. Nothing in here can fail: who only stands dances too.
func _dance(room: Node, short: bool) -> bool:
	var p: Player = room.player
	var t := _tess(room)
	var song := OurSong.new()
	var two := Two.new(room, p, t)
	var spot := Things.Spot.new()
	var skips := _skips
	_dim(room, 0.5, 1.6)
	if short:
		if not await _over_heads(room, "a4_dance_dont"):
			return false
		if not await walk(room, t, p.position + Vector2(-22.0, 2.0), 80.0):
			return false
		spot.position = (p.position + t.position) * 0.5       # the light waits at his feet
		room.add_child(spot)
		song.begin(OurSong.SHORT, 0.3)
	else:
		# she does not answer; she walks out, turns round and holds out her hand
		if not await walk(room, t, LIGHT, 70.0):
			return false
		spot.position = LIGHT
		room.add_child(spot)
		face(t, 1 if p.position.x > t.position.x else -1)
		pose(t, "offer")
		song.begin(0.0, 0.3)
	_in_time = true
	_live(room)
	room.set_arena(330.0, 790.0)
	room.focus_camera(spot.position.x, 1.15, 250.0)
	if not short and not await _until_he_comes(room, song, spot, skips):
		return false
	p.set_calm({})
	pose(p, "")
	pose(t, "")
	two.take("dance")
	var line = null
	if _skips == skips:
		line = await _carried(room, two, song, spot, short, skips)
		if not valid(room):
			return false
	if _skips == skips:
		if not await _west(room, two, song, spot, line, skips):
			return false
	# ---- also after SKIP: everybody and everything as the end of the dance leaves them
	flag("a4_dance_done")
	_in_time = false
	if is_instance_valid(line):
		line.go()
	world.hud.caption("", "", 0.0)
	if _bulbs:
		_bulbs.all_on()
	Audio.stop_music(0.8 if _skips > skips else 2.5)
	two.let_go()
	if is_instance_valid(spot):
		spot.want = 0.0
	_dim(room, 1.0, 1.2)
	_lights_up(room, [p, t])
	room.clear_arena()
	_staged(room)
	return true

func _lights_up(room: Node, who: Array) -> void:
	for i in 100:
		Things.lit(room, who)
		if not await one(room):
			return
	for a in who:
		if is_instance_valid(a):
			a.modulate = Color.WHITE

## Birdie plays the first bar again and again until there are two in the light. After eight seconds she fetches him.
func _until_he_comes(room: Node, song, spot, skips: int) -> bool:
	var p: Player = room.player
	var t := _tess(room)
	p.set_calm({"pose": "stroll", "speed": STROLL, "act": false})
	var ticks := 0
	while _skips == skips:
		if not await one(room):
			return false
		if song.tick():
			spot.beat()
		if song.at >= OurSong.BAR:
			song.begin(0.0, 0.12)
			spot.beat()
		ticks += 1
		Things.lit(room, [t])
		Things.lit(room, [p], clampf(1.6 - Vector2((p.position.x - spot.position.x) / 48.0, (p.position.y - spot.position.y) / 22.0).length(), 0.0, 1.0))
		var way: Vector2 = p.position - t.position
		if absf(way.x) < 34.0 and absf(way.y) < 46.0:
			break
		if ticks == 480:
			_over_heads(room, "a4_dance_fetch")
			pose(t, "")
		if ticks > 480:
			t.scripted_anim = "walk"
			t.facing = 1 if way.x > 0.0 else -1
			t.position += way.limit_length(74.0 / 60.0)
	# the last step is hers: she draws him in
	t.scripted_anim = ""
	p.set_calm({})
	p.control_enabled = false
	pose(t, "offer")
	var to := t.position + Vector2(-21.0 if p.position.x < t.position.x else 21.0, 1.0)
	while _skips == skips and p.position.distance_to(to) > 1.0:
		if not await one(room):
			return false
		if song.tick():
			spot.beat()
		p.scripted_anim = "walk"
		p.position = p.position.move_toward(to, 1.3)
		p.facing = 1 if p.position.x < t.position.x else -1
	return valid(room)

## The light carries them in a slow figure of eight. The stick turns and leans them; on the first beat of a bar PUNCH or KICK is
## a dip and JUMP a twirl (pressed in between it waits for the next one), and each switches on another row of bulbs.
func _carried(room: Node, two: Two, song, spot, short: bool, skips: int):
	var theta := 0.0
	var wants := ""
	var move := ""
	var move_t := 0
	var stick := 0.0
	var turned := 60
	var said := {}
	var owed: Array = []
	var words: Array = Content.captions.get("a4_song_short" if short else "a4_song_heard", [])
	var next := 0
	var line = null
	while song.at < OurSong.WEST and _skips == skips:
		if not await one(room):
			return null
		var first: bool = song.tick()
		if first:
			spot.beat()
		# ---- the words, each when it is sung
		var from := next + 4 - words.size()
		if next < words.size() and song.at >= OurSong.LINES[from] - 0.45:
			if next == words.size() - 1:
				world.hud.caption("", "", 0.0)
				line = Things.SongLine.new()
				world.hud.add_child(line)
				line.setup(Story.format_text(str(words[next][1])), "west")
			else:
				world.hud.caption("", Story.format_text(str(words[next][1])), OurSong.LINES[from + 1] - OurSong.LINES[from])
			next += 1
		# ---- what he does
		if Input.is_action_just_pressed("punch") or Input.is_action_just_pressed("kick"):
			wants = "dip"
		elif Input.is_action_just_pressed("jump"):
			wants = "twirl"
		if wants != "" and move == "":
			if first or song.off_beat() < OurSong.NEAR:
				move = wants
				wants = ""
				move_t = 0
				_sound(["whoosh"], -16.0)
				if _bulbs:
					_bulbs.another()
				if two.can("dance_" + move):
					two.show("dance_" + move)
				if not short and not said.has(move):
					said[move] = true
					owed.append("a4_dance_" + move)
		var tip := 0.0
		if move != "":
			move_t += 1
			var u := minf(move_t / (58.0 if move == "dip" else 46.0), 1.0)
			if not two.can("dance_" + move):
				if move == "dip":
					tip = -two.side * 0.40 * sin(PI * u)
				else:
					two.spin = TAU * smoothstep(0.0, 1.0, u)
			if u >= 1.0:
				move = ""
				two.spin = 0.0
				two.show("dance")
		var x := Input.get_axis("move_left", "move_right")
		stick = move_toward(stick, x, 0.07)
		turned += 1
		if absf(x) > 0.5 and signf(x) == float(two.side) and turned > 45 and move == "":
			turned = 0
			two.turn()
		two.lean = tip + stick * 0.09 + 0.025 * sin(TAU * song.at / (OurSong.BAR * 2.0))
		# ---- the light
		theta += 26.0 / 60.0 / maxf(Vector2(140.0 * cos(theta), 75.0 * cos(2.0 * theta)).length(), 30.0)
		two.at = two.at.move_toward(Vector2(LIGHT.x + 140.0 * sin(theta), 287.5 + 37.5 * sin(2.0 * theta)), 0.95)
		two.place()
		spot.position = spot.position.lerp(two.at, 0.2)
		room.focus_camera(two.at.x, 1.15, 250.0)
		# ---- what they say; from second 20 on nobody says anything
		if not short and song.at < 20.0:
			if song.at >= 4.0 and not said.has("feet"):
				said["feet"] = true
				_over_heads(room, "a4_dance_feet")
			elif song.at >= 14.0 and not said.has("terrible") and _mouths == 0:
				said["terrible"] = true
				_over_heads(room, "a4_dance_terrible", {2: 1.2})
			elif not owed.is_empty() and _mouths == 0 and (song.at < 11.5 or said.has("terrible")):
				_over_heads(room, owed.pop_front())
	return line

## The one note their tape has always swallowed.
func _west(room: Node, two: Two, song, spot, line, skips: int) -> bool:
	if is_instance_valid(line):
		line.brighten()
	two.spin = 0.0
	two.show("idle")
	# he stops dead, she walks into him
	for i in 16:
		if not await one(room):
			return false
		song.tick()
		two.lean = two.side * 0.10 * sin(PI * i / 15.0)
		two.place()
	if not await _hold(room, two, song, spot, OurSong.BAR * 2.0, skips):
		return false
	_over_heads(room, "a4_dance_west")
	if not await _hold(room, two, song, spot, 0.5, skips):
		return false
	if is_instance_valid(line):
		line.go()
	if _skips > skips:
		return true
	two.lean = -two.side * 0.07          # far enough back to see his face
	if not await _hold(room, two, song, spot, 0.6, skips):
		return false
	_over_heads(room, "a4_dance_guy")
	if not await _hold(room, two, song, spot, 0.5, skips):
		return false
	if _skips > skips:
		return true
	# she laughs until she has to hold on to him. He stays where he is, an arm's length away, and has it coming
	two.let_go(true)
	two.lean = 0.0
	two.gap = 13.0
	two.place()
	two.him.set_calm({"speed": 0.0, "pose": "shy", "act": false})
	pose(two.her, "laugh")
	if not await _hold(room, two, song, spot, 1.8, skips):
		return false
	two.him.set_calm({})
	two.take("forehead")
	song.begin(OurSong.LAST, 0.5)
	if not await _hold(room, two, song, spot, OurSong.CHORD - OurSong.LAST, skips):
		return false
	spot.beat()
	if _bulbs:
		_bulbs.all_on()
	if not await _hold(room, two, song, spot, 1.1, skips):
		return false
	_sound(["applause", "crowd_cheer"], -14.0)       # softly, as one does after midnight
	for i in [1, 2, 4, 7, 8, 11]:
		pose(room.find_npc("guest_%d" % i), "victory" if i in [2, 8] else "talk")
	return await _hold(room, two, song, spot, 2.6, skips)

## They stand in the light while the organ goes on; at least `secs`, and until nobody is speaking.
func _hold(room: Node, two: Two, song, spot, secs: float, skips: int) -> bool:
	var left := int(secs * 60.0)
	while (left > 0 or _mouths > 0) and _skips == skips:
		if not await one(room):
			return false
		left -= 1
		if song.tick():
			spot.beat(0.6)
		two.place()
		spot.position = spot.position.lerp(two.at, 0.2)
		room.focus_camera(two.at.x, 1.15, 250.0)
	return valid(room)

# ================================================================ 5. the name
## Only when the game was closed before everything was said: the things are his already, the words come again.
func a4_name(room: Node) -> void:
	_begin(room)
	open(room, 850.0, 1.25)
	room.focus_camera(850.0, 1.25, 235.0)
	if _bulbs == null:
		_ready_the_hall(room)
	_her(room)
	if _boxed == null:
		_set_down(room)
	await _name(room)

func _name(room: Node) -> void:
	if int(GameState.key_items.get("organ_roll", 0)) == 0:
		GameState.give_key("organ_roll")
	GameState.give_gear("ride_token")
	GameState.add_note("a4_song")
	save()
	var p: Player = room.player
	var t := _her(room)
	var b := person(room, "birdie", ORGAN)
	b.rest_pose = "stand"
	# a crack like a pistol shot: the lid is off
	_sound(["crate_break"], -2.0)
	_sound(["metal_clang"], -8.0)
	room.shake(3)
	var lid := Things.Lid.new()
	lid.position = Vector2(-13, -34)
	lid.rotation = -0.12
	b.visual.add_child(lid)
	face(b, 1)
	face(p, 1)
	face(t, 1)
	if not await pause(room, 0.5):
		return
	room.focus_camera(850.0, 1.25, 235.0)
	for i in GUESTS.size():
		pose(room.find_npc("guest_%d" % i), "")
	if not await _all_there(room, [[t, Vector2(830, 272), 84.0], [p, Vector2(800, 285), 84.0]]):
		return
	face(p, 1)
	face(t, 1)
	if _skips < 2:
		var sheet := Things.Sheet.new()
		room.add_child(sheet)
		var plate := Things.Plate.new()
		sheet.put(plate)
		plate.position = _view().get_center() - plate.size * 0.5
		plate.modulate.a = 0.0
		create_tween().tween_property(plate, "modulate:a", 1.0, 0.25)
		if not await pause(room, 3.2):
			return
		create_tween().tween_property(plate, "modulate:a", 0.0, 0.25)
		if not await pause(room, 0.3):
			return
		sheet.queue_free()
	if not await talk(room, "a4_name_1", {3: {"tess_fair": "offer"}}):       # her palm flat on the roll
		return
	if not await pause(room, 1.5):
		return
	for way in [-1, 1]:                # somewhere to put the lid; she keeps it
		face(b, way)
		if not await pause(room, 0.5):
			return
	face(b, -1)
	if not await _over_heads(room, "a4_name_birdie") or not await pause(room, 0.6):
		return
	_glide().tween_property(t, "lean", 0.24, 0.5)       # over the roll again, to have somewhere to look
	if not await pause(room, 1.4):
		return
	_settle()
	t.lean = 0.0                       # up again, too fast
	if not await talk(room, "a4_name_2", {}, {0: func(): face(t, -1)}):
		return
	if not await walk(room, b, Vector2(856, 262), 70.0):
		return
	face(b, -1)
	face(t, 1)
	pose(b, "offer")
	pose(t, "offer")
	_sound(["cash", "ui_confirm"], -14.0)
	if not await _over_heads(room, "a4_name_token"):
		return
	pose(b, "")
	pose(t, "")
	flag("a4_name_seen")
	toast("a4_name_got")
	# Nico fetches the walrus; behind them the ride starts, and people climb on
	if not await walk(room, p, BOX + Vector2(10, 14), 90.0):
		return
	if is_instance_valid(_boxed):
		_boxed.queue_free()
	_boxed = null
	save()
	if is_instance_valid(lid):
		lid.queue_free()
	walk(room, b, ORGAN, 60.0)
	_climb_on(room)
	music()
	_over(room)
	_join(room, -1)
	toast("a4_next_wheel")

func _climb_on(room: Node) -> void:
	_spin(room, "carousel", 60.0, 5.0)
	_sound(["ride_motor"], -10.0)
	var i := 0
	for g in room.npcs.duplicate():
		if is_instance_valid(g) and g.npc_id.begins_with("guest_") and g.position.x > 420.0 and g.position.x < 690.0 and g.rest_pose != "dance":      # (whoever dances goes on dancing)
			_get_on(room, g, Vector2(490.0 + i * 28.0, 224.0), 0.4 * i)
			i += 1

func _get_on(room: Node, g: NPC, at: Vector2, after: float) -> void:
	if not await wait(room, after) or not is_instance_valid(g):
		return
	if not await walk(room, g, at, 46.0) or not is_instance_valid(g):
		return
	var tw := create_tween()
	tw.tween_property(g, "modulate:a", 0.0, 0.4)
	await tw.finished
	if valid(room) and is_instance_valid(g):
		room.remove_npc(g)

# ================================================================ 6. the top of the wheel
## Both on the bench, each at a window, the walrus on her other side. Already so when the picture comes up.
func _sit_down(room: Node) -> NPC:
	var p: Player = room.player
	var t: NPC = room.find_npc("tess")
	if t == null:
		t = person(room, "tess", ON_BENCH[1], {"sprite": "tess_fair", "facing": 1})
	for row in [[p, 0, -1], [t, 1, 1]]:
		row[0].position = ON_BENCH[row[1]]
		row[0].vel = Vector2.ZERO
		row[0].facing = row[2]
		row[0].visible = true
		row[0].lean = 0.0
		pose(row[0], "sit")
	p.rest_pose = ""
	if not is_instance_valid(_boxed):
		_boxed = Things.walrus(18.0)
		_boxed.offset.y -= 16.0 / _boxed.scale.y
		room.world_node.add_child(_boxed)
	_boxed.position = WALRUS_SEAT
	room.focus_camera(480.0, 1.0, 180.0)
	return t

func a4_gondola(room: Node) -> void:
	_begin(room)
	open(room, 480.0, 1.0)
	_hush(true)
	flag("a4_date_done")
	GameState.set_stage("a4_sunrise")       # not saved before the end: who closes the game up here comes back up here
	var p: Player = room.player
	var t := _sit_down(room)
	_cabin = true
	_rock(room)
	# ---- shot 1: ten seconds, nobody speaks. First the noise of the fair goes, then the music, then there is only wind
	if room.get("vis"):
		room.vis.warm_mood("wide")
		room.vis.rise(["city"], 60.0, 26.0)
	var mist := Things.Mist.new()
	mist.position = Vector2(550, 192)
	room.add_child(mist)
	_sound(["crowd_cheer"], -26.0)
	if not await pause(room, 2.2):
		return
	Audio.stop_music(5.0)
	if not await pause(room, 2.4):
		return
	mist.want = 0.62                        # her sleeve on the glass, and she looks through the hole
	var rub := _glide()
	for i in 6:
		rub.tween_property(t, "lean", 0.07 if i % 2 == 0 else 0.03, 0.26)
	rub.tween_property(t, "lean", 0.0, 0.4)
	if not await pause(room, 2.2):
		return
	_settle()
	t.lean = 0.0
	if Audio.has_sfx("wind_loop"):
		Audio.play_ambient("wind_loop")
	if not await pause(room, 3.2):
		return
	# ---- shot 2: still climbing, slower. Neither looks at the other
	room.focus_camera(480.0, 1.12, 200.0)
	if not await talk(room, "a4_gondola_window"):
		return
	face(t, -1)
	if not await pause(room, 1.7):
		return
	face(t, 1)
	if not await pause(room, 0.8):
		return
	# ---- shot 3: the only thing that is asked of anybody
	if not await _hand(room):
		return
	# ---- shot 4: the top is close, the wheel slows
	room.focus_camera(480.0, 1.3, 205.0)
	_spin(room, "wheel", 4.0, 3.0)
	if not await pause(room, 2.0) or not await talk(room, "a4_gondola_delivery"):
		return
	_two(room, "hands_look")
	if not await talk(room, "a4_gondola_tube" if has("tess_roof_done") else "a4_gondola_card"):
		return
	# on her second guess she laughs. On his last line she stops, and the picture does not move
	if not await talk(room, "a4_gondola_love", {}, {1: func(): _two(room, "hands_laugh"), 2: func(): _two(room, "hands_still")}):
		return
	_two(room, "hands_still")
	if not await pause(room, 1.6):
		return
	if _skips < 2:
		_sound(["cabin_creak", "door"], -20.0)
	if not await pause(room, 1.4) or not await talk(room, "a4_gondola_sign"):
		return
	# ---- shot 5: all of him, for the first time since they got in, and the picture comes closer
	_two(room, "hands_both")
	_glide().tween_property(room, "cam_zoom", 1.6, 9.0).set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT)
	if not await pause(room, 0.7) or not await talk(room, "a4_gondola_ask"):
		return
	if not await _nearer(room):
		return
	# ---- cut. Shot 6: the wheel from the sea, and one gondola at the very top
	if _skips < 2:
		room.pair_end(true)
		if not await _from_the_sea(room, [p, t, _boxed, mist]):
			return
	# ---- shot 8: the wheel turns again, the city comes up
	if is_instance_valid(mist):
		mist.queue_free()
	if not await _down_again(room, p, t):
		return
	await _four_in_the_morning(room)

## The cabin rocks, and the picture with it.
func _rock(room: Node) -> void:
	var s := 0.0
	while _cabin and valid(room):
		s += 1.0 / 60.0
		room.cam_focus = 480.0 + 2.4 * sin(s * 0.9) + 0.8 * sin(s * 2.3)
		await one(room)

## The two of them on the bench, in one picture; it stays the same couple, only what they do changes.
func _two(room: Node, what: String) -> void:
	if _skips < 2 and valid(room):
		room.pair_start("nico", "tess", what, BENCH)

## Her hand on the bench between them: hold GUARD, or a finger on the sign. If he does not take it, she takes his after six seconds.
func _hand(room: Node) -> bool:
	if _skips >= 2:
		return valid(room)
	var skips := _skips
	var sign_up := Things.HoldHere.new()
	sign_up.position = BENCH + Vector2(0, -66)
	room.add_child(sign_up)
	var his := {"hand": false}
	sign_up.done.connect(func(): his.hand = true)
	if is_instance_valid(_skipper):
		_skipper.visible = false            # a finger on the sign is not a wish to leave
	var ticks := 0
	while not his.hand and ticks < 360 and _skips == skips:
		if not await one(room):
			return false
		ticks += 1
	sign_up.queue_free()
	if is_instance_valid(_skipper):
		_skipper.visible = true
	_sound(["cloth"], -20.0)
	if his.hand:
		# nobody says anything. She looks at the two hands, and out of the window again, and does not let go
		_two(room, "hands_his")
		if not await pause(room, 1.7):
			return false
		_two(room, "hands_down")
		if not await pause(room, 2.0):
			return false
		_two(room, "hands")
		return await pause(room, 0.8)
	_two(room, "hands_hers")
	if not await pause(room, 0.9):
		return false
	if not await _over_heads(room, "a4_gondola_hand"):
		return false
	return valid(room)

## Without taking her eyes off him she gives the walrus a push, and it looks out of the window; then one hand on his jacket, the
## clean one.
func _nearer(room: Node) -> bool:
	_two(room, "hands_both")
	if _skips < 2 and is_instance_valid(_boxed):
		_sound(["cloth", "ui_move"], -18.0)
		Things.look_away(_boxed)
	if not await pause(room, 0.9):
		return false
	_two(room, "hands_cloth")
	return await pause(room, 2.0)

func _from_the_sea(room: Node, hide: Array) -> bool:
	_settle()
	_cabin = false
	for n in hide:
		if is_instance_valid(n):
			n.visible = false
	flag("a4_wide")
	if room.get("vis"):
		room.vis.refresh_state(0.0)
	var near := func(k: float): room.focus_camera(480.0, lerpf(1.0, 2.15, k), lerpf(180.0, 152.0, k))
	near.call(0.12)
	room._update_camera(true)
	var sea := Things.FromTheSea.new()
	sea.position = Vector2(480, 235)
	sea.z_index = 40
	sea.bare = not (room.get("vis") and room.vis.mood == "wide")
	room.add_child(sea)
	# the song comes in with the end of the third line, so that the last one is sung while it can be read, and he is home on "me"
	Audio.play_from(OurSong.ID, OurSong.LINES[3] - 5.0, 0.8)
	_in_time = true
	var skips := _skips
	var ticks := 0
	var words: Array = Content.captions.get("a4_gondola_song", [])
	while ticks < 660 and _skips == skips:
		if ticks == 0 or ticks == 300:
			var row: Array = words[ticks / 300]
			world.hud.caption("", Story.format_text(str(row[1])), float(row[2]))
		# up to the one gondola while two shapes become one, and back again as the lamps run down the rim
		near.call(lerpf(0.12, 1.0, smoothstep(0.0, 1.0, ticks / 190.0)) * (1.0 - smoothstep(0.0, 1.0, clampf((ticks - 310) / 300.0, 0.0, 1.0))))
		if ticks == 180:
			sea.one_want = 1.0
		sea.run = smoothstep(0.0, 1.0, clampf((ticks - 260) / 370.0, 0.0, 1.0))
		if ticks == 620:
			sea.speed = 0.0
			_spin(room, "wheel", 0.0, 0.8)
		if not await one(room):
			return false
		ticks += 1
	# ---- shot 7: very small voices from below, and a crowd that cheers without knowing why
	if _skips == skips:
		_sound(["crowd_cheer"], -17.0)
		for row in Content.captions.get("a4_gondola_below", []):
			world.hud.caption(Content.character_name(str(row[0])), Story.format_text(str(row[1])), float(row[2]))
			if not await pause(room, float(row[2])):
				return false
			_sound(["applause", "crowd_cheer"], -20.0)
	_in_time = false
	world.hud.caption("", "", 0.0)
	sea.queue_free()
	return valid(room)

## Her head on his shoulder, her eyes shut, the walrus at the window; and the last notes.
func _down_again(room: Node, p: Player, t: NPC) -> bool:
	_settle()
	flag("a4_wide", false)
	if room.get("vis"):
		room.vis.refresh_state(0.0)
		room.vis.rise(["city"], -60.0, 16.0)
	_spin(room, "wheel", 8.0, 2.0)
	_cabin = true
	_rock(room)
	room.focus_camera(480.0, 1.2, 200.0)
	room.pair_end(true)
	for a in [p, t]:
		a.visible = true
		a.facing = 1
	p.position = Vector2(466, 246)
	t.position = Vector2(484, 246)
	if is_instance_valid(_boxed):
		_boxed.visible = true
	if room.pair_start("nico", "tess", "shoulder", Vector2(475, 246)) == null:
		pose(p, "sit")
		pose(t, "sit")
		t.lean = -0.13
	if _skips < 2:
		Audio.play_from(OurSong.ID, OurSong.LAST - 2.0, 0.4)
	if not await pause(room, 1.2) or not await talk(room, "a4_gondola_night"):
		return false
	if not await pause(room, 2.0):
		return false
	Audio.stop_music(1.8)
	var barge := Things.Barge.new()
	barge.position = Vector2(586, 172)
	room.add_child(barge)
	for i in 7:
		if not await pause(room, 0.42):
			return false
		barge.lamps = i + 1
		if _skips < 2:
			_sound(["lamp_on", "ui_move"], -24.0)
	return await pause(room, 3.0)

## Black, the title, and the Midway hours later. The event that waits there starts when the picture is back.
func _four_in_the_morning(room: Node) -> void:
	Audio.stop_music(1.5)
	flag("a4_wide", false)
	_title_due = true
	if is_instance_valid(_skipper):
		_skipper.queue_free()
	_skipper = null
	await SceneFlow.fade_out(1.4)
	if not valid(room):
		_title_due = false
		return
	_cabin = false
	room.act_end()
	room.player.scripted_anim = ""
	var sheet := Things.Sheet.new(125)            # above the black
	world.add_child(sheet)
	var title := Things.Title.new(short("hud a4_sunrise"))
	sheet.put(title)
	create_tween().tween_property(title, "modulate:a", 1.0, 0.5)
	var next := await go("bw_midway", "x:1240", 0.0)
	_title_due = false
	if next == null:
		if is_instance_valid(sheet):
			sheet.queue_free()
		return
	Story.busy = true
	next.set_cutscene(true)            # nobody walks about in the dark
	await wait(next, 2.4)
	if is_instance_valid(sheet):
		create_tween().tween_property(title, "modulate:a", 0.0, 0.5)
		sheet.get_tree().create_timer(0.6).timeout.connect(sheet.queue_free)
	await SceneFlow.fade_in(1.2)
	if valid(next):
		save()
		next.set_cutscene(false)
		Story.busy = false

## A save that was made up there after all (the wheel is over, the morning has not begun): down to the Midway.
func a4_off_the_wheel(room: Node) -> void:
	open(room, 480.0)
	await _four_in_the_morning(room)

# ================================================================ after the act
## The first time he speaks to her in the shop once everything is over: the song on a record, with a label.
func talk_tess(room: Node, npc: NPC) -> bool:
	if room.room_id != "int_records" or not has("act4_welcomed") or "the_record" in GameState.gear:
		return false
	GameState.give_gear("the_record")
	_begin(room)
	open(room)
	face_each_other(room.player, npc)
	room.act(npc, "offer")
	_sound(["paper_slide", "ui_confirm"], -8.0)
	toast("a4_record_got")
	save()
	if await pause(room, 0.9):
		await talk(room, "a4_record", {0: {"tess": "offer"}})
	if valid(room):
		_over(room)
	return true
