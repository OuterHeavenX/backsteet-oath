extends Act4Part
## Floor 31: the Paper Trail, Everett Quill and the Missing shelf. Called by act4.gd; the words are in
## tools/content/act4/text_*.py, the plan is docs/ACT_FOUR.md, how scenes are made is in README.md beside this file.
##
##   a4_paper      three pairs of men run boxes to the shredder; a man who is hit drops his (errand "shred")
##   quill_intro   an event of its own: the fight begins when its flag is set and Nico stands at x 600
##   the fight     boss_quill.gd; the shelves with their cranks are RollingShelf, small drawn things RecordsThings
##   quill_defeat  beaten_quill: the licence, the first stamp, the telephone
##   a4_missing    the call goes on while Nico walks about, until the shredder has the telephone

const BOXES := ["henderson", "odette", "strand", "benny", "spoon", "precinct"]
const PLACES := {"quill": Vector2(760, 270), "harrow": Vector2(720, 250), "stone": Vector2(800, 290)}
const STAIRS := Vector2(1040, 226)
const LIFT := Vector2(90, 226)
const SHREDDER := Vector2(960, 228)
const SEAT := Vector2(780, 264)                  # Quill, beaten: far enough back that the text box leaves him in the picture
const AFTER := {"harrow": Vector2(688, 250), "stone": Vector2(716, 243)}      # here they pick up his papers, still during the run (tell.gd)

var lost: Array = []             # boxes the shredder got in this visit
var _late: Control = null        # the message that says so
var hit_once := false
var snow: RecordsThings.PaperSnow
var jackets: RecordsThings.Jackets
var phone: RecordsThings.Phone

func enter(room) -> void:
	if room.room_id != "up_archive":
		return
	lost = []
	hit_once = false
	snow = null
	jackets = null
	phone = null
	var shelves: Array = []
	for pr in room.props:
		if pr.type == "shelf_crank":
			shelves.append(RollingShelf.put(room, pr, -1 if pr.position.x > 800.0 else 1))
	room.set_meta("shelves", shelves)
	if GameState.check("stage==a4_tower & !a4_paper_done"):
		_filers(room)
	elif GameState.check("stage==a4_tower & quill_intro_seen & !boss_quill"):
		_hang_jackets(room)
	elif GameState.check("boss_quill & stage>=a4_tower & stage<=a4_tell & !a4_told"):
		_after_him(room)

## After a defeat by Quill he gets up a few steps before him; in the Paper Trail at the lift, where it began.
func retry_up_archive() -> String:
	return "x:430" if GameState.check("a4_paper_done & !boss_quill") else ""

func _sfx(ids: Array, db: float = 0.0, pitch: float = 0.06) -> void:
	for id in ids:
		if Audio.has_sfx(id):
			Audio.sfx(id, db, pitch)
			return

func _prop(room, type: String) -> Prop:
	for pr in room.props:
		if is_instance_valid(pr) and pr.type == type:
			return pr
	return null

# ---------------------------------------------------------------- the cranks, the bin
func use_crank1(room, prop) -> void:
	await _crank(room, prop, "crank1")

func use_crank2(room, prop) -> void:
	await _crank(room, prop, "crank2")

func use_crank3(room, prop) -> void:
	await _crank(room, prop, "crank3")

func _crank(room, prop: Prop, id: String) -> void:
	if has("boss_quill"):
		await Act4.look(room, id)
		return
	for s in room.get_meta("shelves", []):
		if s.crank == prop:
			s.pull()
			room.player.set_state("pickup")
			room.player.vel = Vector2.ZERO

## What went into the shredder can still be read: for the ending, not for the money.
func use_bin(room, _pr) -> void:
	for box in BOXES:
		if not has("a4_box_" + box):
			flag("a4_box_" + box)
			await say(room, "bin_" + box)
			return
	await Act4.look(room, "bin")

# ---------------------------------------------------------------- the Paper Trail
## Before the trail begins the men stand about the shelves with their boxes. They are swapped for fighters when they start.
func _filers(room) -> void:
	for wv in room.enc.get("waves", []):
		if not str(wv.id).begins_with("paper"):
			continue
		for e in wv.enemies:
			var n: NPC = room.spawn_npc("filer", str(e.id), Vector2(float(e.x), float(e.y)), {"mode": "idle", "talk": false, "facing": 1})
			n.set_meta("wave", str(wv.id))
			var box := str(e.get("errand", {}).get("box", ""))
			if box != "" and not has("a4_box_" + box):
				_load(n, box)

## The name on the lid is the first word of what the toast tells about it.
static func box_name(box: String) -> String:
	return Act4Part.short("box_" + box).split(":")[0]

func _load(a: Actor, box: String) -> void:
	a.held = "crate"                       # walks with both arms full; the box itself is drawn by FileBox
	a.weapon_spr.visible = false
	var pic := RecordsThings.FileBox.new()
	pic.setup(a, box_name(box))
	a.set_meta("box", box)
	a.set_meta("box_pic", pic)

func _unload(a: Actor) -> void:
	a.held = ""
	var pic = a.get_meta("box_pic", null)
	if pic != null and is_instance_valid(pic):
		pic.queue_free()
	a.remove_meta("box_pic")

## The men of one wave start: in the same tick each fighter takes the place of the man who stood there.
func _start_pair(room, wid: String) -> void:
	room.start_wave(wid)
	room._update_waves()
	_swap(room)

func _swap(room) -> void:
	for e in room.actors.duplicate():
		if not e is Enemy or e.has_meta("filer") or not str(e.wave_id).begins_with("paper"):
			continue
		e.set_meta("filer", true)
		for n in room.npcs.duplicate():
			if n.npc_id == "filer" and str(n.get_meta("wave", "")) == e.wave_id and n.position.distance_to(e.position) < 24.0:
				e.position = n.position
				e.facing = n.facing
				room.remove_npc(n)
				break
		var box := str(e.errand.get("box", ""))
		if box == "":
			continue
		if has("a4_box_" + box):
			e.errand = {}                  # saved before he lost the fight: this man only fights
		else:
			_load(e, box)

func _waiting_near(room, wid: String) -> bool:
	return room.npcs.any(func(n): return n.npc_id == "filer" and str(n.get_meta("wave", "")) == wid and absf(n.position.x - room.player.position.x) < 64.0)

func _nearest(room, wid: String = "") -> Actor:
	var best: Actor = null
	for a in room.actors:
		if a is Enemy and not a.dead and a.team == Actor.TEAM_ENEMY and (wid == "" or a.wave_id == wid):
			if best == null or absf(a.position.x - room.player.position.x) < absf(best.position.x - room.player.position.x):
				best = a
	return best

func _desk_says(room, id: String, wid: String = "") -> void:
	for row in Content.bubbles.get(id, []):
		var who: Actor = room.player if str(row[0]) == "nico" else _nearest(room, wid)
		if who == null:
			return
		if not await bubble(room, who, str(row[1])):
			return

func a4_paper(room) -> void:
	lock(room, short("lock up_archive a4_paper"))
	room.max_alive = maxi(room.max_alive, 8)          # six runners and two umbrellas; whoever runs does not fight
	snow = RecordsThings.PaperSnow.new()
	snow.room = room
	snow.z_index = 20
	room.fx_root.add_child(snow)
	var machine := _prop(room, "shredder")
	if machine:
		machine.shake_t = 20
	_sfx(["shred", "ride_motor", "charge"], -4.0)
	for s in room.get_meta("shelves", []):
		s.live = true
	toast("paper", UIKit.MUSTARD)
	_show_saved(room)
	_start_pair(room, "paper1")
	_desk_says(room, "paper_start")
	var next := ["paper2", "paper3"]
	var t := 0
	while true:
		await get_tree().physics_frame
		if not valid(room):
			return
		if RecordsThings.still(room):
			continue
		t += 1
		if not next.is_empty() and (t >= int(num("quill", "pair_gap", 240.0)) or _waiting_near(room, next[0])):
			var wid: String = next.pop_front()
			t = 0
			_start_pair(room, wid)
			_desk_says(room, "paper_run_2" if wid == "paper2" else "paper_run_3", wid)
		_swap(room)
		_feed(room, machine, t)
		if next.is_empty() and room.enemies_alive() == 0 and room.wave_queue.is_empty() and room.dropping == 0:
			break
	flag("a4_paper_done")
	world.hud.set_timer("")                       # the count belongs to the fight, not to the man who comes now
	if BOXES.any(func(b): return not has("a4_box_" + b)):
		toast("paper_some_lost")
	for n in room.npcs.duplicate():
		if n.npc_id == "filer":
			room.remove_npc(n)
	for s in room.get_meta("shelves", []):
		s.live = false
	snow.on = false
	if room.vis:
		room.vis.show_state("snow_deep")          # what came down lies round the shredder
	unlock(room)
	save()
	_quill_comes(room)

## Whoever stands at the shredder: his box goes down bit by bit, and strips fly.
func _feed(room, machine: Prop, t: int) -> void:
	for e in room.actors:
		if not e is Enemy or not e.has_meta("box_pic") or e.errand.is_empty() or e.errand_t <= 0:
			continue
		var pic = e.get_meta("box_pic")
		if is_instance_valid(pic):
			pic.fed = float(e.errand_t) / maxf(1.0, float(e.errand.get("ticks", 90)))
		if machine:
			machine.shake_t = 3
		if t % 9 == 0:
			room.spawn_directional_debris("scrap_paper", SHREDDER + Vector2(randf_range(-10, 10), -24), 0, 2, false)
		if e.errand_t % 40 == 1:
			_sfx(["shred", "paper_slide", "whiff"], -6.0)

func errand_shred(room, e: Enemy, event: String, _i: int) -> void:
	if not e.has_meta("box_pic"):
		return
	var box := str(e.get_meta("box"))
	_unload(e)
	if event == "broken":
		RecordsThings.BoxDown.drop(room, e.position, box_name(box), 1 if e.position.x >= room.player.position.x else -1)
		for p in room.pickups.duplicate():      # the crate his arms were full of is only a pose
			if p.kind == "weapon" and p.weapon_id == "crate" and p.position.distance_to(e.position) < 60.0:
				room.remove_pickup(p)
		flag("a4_box_" + box)
		room.spawn_cash(int(num("quill", "box_cash", 20.0)), e.position)
		room.spawn_directional_debris("scrap_paper", e.position + Vector2(0, -44), 0, 6, false)
		room.big_word(box_name(box), e.position + Vector2(0, -78), 1.5, UIKit.MUSTARD, 24)
		Audio.sfx("quest_update", -4.0)
		toast("box_" + box)
		if not hit_once:
			hit_once = true
			_desk_word(room, e, "paper_hit")
	else:
		lost.append(box)
		room.spawn_directional_debris("scrap_paper", SHREDDER + Vector2(0, -26), 0, 9, false)
		_tell_lost(box)
	_show_saved(room)

## He says it when he has got his breath back, if he is still there.
func _desk_word(room, e: Enemy, id: String) -> void:
	if not await wait(room, 1.6):      # the big word is over his head until then
		return
	await until(room, func(): return not is_instance_valid(e) or e.state not in ["hurt", "knockdown"], 3.0)
	if valid(room) and is_instance_valid(e) and not e.dead:
		room.call_out(e, str(Content.bubbles[id][0][1]), 2.4)

## The men run in pairs, and so the boxes go. One message speaks for them: while it stands, the next name is added to it.
func _tell_lost(box: String) -> void:
	var names: Array = []
	if is_instance_valid(_late) and _late.is_inside_tree():
		names = _late.get_meta("names")
		_late.get_parent().remove_child(_late)
		_late.queue_free()
	names.append(box_name(box))
	toast("box_lost" if names.size() == 1 else "boxes_lost", UIKit.DANGER, names[0] if names.size() == 1 else ", ".join(names.slice(0, -1)) + " and " + names[-1])
	_late = world.hud.toast_box.get_child(-1)
	_late.set_meta("names", names)

func _show_saved(_room) -> void:
	var names: Array = []
	for b in BOXES:
		if has("a4_box_" + b):
			names.append(box_name(b))
	if not names.is_empty():
		var row := ", ".join(names.slice(0, 3))
		if names.size() > 3:                       # six in one line would run into his health on the left
			row += ",\n" + ", ".join(names.slice(3))
		world.hud.set_timer(Act4Part.short("hud paper_saved", names.size()), row)

# ---------------------------------------------------------------- Quill arrives
## They come down the private stairs as soon as the last box is decided, and wait where the fight begins.
func _quill_comes(room) -> void:
	Audio.sfx("door", -3.0)
	for row in [["harrow", 0.0], ["quill", 0.7], ["stone", 1.4]]:
		_come(room, row[0], row[1])

func _come(room, id: String, late: float) -> void:
	if late > 0.0 and not await wait(room, late):
		return
	if room.find_npc(id) == null and room.boss_actors.is_empty() and not has("boss_quill"):
		person(room, id, STAIRS, {"facing": -1})
		await walk(room, id, PLACES[id], 84.0)

func _hang_jackets(room) -> void:
	if jackets == null or not is_instance_valid(jackets):
		jackets = RecordsThings.Jackets.new()
		jackets.position = Vector2(820, 225)
		room.world_node.add_child(jackets)

## Several people walk at the same time; when `secs` are over everybody is there.
func _all_walk(room, spots: Dictionary, speed: float, secs: float) -> bool:
	for id in spots:
		walk(room, id, spots[id], speed)
	await until(room, func(): return spots.keys().all(func(id):
		var f := figure(room, id)
		return f == null or f.position.distance_to(spots[id]) < 3.0), secs)
	if not valid(room):
		return false
	for id in spots:
		var f := figure(room, id)
		if f:
			f.position = spots[id]
	return true

func _pose_first(a: Actor, names: Array) -> void:
	for n in names:
		if a != null and a.has_pose(n):
			a.scripted_anim = n
			return

func quill_intro(room) -> void:
	open(room, 700.0)
	flag("quill_intro_seen")
	Audio.sfx("boss_intro")
	if snow != null and is_instance_valid(snow):
		snow.on = false
	for id in PLACES:
		if room.find_npc(id) == null:
			person(room, id, STAIRS, {"facing": -1})
	var spots := PLACES.duplicate()
	spots["nico"] = Vector2(600, 270)
	if not await _all_walk(room, spots, 125.0, 4.5):
		return
	var q := figure(room, "quill")
	for id in PLACES:
		face(figure(room, id), -1)
	face(room.player, 1)
	if not await wait(room, 0.4) or not await say(room, "quill_intro"):
		return
	if has("fell_paid"):
		var slip := RecordsThings.InHand.new()
		slip.setup(q, "slip")
		if not await say(room, "quill_intro_fell"):
			return
		if is_instance_valid(slip):
			slip.queue_free()
	_sfx(["clack", "block"], -2.0)           # his cane, once
	room.spawn_fx("dust", q.position + Vector2(-9, 0), 0.0)
	for id in ["harrow", "stone"]:
		_pose_first(figure(room, id), ["cower"])
	if not await wait(room, 0.5):
		return
	_hang_jackets(room)
	_sfx(["cloth", "grab"], -8.0)
	for id in PLACES:
		pose(figure(room, id), "")
		face(figure(room, id), -1)
	close(room)

# ---------------------------------------------------------------- Quill is beaten
func beaten_quill(room) -> void:
	GameState.defeat_boss("quill")
	GameState.give_key("pier_licence")
	Story._note("a4_licence")
	room.fired_events["a4_missing"] = true        # the call follows without a cut, not as an event
	save()
	var at: Vector2 = PLACES.quill
	for a in room.actors.duplicate():
		if a is Boss and a.boss_id == "quill":
			at = a.position
			room.remove_actor(a)
	var q := person(room, "quill", at, {"facing": 1})
	for id in ["harrow", "stone"]:
		if room.find_npc(id) == null:
			person(room, id, PLACES[id])
	for s in room.get_meta("shelves", []):
		s.settle(s.dir < 0)                       # the third one stands over his other shoe
	if jackets != null and is_instance_valid(jackets):
		jackets.queue_free()
	music()
	room.focus_camera(790.0)
	_all_walk(room, {"harrow": PLACES.harrow, "stone": PLACES.stone, "quill": SEAT}, 105.0, 3.0)
	_sfx(["cloth", "grab"], -6.0)                 # their jackets, on again
	if not await bubbles(room, "quill_down_twins"):
		return
	_sit(q)
	_mess(room)
	_sfx(["paper_slide", "fall"], -6.0)
	room.spawn_directional_debris("scrap_paper", q.position + Vector2(0, -20), 0, 6, false)
	# the drawer C, under the crank
	face(q, 1)
	room.focus_camera(830.0)
	if not await _all_walk(room, {"nico": Vector2(836, 250)}, 120.0, 3.5):
		return
	face(room.player, -1)
	_sfx(["lock_click", "door"], -6.0)
	room.vis.refresh_state(0.3)                   # the drawer C is open, and the two hooks beside it are empty
	room.act("nico", "pickup")
	if not await wait(room, 0.35):
		return
	var sheet := RecordsThings.InHand.new()
	sheet.setup(room.player, "licence")
	_sfx(["paper", "pickup"], -2.0)
	room.act("nico", "offer")
	if not await say(room, "quill_defeat_1"):
		return
	if is_instance_valid(sheet):
		sheet.queue_free()
	room.act("nico", "")
	stamps("LICENSED", 3.0)
	Audio.stop_music(1.2)                         # the room has no music again before the call is over
	if not await wait(room, 2.6):
		return
	# in the silence after it the telephone rings
	phone = _phone(room)
	face_all(room, 880.0)
	if not await _ring(room, 2):
		return
	_pose_first(q, ["reach", "talk"])             # he reaches for it; Nico is quicker
	walk(room, "stone", Vector2(744, 286), 62.0)  # and Stone makes room for the two
	if not await _all_walk(room, {"nico": Vector2(866, 246)}, 160.0, 1.5):
		return
	phone.rings = false
	phone.to = room.player
	_sfx(["phone_click", "pickup"], -4.0)
	room.act("nico", "phone")
	_sit(q)
	if not await wait(room, 1.0):
		return
	room.act("nico", "")
	if not await _all_walk(room, {"nico": Vector2(808, 264)}, 130.0, 1.5):
		return
	face(room.player, -1)
	face(q, 1)
	face(figure(room, "stone"), 1)
	room.act("nico", "offer")
	if not await say(room, "quill_defeat_2"):
		return
	for sh in room.get_meta("shelves", []):       # he looks up at the shelf over his other shoe
		if sh.dir < 0:
			sh.crank.shake_t = 16
	Audio.sfx("metal_clang", -12.0)
	room.act("nico", "phone")
	if not await wait(room, 0.7):
		return
	phone.to = null
	close(room)
	_sit(q)
	a4_missing(room)                              # beside the game: Nico has control again

func _sit(q: Actor) -> void:
	_pose_first(q, ["sit_floor", "slump", "sit", "cower"])

func _mess(room) -> void:
	var m := RecordsThings.Mess.new()
	m.position = SEAT
	m.z_index = -4
	room.world_node.add_child(m)

## The room between his defeat and the run to the telephone, for whoever comes back into it.
func _after_him(room) -> void:
	_mess(room)
	for s in room.get_meta("shelves", []):
		s.settle(s.dir < 0)
	if GameState.stage != "a4_tower":             # during the run tell.gd says who stands here
		return
	_sit(person(room, "quill", SEAT, {"facing": 1}))
	for id in AFTER:
		person(room, id, AFTER[id], {"facing": 1})

func face_all(room, x: float) -> void:
	for id in ["nico", "quill", "harrow", "stone"]:
		var f := figure(room, id)
		if f:
			face(f, 1 if x > f.position.x else -1)

func _phone(room) -> RecordsThings.Phone:
	if phone != null and is_instance_valid(phone):
		return phone
	var ph := RecordsThings.Phone.new()
	ph.position = Vector2(880, 228)
	room.world_node.add_child(ph)
	var desk := _prop(room, "desk_phone")
	if desk and SpriteLib.has_thing("desk_phone"):
		desk.visible = false                      # from here on the telephone draws the desk it stands on
	return ph

func _ring(room, times: int) -> bool:
	for i in times:
		phone.rings = true
		if Audio.has_sfx("phone_ring"):
			Audio.sfx("phone_ring", 0.0, 0.0)
		for k in 9:
			if not Audio.has_sfx("phone_ring") and k < 7:
				Audio.sfx("countdown_tick", -3.0, 0.0)
			var pr := _prop(room, "desk_phone")
			if pr:
				pr.shake_t = 5
			if not await wait(room, 0.08):
				return false
		phone.rings = false
		if not await wait(room, 0.6):
			return false
	return true

# ---------------------------------------------------------------- MISSING
## Price is on the line while the shredder pulls the telephone in by its cord. Nico may walk about; the stairs are open.
func a4_missing(room) -> void:
	var again: bool = phone == null or not is_instance_valid(phone)      # the game was closed after the fight
	flag("a4_line_dead")
	room.fired_events["a4_missing"] = true
	save()
	Audio.stop_music(0.8)
	phone = _phone(room)
	if again and not await _ring(room, 1):
		return
	var desk := _prop(room, "desk_phone")
	if desk:
		room.remove_prop(desk)
	phone.body = true
	phone.into = SHREDDER + Vector2(-10, -12)
	phone.position = Vector2(880, 240)
	Audio.sfx("fall", -8.0)
	_twins_collect(room)
	var machine := _prop(room, "shredder")
	var rows: Array = Content.bubbles.get("a4_missing", [])
	var spoken := rows.slice(0, 4)
	var total := 0.0
	for r in spoken:
		total += reading(str(r[1])) + 0.15
	var t := 0.0
	var due := 0.0
	var i := 0
	var words = null
	while t < total:
		await get_tree().physics_frame
		if not valid(room):
			return
		if RecordsThings.still(room):
			continue
		t += Actor.DT
		var u := t / total
		if machine:
			machine.shake_t = 2
		phone.position.x = 880.0 + 70.0 * (u + sin(u * TAU * 8.0) / (TAU * 8.0) * 0.85)      # little jerks
		if i < spoken.size() and t >= due:
			var text := str(spoken[i][1])
			if str(spoken[i][0]) == "price":
				room.call_from(phone.position + Vector2(0, -20), text, reading(text))
				words = room.bubbles.back()
			else:
				room.call_out(room.player, text, reading(text))
			due += reading(text) + 0.15
			i += 1
		if words != null and is_instance_valid(words):
			words.spot = phone.position + Vector2(0, -20)
		if room.player.position.x > 1008.0 and room.player.position.y < room.walk_top + 24.0:
			break                                 # up the private stairs: the call is over at once
	if words != null and is_instance_valid(words):
		words.queue_free()
	# a crunch, a last ring, chopped small; then one second of nothing but the lamp over PRIVATE
	_sfx(["shred", "crate_break"], -1.0)
	Audio.sfx("metal_clang", -9.0)
	room.spawn_directional_debris("bit_metal" if FX.has_v2("bit_metal") else "scrap_paper", SHREDDER + Vector2(-8, -20), 0, 7, false)
	phone.queue_free()
	phone = null
	_receiver(room)
	if room.vis:
		room.vis.show_state("line_dead")          # .. and the lamp over OH NO burns
	_sfx(["phone_ring", "countdown_tick"], -2.0, 0.0)
	if not await wait(room, 0.17):
		return
	Audio.stop_all_sfx()
	Audio.play_ambient("neon_buzz_loop")
	if not await wait(room, 1.0):
		return
	if rows.size() > 4 and room.player.control_enabled and not await bubble(room, "nico", str(rows[4][1])):
		return
	music("", 2.5)

## A dead receiver hangs out of the shredder from now on; the next time the room itself puts it there.
func _receiver(room) -> void:
	var machine := _prop(room, "shredder")
	if machine:
		machine.shake_t = 24
	var list: Array = room.data.get("props", [])
	for i in list.size():
		if list[i].type == "phone_receiver" and _prop(room, "phone_receiver") == null:
			var pr := Prop.new()
			room.world_node.add_child(pr)
			pr.setup(room, "phone_receiver", Vector2(float(list[i].x), float(list[i].y)), i, {})
			pr.modulate = room.vis.prop_light(pr) if room.vis.v2 else room.prop_tint()
			room.props.append(pr)

## "That was the hour." From now on they only pick up his papers.
func _twins_collect(room) -> void:
	for id in AFTER:
		_collect(room, id, 0.6 if id == "harrow" else 1.8)

func _collect(room, id: String, late: float) -> void:
	if not await wait(room, late) or room.find_npc(id) == null or not await walk(room, id, AFTER[id], 58.0):
		return
	var a := figure(room, id)
	face(a, 1)
	_pose_first(a, ["bend", "cower"])
	if await wait(room, 0.8):
		pose(a, "")
