extends Act4Part
## The side jobs of the pier: Harold, Same Time Tuesday, the wheel again. Called by act4.gd; the words are in
## tools/content/act4/text_*.py, the plan is docs/ACT_FOUR.md, how scenes are made is in README.md beside this file.
##
## harold1  five of his cards have blown away: each lies in a room of its own (CARDS)
## harold2  the Mail Room Manager and the ink ribbon, on the plaza
## harold3  Tess and Nico fetch Walter Moss out of the lift: her offer, the way there, the ride, the fight, the way home
## harold4  Walter plays his waltz: at the organ, or on the air
## tuesday  two things at the fair and a bench, as often as he likes
## and the wheel, which can be ridden again
##
## Kept in the quest's data, so a game that was closed goes on where it stopped:
##   harold1.cards (bits)   harold2.down (he fell, the ribbon lies there)   harold3.heard (the talk in the lift)
##   tuesday.met, tuesday.done (the things, in order)   stats.tuesdays (how many benches there have been: which talk is next)
##
## A scene here is run by date.gd (SKIP, pauses, gestures line by line) and the ride by lobby.gd; nothing of it is copied.

const Beside := preload("res://scripts/act4/beside.gd")
const Things := preload("res://scripts/act4/date_things.gd")
const Mine := preload("res://scripts/act4/jobs_pier_things.gd")
const OurSong := preload("res://scripts/act4/our_song.gd")

const NOT_NOW := "stage==a4_tell | stage==a4_date | stage==a4_sunrise"      # these evenings belong to other people
## Down, round, up, wet, soup: which card lies in a room, and where.
const CARDS := {"bw_under": [0, Vector2(540, 236)], "bw_carousel": [1, Vector2(980, 238)], "up_velvet": [2, Vector2(1290, 236)],
	"up_plaza": [3, Vector2(1350, 236)], "int_kitchen": [4, Vector2(590, 240)]}
const SLOT := Vector2(930, 262)              # in front of Harold
const TEE := Vector2(1560, 262)              # where the Manager practices
## Tess comes along: every street between her shop, the lift and the pier. Anywhere else she waits at the door.
const WAY := ["int_records", "oq_kettle", "oq_brickrow", "oq_chainlot", "iy_gate", "iy_spur", "iy_foundry", "nm_marquee", "up_velvet",
	"up_incline", "up_plaza", "int_kitchen", "up_lobby", "up_lift", "bw_steps", "bw_midway", "bw_carousel", "bw_wheel"]
const PIER := ["bw_steps", "bw_midway", "bw_carousel", "bw_wheel"]
const NO_FLOOR := 15.5                       # between two floors
const PIANIST := Vector2(290, 238)
const BENCH_END := Vector2(316, 238)
const ORGAN := Vector2(880, 236)
const DESK := Vector2(857, 232)              # the keys of the organ, left of whoever plays it
const ROSIES := Vector2(279, 258)            # Rosie's piano, and the stool in front of it
const AT_ROSIES := Vector2(302, 264)
const BOX := Vector2(760, 238)               # the ticket box of the carousel
const ARCH := Vector2(960, 238)
const NODS := [9, 17, 25, 33, 39]            # in these bars Walter wants the page turned
const SONG_ENDS := 94.0
const TALKS := 6
## The street, between the horses. Nobody rides.
const STREET := [["dot", 742, 250], ["hank", 716, 238], ["rosa", 690, 256], ["fong", 662, 240], ["gus", 634, 252], ["otis", 604, 238],
	["kiki", 768, 238], ["sal", 576, 254], ["eli", 548, 240], ["strand_ed", 516, 246], ["strand_barker", 484, 238], ["strand_juggler", 452, 252],
	["strand_tumbler", 422, 240], ["towna", 392, 250], ["townc", 364, 238]]

var _beside = null            # Tess walks with him in this room (beside.gd)
var _war := false             # there is a fight, and she has her bat out
var _along := false           # she came out of the last room with him
var _arch = null              # she stands under the arch
var _seated = null            # she sits on the bench and has kept a place free
var _heard := {}              # what she has said in this room already
var _card = null              # one of Harold's, and the spot that answers to ACTION
var _spot = null
var _ride_spot = null         # the ticket box
var _thinking := false        # Harold has a dime
var _homing := false

## The scene runner and the lift belong to other parts.
var run: Node:
	get: return Act4.parts.date
var lift: Node:
	get: return Act4.parts.lobby

# ---------------------------------------------------------------- rooms
func enter(room: Node) -> void:
	_beside = null
	_war = false
	_arch = null
	_seated = null
	_heard = {}
	_card = null
	_spot = null
	_ride_spot = null
	_thinking = false
	_homing = false
	var along := _along
	_along = false
	var id := str(room.room_id)
	if Quests.is_active("harold2") and Quests.step("harold2") == 0 and GameState.has_key("ink_ribbon"):
		Quests.set_step("harold2", 1)       # he had it in his hand when he ran out of the room
	_lay_card(room)
	if id == "bw_carousel":                   # nineteen years under a sheet; since he is back he sits at it all day
		_organ(room)
	if not has("act4_done"):
		return
	if id == "int_records" and has("walter_air"):
		_telephone(room)
		Mine.Keys.put(room, "walter_piano", ROSIES, true)
	if id == "bw_gondola":
		_climb_in(room)
	elif Quests.is_active("harold3"):
		if id == "up_lift":
			_ground_floor(room)
		if id in WAY:
			_join(room)
	elif Quests.is_active("tuesday") and id in PIER:
		_tuesday_here(room, along)

func leave(room: Node) -> void:
	_along = _beside != null and room != null and str(room.room_id) in PIER

func retry_up_lift() -> String:
	return "door:lobby" if Quests.is_active("harold3") else ""

## The numbers in the journal.
func count_harold1(step: int) -> String:
	if step != 0:
		return ""
	var bits := int(Chains._qdata("harold1").get("cards", 0))
	var left: Array = []
	for id in CARDS:                          # once he has some of them: where the others still are
		if bits != 0 and not (bits >> int(CARDS[id][0])) & 1:
			left.append(str(Content.room(id).get("name", id)))
	return " (%d/5)%s" % [_cards_found(), " Not yet: %s." % ", ".join(left) if not left.is_empty() else ""]

func count_tuesday(_step: int) -> String:
	return " (%d/2)" % _things_done().size()

## Nobody else needs him or her at this moment.
func _free(room) -> bool:
	return valid(room) and not Story.busy and not room.cutscene and not world.dialogue_active()

func _physics_process(_delta: float) -> void:
	var room: Node = world.room if world and is_instance_valid(world) else null
	if room == null or not valid(room) or not is_instance_valid(room.player) or room.player.dead:
		return
	var free := _free(room)
	var p: Player = room.player
	if free and _lies_here() and p.z < 2.0 and absf(p.position.x - _card.position.x) < 14.0 and absf(p.position.y - _card.position.y) < 10.0:
		_take_card(room)
		return
	if free and _arch != null and is_instance_valid(_arch) and absf(p.position.x - _arch.position.x) < 64.0:
		_meet(room)
	elif free and _seated != null and is_instance_valid(_seated) and absf(p.position.x - _bench_x()) < 34.0 and p.position.y < 276.0:
		_bench(room)
	elif _beside != null:
		_walks_along(room, free)

# ================================================================ Harold
func use_harold(room: Node, prop: Prop) -> void:
	if room.enemies_alive() > 0 or not room.active_waves.is_empty():
		toast("harold_fight", UIKit.CREAM)
	elif GameState.check(NOT_NOW):
		await _fortune(room, prop)
	elif Quests.is_active("harold1"):
		if Quests.step("harold1") > 0:
			await _five_back(room, prop)
		else:
			await _his_cards(room, prop, "harold1_wait")
	elif Quests.is_active("harold2"):
		if GameState.has_key("ink_ribbon"):
			await _fresh_ink(room, prop)
		else:
			await _his_cards(room, prop, "harold2_wait", true)
	elif Quests.available("harold1"):
		Quests.start("harold1")
		save()
		await _his_cards(room, prop, "harold1_offer")
	elif Quests.available("harold2"):
		Quests.start("harold2")
		save()
		await _his_cards(room, prop, "harold2_offer", true)
	else:
		await _fortune(room, prop)

## Nobody has a job for anybody: a dime, a while, a card. He may walk away from it.
func _fortune(room: Node, prop: Prop) -> void:
	if _thinking:
		return
	_thinking = true
	Audio.sfx("coin", -6.0)
	toast("a4_harold")
	if not await wait(room, 1.0):
		return
	var words := ""
	for row in Content.looks.get("harold", []):
		if GameState.check(str(row[0])):
			words = str(row[1])
			break
	var sheet := Things.Sheet.new()
	room.add_child(sheet)
	_card_comes(room, prop, sheet, false, words)
	if await wait(room, reading(words) + 1.4):
		sheet.queue_free()
		_thinking = false

func _to_the_case(room: Node, prop: Prop) -> bool:
	run._begin(room)
	open(room, prop.position.x, 1.15)
	return await walk(room, room.player, SLOT, 80.0)

## A conversation with somebody who talks in cards.
func _his_cards(room: Node, prop: Prop, id: String, empty: bool = false) -> void:
	if not await _to_the_case(room, prop):
		return
	var sheet := Things.Sheet.new()
	room.add_child(sheet)
	if id == "harold2_offer":             # nothing on it; nothing on the other side either
		var c := _card_comes(room, prop, sheet, true)
		if not await run.pause(room, 0.9):
			return
		for i in 2:
			c.turn()
			run._sound(["paper_slide", "ui_move"], -14.0)
			if not await run.pause(room, 0.55):
				return
	if await _card_by_card(room, prop, sheet, id, empty):
		_from_the_case(room, sheet)

func _card_by_card(room: Node, prop: Prop, sheet: CanvasLayer, id: String, empty: bool = false) -> bool:
	var on := {}
	var rows: Array = Content.lines(id)
	for i in rows.size():
		if str(rows[i][0]) != "nico":     # the narrator only speaks here when another card drops
			on[i] = _card_comes.bind(room, prop, sheet, empty)
	return await run.talk(room, id, {}, on)

func _from_the_case(room: Node, sheet: CanvasLayer) -> void:
	sheet.queue_free()
	save()
	run._over(room)

## A dime, a clack, a small purple card. His jaw opens and shuts once for every card, and never in time with it.
func _card_comes(room: Node, prop: Prop, sheet: CanvasLayer, empty: bool, words: String = "") -> Control:
	for old in sheet.get_children():
		old.away()
	Audio.sfx("coin", -12.0)
	run._sound(["clack", "ui_confirm"], -5.0)
	var c := Mine.Card.new()
	c.setup(words, empty)
	sheet.put(c)
	var v: Rect2 = run._view()
	c.come(Vector2(v.size.x * 0.5 + 12.0, v.position.y + v.size.y * 0.5), Vector2(v.size.x * 0.5 + 46.0, v.position.y + 58.0))      # under the messages (New side job) and the objective
	_jaw(room, prop)
	return c

func _jaw(room: Node, prop: Prop) -> void:
	if not await wait(room, 0.32) or not is_instance_valid(prop) or prop.has_meta("jaw"):
		return
	prop.set_meta("jaw", true)
	var tall: float = prop.spr.scale.y
	var tw := prop.create_tween()
	tw.tween_property(prop.spr, "scale:y", tall * 1.03, 0.07)
	tw.tween_property(prop.spr, "scale:y", tall, 0.10)
	await tw.finished
	if is_instance_valid(prop):
		prop.remove_meta("jaw")

# ---------------------------------------------------------------- harold1: five addresses
func _cards_found() -> int:
	var bits := int(Chains._qdata("harold1").get("cards", 0))
	var n := 0
	for i in 5:
		n += (bits >> i) & 1
	return n

func _lies_here() -> bool:
	return _card != null and is_instance_valid(_card) and not _card.is_queued_for_deletion()

func _lay_card(room: Node) -> void:
	var row: Array = CARDS.get(str(room.room_id), [])
	if row.is_empty() or not Quests.is_active("harold1") or Quests.step("harold1") > 0 or GameState.check(NOT_NOW):
		return
	if (int(Chains._qdata("harold1").get("cards", 0)) >> int(row[0])) & 1:
		return
	_card = Mine.Lost.new()
	_card.n = int(row[0])
	_card.position = row[1]
	room.world_node.add_child(_card)
	_spot = _answers(room, row[1], "harold_card")

## A place that answers to ACTION before anything else that stands there.
func _answers(room: Node, at: Vector2, talk: String, label: String = "") -> Prop:
	var s := Prop.new()
	room.world_node.add_child(s)
	s.setup(room, "look_spot", at, 900, {})
	s.talk = talk
	s.use_label = label
	room.props.push_front(s)
	return s

func use_harold_card(room: Node, _prop: Prop) -> void:
	await _take_card(room)

func _take_card(room: Node) -> void:
	if not _lies_here():
		return
	var n := int(CARDS[str(room.room_id)][0])
	var q := Chains._qdata("harold1")
	q["cards"] = int(q.get("cards", 0)) | (1 << n)
	if not GameState.has_key("fortune_card"):
		GameState.give_key("fortune_card")
	_card.queue_free()
	_card = null
	if is_instance_valid(_spot):
		room.remove_prop(_spot)
	_spot = null
	run._sound(["paper_slide", "pickup"], -4.0)
	if _cards_found() >= 5:
		Quests.set_step("harold1", 1)
	else:
		Quests.quest_changed.emit("harold1")
		world.hud.refresh_objective()
	save()
	var id := "harold1_card%d" % (n + 1)
	if room.enemies_alive() > 0:          # nobody waits while he reads
		world.toast(Story.format_text(str(Content.lines(id)[0][2])), UIKit.CREAM)
	else:
		await say(room, id)

func _five_back(room: Node, prop: Prop) -> void:
	GameState.take_key("fortune_card")
	Quests.complete("harold1")
	if not await _to_the_case(room, prop):
		return
	var p: Player = room.player
	pose(p, "offer")
	var wide: float = prop.spr.scale.x
	for i in 5:
		var c := Mine.Lost.new()
		c.given = true
		c.position = p.position + Vector2(9 * p.facing, 1)
		c.z_index = 3
		room.world_node.add_child(c)
		c.scale = Vector2(0.8, 0.8)
		c.position.y -= 26.0
		var tw := c.create_tween()
		tw.tween_property(c, "position", prop.position + Vector2(4, -20), 0.16)
		tw.tween_callback(c.queue_free)
		if not await run.pause(room, 0.18):
			return
		run._sound(["clack", "ui_confirm"], -4.0 - i)
		prop.spr.scale.x *= 1.008                 # he looks fuller
		if not await run.pause(room, 0.12):
			return
	pose(p, "")
	var sheet := Things.Sheet.new()
	room.add_child(sheet)
	if await _card_by_card(room, prop, sheet, "harold1_return"):
		if is_instance_valid(prop):
			prop.spr.scale.x = wide
		_from_the_case(room, sheet)

# ---------------------------------------------------------------- harold2: purple, not lilac
## The Mail Room Manager has the plaza to himself after hours and practices. In the week of the golfers he waits until they are done.
func harold2_desk(room: Node) -> void:
	var q := Chains._qdata("harold2")
	if q.get("down", false):
		room.spawn_key("ink_ribbon", TEE)       # it lies where he dropped it
		await _ribbon(room)
		return
	if GameState.stage == "a4_uptown" and not await until(room, func(): return room.waves_done.has("p3") and not room.active_waves.has("p3")):
		return
	var p: Player = room.player
	var there: bool = TEE.x > room.cam_left() - 20.0 and TEE.x < room.cam_right() + 20.0      # nobody appears out of the air
	var m := person(room, "mail_manager", TEE if not there else Vector2(room.cam_right() + 30.0, TEE.y), {"sprite": "desk_weapon", "facing": -1})
	m.home = TEE
	m.equip_weapon("golf_club")
	if there and not await walk(room, m, TEE, 80.0):
		return
	var swing := 0
	while _far(room, m) or not _free(room) or room.enemies_alive() > 0:
		if not await lift.tick(room):
			return
		swing += 1
		if swing % 170 == 0 and is_instance_valid(m):
			m.scripted_anim = "swing" if m.has_pose("swing") else ""
			run._sound(["golf_hit", "whiff"], -16.0)
		elif swing % 170 == 26 and is_instance_valid(m):
			m.scripted_anim = ""
	if not is_instance_valid(m):
		return
	m.scripted_anim = ""
	lift.turn_to(m, p)
	# he says his piece first; whoever cannot wait gets the club at once
	var said := {"over": false}
	_requisitioned(room, m, said)
	while not said.over and not (p.state in ["attack", "air_attack", "throw"] and not _far(room, m, 90.0)):
		if not await lift.tick(room):
			return
	m.held = ""                                 # he takes it with him
	lift.swap_in(room, "h2", [m])
	var at := TEE
	while not _ribbon_is_out(room):
		var he = _manager(room)
		if he != null:
			at = he.position
		if not await lift.tick(room):
			return
	Chains._qdata("harold2")["down"] = true
	save()
	voice(room, at + Vector2(0, -34), Story.format_text(str(Content.bubbles["harold2_down"][0][1])))
	await _ribbon(room)

func _far(room: Node, m, d: float = 170.0) -> bool:
	return not is_instance_valid(m) or absf(room.player.position.x - m.position.x) > d

func _requisitioned(room: Node, m: NPC, said: Dictionary) -> void:
	await bubbles(room, "harold2_fight", {"desk": m})
	said.over = true

func _manager(room: Node):
	for a in room.actors:
		if is_instance_valid(a) and a is Enemy and not a.dead and a.wave_id == "h2" and a.enemy_id == "desk_weapon":
			return a
	return null

func _ribbon_is_out(room: Node) -> bool:
	return GameState.has_key("ink_ribbon") or room.waves_done.has("h2") \
			or room.pickups.any(func(k): return is_instance_valid(k) and k.kind == "key" and k.key_id == "ink_ribbon")

func _ribbon(room: Node) -> void:
	if await until(room, func(): return GameState.has_key("ink_ribbon")) and Quests.step("harold2") == 0:
		Quests.set_step("harold2", 1)
		save()

func _fresh_ink(room: Node, prop: Prop) -> void:
	var roll := GameState.has_key("organ_roll")
	GameState.take_key("ink_ribbon")
	Quests.complete("harold2")
	if not await _to_the_case(room, prop):
		return
	# the little door in the plinth
	var p: Player = room.player
	if not await walk(room, p, Vector2(SLOT.x - 8.0, 246), 60.0):
		return
	face(p, 1)
	lift.pose_of(p, ["pickup", "offer"])
	run._sound(["door_creak", "creak"], -12.0)
	if not await run.pause(room, 0.5):
		return
	var r := Sprite2D.new()
	r.texture = SpriteLib.icon("ink_ribbon")
	r.scale = Vector2.ONE * 9.0 / float(maxi(r.texture.get_height(), 1))
	r.position = Vector2(prop.position.x - 2.0, 247)
	r.offset.y = -40.0
	room.world_node.add_child(r)
	var tw := r.create_tween()
	tw.tween_property(r, "position", prop.position + Vector2(0, 1), 0.3)
	tw.parallel().tween_property(r, "modulate:a", 0.0, 0.3)
	tw.tween_callback(r.queue_free)
	if not await run.pause(room, 0.45):
		return
	run._sound(["lock_click", "clack"], -6.0)
	pose(p, "")
	if not await walk(room, p, SLOT, 60.0):
		return
	# from tusk to tail
	run._sound(["organ_wheeze", "ride_motor"], -14.0)
	var x: float = prop.spr.position.x
	for i in 44:
		if not await run.one(room):
			return
		if is_instance_valid(prop):
			prop.spr.position.x = x + sin(i * 1.9) * 1.7 * (1.0 - i / 44.0)
		if i % 11 == 0:
			run._sound(["bottle_clink", "clack"], -18.0)
	if is_instance_valid(prop):
		prop.spr.position.x = x
	var sheet := Things.Sheet.new()
	room.add_child(sheet)
	if await _card_by_card(room, prop, sheet, "harold2_return") \
			and await _card_by_card(room, prop, sheet, "harold2_return_roll" if roll else "harold2_return_early"):
		_from_the_case(room, sheet)

# ================================================================ Tess comes along
## She is beside him: ahead of him when he comes in by the edge of the room, so that nobody has to push past.
func _join(room: Node, side: int = 0) -> void:
	var p: Player = room.player
	if side == 0:
		side = 1 if p.position.x < 120.0 else -1 if p.position.x > room.width - 120.0 else -p.facing
	var t: NPC = room.find_npc("tess")
	if t == null:
		t = person(room, "tess", room.clamp_ground(p.position + Vector2(Beside.GAP * side, Beside.DEPTH)), {"mode": "beside", "facing": p.facing, "talk": true})
	t.mode = "beside"
	t.rest_pose = ""
	t.scripted_anim = ""
	t.talkable = true
	t.visible = true
	_beside = Beside.new(room, t, side)
	_war = false

func _walks_along(room: Node, free: bool) -> void:
	var t = _beside.who
	if _beside.room != room or not is_instance_valid(t):
		_beside = null
		return
	var war: bool = room.enemies_alive() > 0 or not room.wave_queue.is_empty()
	# at Odette's lamps and at the van a job holds everything else up (Story.busy) while the Front Desk comes: that is a fight too
	if not free and (not war or room.cutscene or world.dialogue_active()):
		_beside.rest()
		return
	if war != _war:
		_war = war
		bat(room, war)                    # she brought it; one never knows with Greyline
		t.strikes = war
		t.talkable = not war
	if war:
		return
	if t.mode == "idle":                  # somebody has given her back
		t.mode = "beside"
	if t.mode == "beside":
		_beside.tick()
		_to_the_bench(room, t)

## Where she stands for a scene, and that she looks at something.
func _her(room: Node, at: Vector2 = Vector2.INF, facing: int = 0) -> NPC:
	var t: NPC = room.find_npc("tess")
	if t == null:
		t = person(room, "tess", at if at != Vector2.INF else room.clamp_ground(room.player.position + Vector2(-26 * room.player.facing, -6)))
	elif at != Vector2.INF:
		t.position = at
	t.vel = Vector2.ZERO
	t.rest_pose = ""
	t.scripted_anim = ""
	if facing != 0:
		t.facing = facing
	return t

func talk_tess(room: Node, npc: NPC) -> bool:
	if not has("act4_done"):
		return false
	if npc == _arch:
		_meet(room)
		return true
	if npc == _seated:
		await _bench(room)
		return true
	for q in ["harold3", "tuesday"]:
		if Quests.is_active(q) and not _heard.has(q):      # once in a room; then she has time for other things
			_heard[q] = true
			await say(room, q + "_wait")
			return true
	if room.room_id != "int_records":
		return false
	if Quests.available("harold3"):
		await _a_pianist(room, npc)
		return true
	if Quests.available("tuesday") and not Quests.is_active("harold3"):
		if int(GameState.stats.get("tuesdays", 0)) > 0 and not _heard.has("chat"):
			_heard["chat"] = true          # she has something else to say too
			return false
		Quests.start("tuesday")
		save()
		await say(room, "tuesday_offer")
		return true
	return false

# ================================================================ harold3: going down
func _a_pianist(room: Node, tess: NPC) -> void:
	Quests.start("harold3")
	save()
	run._begin(room)
	open(room)
	if not await run.talk(room, "harold3_offer"):
		return
	tess.mode = "idle"                       # out from behind the counter
	tess.rest_pose = ""
	var p: Player = room.player
	if not await walk(room, tess, Vector2(312, 250), 96.0) or not await walk(room, tess, room.clamp_ground(p.position + Vector2(-Beside.GAP, Beside.DEPTH)), 96.0):
		return
	run._over(room)
	_join(room, -1)

## Behind the two of them stands the Atrium; the lift has not moved yet.
func _ground_floor(room: Node) -> void:
	var up := Quests.step("harold3") > 0
	lift._ride.level = NO_FLOOR if up else 1.0
	lift._ride._fall()
	lift._door.open = 0.0
	lift._door._to = 0.0
	lift._door.light = Color(1.0, 0.86, 0.62)
	if up or Chains._qdata("harold3").get("heard", false):
		Audio.stop_music(0.05)               # he has stopped
	else:
		lift._way_out.open = 1.0
		lift._way_out._to = 1.0

func harold3_ride(room: Node) -> void:
	if lift._ride == null:
		return
	lock(room, "up_lift a4_lift")
	var q := Chains._qdata("harold3")
	var w: NPC = room.find_npc("walter")
	if w == null:
		w = person(room, "walter", PIANIST, {"facing": -1, "pose": "sit"})
	w.set_meta("page", true)                 # nobody lands in his music tonight: he has stopped (lobby.gd turns the page otherwise)
	if Quests.step("harold3") < 1:
		if not q.get("heard", false):
			q["heard"] = true
			if not await _hello(room, w):
				return
		if not await _between_two_floors(room):
			return
		Quests.set_step("harold3", 1)
		save()
	await _the_way_out(room, w)

## He stops at a distance; she goes on alone.
func _hello(room: Node, w: NPC) -> bool:
	var p: Player = room.player
	run._begin(room)
	open(room, 330.0, 1.15)
	var t := _her(room)
	walk(room, t, Vector2(330, 262), 58.0)
	if not await walk(room, p, Vector2(400, 285), 96.0):
		return false
	face(p, -1)
	lift._way_out.slide(0.0, 0.5)
	Audio.sfx("door", -4.0)
	if not await run.pause(room, 0.7):
		return false
	lift._ride.go(NO_FLOOR, 1500)
	room.impulse(Vector2(0, 1), 60.0)
	run._sound(["industrial_loop"], -30.0)
	if not await until(room, func(): return t.position.distance_to(Vector2(330, 262)) < 3.0, 6.0) and not valid(room):
		return false
	t.position = Vector2(330, 262)
	face(t, -1)
	if not await run.pause(room, 1.6):
		return false
	var stops := func():
		Audio.stop_music(0.05)               # in the middle of a bar
		lift.pose_of(w, ["sit"])
		w.facing = 1
	if not await run.talk(room, "harold3_lift", {}, {3: stops}):
		return false
	Audio.stop_music(0.05)
	w.facing = 1
	run._over(room)
	return valid(room)

## The bell, where there is no floor. Four men of the house step in, one after the other.
func _between_two_floors(room: Node) -> bool:
	_at_the_door(room)
	return await lift._floor(room, NO_FLOOR, "h3", false) >= 0

func _at_the_door(room: Node) -> void:
	if await until(room, func(): return lift._ajar, 30.0):
		lift.says(room, "harold3_fight", {"tess": _her_now(room)})

func _her_now(room: Node) -> NPC:
	return room.find_npc("tess") if valid(room) else null

## "Nobody ever asked me to get off."
func _the_way_out(room: Node, w: NPC) -> void:
	run._begin(room)
	open(room, 330.0, 1.15)
	bat(room, false)
	_war = false
	var p: Player = room.player
	var t := _her(room)
	w.facing = -1
	lift.pose_of(w, ["lid", "sit"])          # it is shut, and he has both hands on it
	var next: Array = Content.enemies.get("gangs", {}).get("desk", {}).get("next", [])
	if not next.is_empty():
		voice(room, Vector2(lift.FLOOR_DOOR, 158), str(next[0]))      # somewhere outside, going up
	lift._ride.go(1.0, 1800)
	walk(room, p, Vector2(400, 285), 90.0)
	if not await walk(room, t, BENCH_END + Vector2(4, 8), 90.0):
		return
	t.position = BENCH_END                   # the free end of his bench, and the other way round
	t.facing = 1
	pose(t, "sit")
	if not await until(room, func(): return p.position.distance_to(Vector2(400, 285)) < 3.0, 8.0) and not valid(room):
		return
	face(p, -1)
	if not await run.pause(room, 1.2):
		return
	var looks := func(a, dir: int): return func(): face(a, dir)
	if not await run.talk(room, "harold3_ask", {}, {1: looks.call(w, 1), 3: looks.call(w, 1), 4: looks.call(t, 1), 5: looks.call(w, -1),
			6: looks.call(t, -1), 7: looks.call(w, 1)}):
		return
	# his hat has hung there for nineteen years
	pose(t, "")
	w.rest_pose = ""
	if not await walk(room, w, Vector2(311, 232), 40.0):
		return
	face(w, 1)
	lift.pose_of(w, ["hat", "look_up", "offer"])
	if not await run.pause(room, 0.8):
		return
	run._sound(["cloth", "whoosh"], -12.0)
	room.spawn_fx("dust_step", w.position + Vector2(9, 1), 34.0)
	room.spawn_fx("dust_step", w.position + Vector2(13, 1), 30.0)
	if not await run.pause(room, 1.0):
		return
	var hall := await go("bw_carousel", "x:820", 0.9)
	if hall != null:
		await harold3_home(hall)

## The organ, silent, and somebody who has waited for it. (Also the way back in for whoever closed the game on the way.)
func harold3_home(room: Node) -> void:
	if _homing or not Quests.is_active("harold3"):
		return
	_homing = true
	run._begin(room)
	open(room, 860.0, 1.15)
	if not SceneFlow.is_black():
		await dark(true, 0.4)
		if not valid(room):
			return
	Audio.stop_music(0.2)
	Audio.play_ambient("surf_loop", 0.0, 0.5)
	_beside = null
	var p: Player = room.player
	var t := _her(room, Vector2(790, 280), 1)
	t.mode = "idle"
	t.home = t.position
	p.position = Vector2(820, 285)
	p.scripted_anim = ""
	face(p, 1)
	var w := person(room, "walter", ORGAN, {"facing": 1, "talk": true})
	w.home = ORGAN
	_organ(room, true)
	var b := person(room, "birdie", Vector2(930, 240), {"facing": -1, "talk": true})
	b.facing = -1
	lift.pose_of(b, ["arms_folded", "guard", "stand"])
	await dark(false, 0.8)
	if not valid(room) or not await run.pause(room, 1.1):
		return
	Quests.complete("harold3")
	if not await run.talk(room, "harold3_return", {}, {2: func(): b.scripted_anim = ""}):
		return
	b.scripted_anim = ""
	b.home = Vector2(1010, 238)
	_organ(room)
	music("", 1.5)
	run._over(room)
	_homing = false
	walk(room, b, b.home, 50.0)

# ================================================================ harold4: words and music
func talk_walter(room: Node, _npc: NPC) -> bool:
	if room.room_id != "bw_carousel":
		return false
	if Quests.is_active("harold4"):
		if not await say(room, "harold4_wait"):
			return true
	elif Quests.available("harold4"):
		var n := await ask(room, "harold4_offer", ["Here, at the organ. For the street.", "On the air, with Tess."])
		if not valid(room):
			return true
		flag("walter_organ", n != 1)
		flag("walter_air", n == 1)
		Quests.start("harold4")
		save()
	else:
		return false
	if has("walter_air"):
		await _on_the_air(room)
	else:
		await _for_the_street(room)
	return true

## Evening. The horses stand still, and the whole street stands between them.
func _for_the_street(room: Node) -> void:
	run._begin(room)
	open(room, 860.0, 1.1)
	await dark(true, 0.5)
	if not valid(room):
		return
	Audio.stop_music(0.3)
	run._spin(room, "ride", 0.0, 0.01)
	var p: Player = room.player
	var w := person(room, "walter", ORGAN, {"facing": -1})
	w.facing = -1
	_organ(room)
	lift.pose_of(w, ["play", "stand"])
	var t := _her(room, Vector2(840, 285), 1)
	t.talkable = false
	p.position = Vector2(905, 250)
	face(p, -1)
	var crowd: Array = []
	for row in STREET:
		if room.find_npc(row[0]) == null:
			var g := person(room, row[0], Vector2(row[1], row[2]), {"facing": 1, "pose": "stand"})
			crowd.append(g)
	await dark(false, 0.9)
	if not valid(room) or not await run.pause(room, 0.6) or not await run.talk(room, "harold4_organ_1"):
		return
	if not await _the_waltz(room, w, true):
		return
	if not await run.pause(room, 2.0):               # nothing at all, and then everybody at once
		return
	run._sound(["applause", "crowd_cheer"], -3.0)
	for g in crowd:
		if is_instance_valid(g):
			pose(g, "cheer")
	if not await run.pause(room, 2.6):
		return
	face(t, 1)
	w.facing = -1
	if not await run.talk(room, "harold4_organ_2", {0: {"tess": "shy"}}) or not await _for_small_notes(room, w):
		return
	await dark(true, 0.5)
	if not valid(room):
		return
	for g in crowd:                                   # home, and nobody rode
		if is_instance_valid(g):
			room.remove_npc(g)
	if Quests.is_active("tuesday") and Chains._qdata("tuesday").get("met", false):
		_join(room, 1)                                # it is still Tuesday
	else:
		gone(room, "tess")
	w.scripted_anim = ""
	run._spin(room, "ride", 60.0, 2.0)
	music("", 1.0)
	run._over(room)
	await dark(false, 0.6)

## Rosie's, at night, the red lamp on.
func _on_the_air(room: Node) -> void:
	run._begin(room)
	open(room)
	var shop := await go("int_records", "x:520", 0.7)
	if shop == null:
		return
	run._begin(shop)
	open(shop, 400.0, 1.1)
	Audio.stop_music(0.3)
	var p: Player = shop.player
	var t := _her_now(shop)
	if t == null:
		t = person(shop, "tess", Vector2(400, 254), {"facing": -1})
	t.position.x = 400.0
	t.facing = -1
	lift.pose_of(t, ["headphones", "lean_on"])
	var w := person(shop, "walter", AT_ROSIES, {"facing": -1, "pose": "sit"})
	var piano: Mine.Keys = Mine.Keys.put(shop, "walter_piano", ROSIES, false)
	p.position = Vector2(551, 238)
	face(p, -1)
	lift.pose_of(p, ["lean_wall", "stand"])
	var phone: Mine.Lines = _telephone(shop)
	await dark(false, 0.9)
	if not valid(shop) or not await run.pause(shop, 0.6) or not await run.talk(shop, "harold4_air_1"):
		return
	lift.pose_of(w, ["play", "sit"])
	var rings := func():
		phone.on = 6
		run._sound(["phone_ring"], -20.0)
	if not await _the_waltz(shop, w, false, rings):
		return
	pose(w, "sit")
	if not await run.pause(shop, 1.2):
		return
	var off := func():
		if t.scripted_anim == "headphones":
			t.scripted_anim = ""
			run._sound(["phone_click", "ui_move"], -16.0)
	if not await run.talk(shop, "harold4_air_2", {}, {1: off}):
		return
	off.call()
	w.rest_pose = ""
	pose(w, "")
	pose(p, "")
	piano.still = true
	run._sound(["wood_knock", "ui_move"], -14.0)
	if not await walk(shop, p, Vector2(470, 290), 90.0) or not await walk(shop, w, Vector2(436, 290), 90.0) or not await _for_small_notes(shop, w):
		return
	if is_instance_valid(phone):
		phone.on = 0                                   # nobody is holding any more; the telephone stays where it is
	t.position.x = 382.0
	t.rest_pose = "lean_on"
	t.scripted_anim = ""
	music("", 1.0)
	run._over(shop)
	if await walk(shop, w, Vector2(85, 316), 70.0):   # back to his organ
		Audio.sfx("door_bell", -8.0)
		gone(shop, "walter")

## The keys of the organ: under a sheet until Walter comes home. Since then he plays whenever nobody talks to him.
func _organ(room: Node, awake := false) -> void:
	var back := awake or Quests.state("harold3") == "done"
	Mine.Keys.put(room, "walter_console", DESK, not back)
	var w: NPC = room.find_npc("walter")
	if w != null and Quests.state("harold3") == "done":
		w.rest_pose = "play"
		w.facing = -1

## Six lines for the callers, on the counter between the till and the bell. It has stood there ever since that night.
func _telephone(shop: Node) -> Mine.Lines:
	for n in shop.world_node.get_children():
		if n is Mine.Lines:
			return n
	var phone := Mine.Lines.new()
	phone.position = Vector2(425, 237)
	phone.z_index = 2
	shop.world_node.add_child(phone)
	return phone

## WALK ME WEST from the first bar to the last, the words below it. `pages`: Nico turns them, when Walter nods; if he misses it
## Walter does it himself with his elbow and plays on. `last` is called at the last line. SKIP ends it like the last chord.
func _the_waltz(room: Node, w: NPC, pages: bool, last: Callable = Callable()) -> bool:
	var p: Player = room.player
	var song := OurSong.new()
	var rows: Array = Content.captions.get("a4_song", [])
	var skips: int = run._skips
	var glint = null
	var page = null
	var line := 0
	var hand := 0
	var nodded := false
	run._in_time = true
	run._live(room)
	p.set_calm({"speed": 0.0, "act": false, "keys": ["interact"] if pages else [], "drop": false, "pose": p.scripted_anim})
	if pages:
		glint = Mine.Glint.new()
		glint.position = Vector2(893, 238)
		room.world_node.add_child(glint)
		glint.position.y -= 34.0
		if SpriteLib.has_thing("waltz_page"):    # the book has a stand of its own, between the two of them; the corner of the leaf flashes
			page = Mine.Page.new()
			page.position = Vector2(897, 194)
			room.world_node.add_child(page)
			glint.position = page.position + Vector2(8, -6)
	song.begin(0.0, 0.2)
	while song.at < SONG_ENDS and run._skips == skips:
		if not await run.one(room):
			run._in_time = false
			return false
		var bar := song.tick()
		if line < rows.size() and song.at >= float(OurSong.LINES[line]):
			world.hud.caption("", Story.format_text(str(rows[line][1])), minf(float(rows[line][2]), 8.2))
			line += 1
		if last.is_valid() and song.at >= OurSong.LAST - 4.0:
			last.call()
			last = Callable()
		hand = maxi(hand - 1, 0)
		if hand == 0 and pages:
			p.calm["pose"] = ""
		w.lean = move_toward(w.lean, 0.0, 0.006)
		if not pages:
			continue
		if bar and song.bar in NODS:
			glint.left = 130
			nodded = true
			w.lean = 0.13 * w.facing
			if w.has_pose("nod"):
				room.act(w, "nod")
		if nodded and p.consume("interact"):
			nodded = false
			glint.left = 0
			hand = 26
			p.calm["pose"] = "offer" if p.has_pose("offer") else ""
			run._sound(["page_turn", "paper_slide"], -7.0)
			if is_instance_valid(page):
				page.turn()
		elif nodded and glint.left <= 0:
			nodded = false
			w.lean = -0.12 * w.facing
			run._sound(["page_turn", "paper_slide"], -14.0)
			if is_instance_valid(page):
				page.turn()
	run._in_time = false
	if last.is_valid():
		last.call()
	if is_instance_valid(glint):
		glint.queue_free()
	if is_instance_valid(page):
		page.queue_free()
	w.lean = 0.0
	world.hud.caption("", "", 0.0)
	Audio.stop_music(0.5)
	p.set_calm({})
	run._staged(room)
	return true

## A monocle on a string, out of his waistcoat.
func _for_small_notes(room: Node, w: NPC) -> bool:
	var p: Player = room.player
	face_each_other(w, p)
	lift.pose_of(w, ["offer", "stand"])
	var glass := Sprite2D.new()
	glass.texture = SpriteLib.icon("harold_monocle")
	glass.scale = Vector2.ONE * 9.0 / float(maxi(glass.texture.get_height(), 1))
	glass.position = Vector2(13 * w.facing, -28)
	w.visual.add_child(glass)
	Quests.complete("harold4")
	toast("harold4_got")
	if not await run.pause(room, 0.5) or not await run.talk(room, "harold4_done", {0: {"walter": "offer"}}):
		return false
	if is_instance_valid(glass):
		glass.queue_free()
	pose(w, "")
	if w.rest_pose == "play":
		w.facing = -1
	return true

# ================================================================ Same Time Tuesday
func _things_done() -> Array:
	var q := Chains._qdata("tuesday")
	return q.get("done", []) if Quests.is_active("tuesday") else []

## They are out together, and near enough to each other to do something.
func _out_together(room: Node) -> bool:
	return Quests.is_active("tuesday") and _beside != null and is_instance_valid(_beside.who) and not _war \
			and _beside.who.position.distance_to(room.player.position) < 260.0

func _tuesday_here(room: Node, along: bool) -> void:
	var id := str(room.room_id)
	var met: bool = Chains._qdata("tuesday").get("met", false)
	if id == "bw_steps" and not along:
		_arch = person(room, "tess", ARCH, {"talk": true, "facing": 1 if room.player.position.x > ARCH.x else -1})
	elif met:
		_join(room)
		if id == "bw_carousel" and not "ride" in _things_done():
			_ride_spot = _answers(room, BOX, "tuesday_ride", str(Content.room(id).get("name", "")))

func _meet(room: Node) -> void:
	var t = _arch
	_arch = null
	var q := Chains._qdata("tuesday")
	var first: bool = not q.get("met", false)
	q["met"] = true
	_join(room, 1 if t.position.x > room.player.position.x else -1)
	if first:
		save()
		bubbles(room, "tuesday_arch", {"tess": t})

## One of the two things. The same one twice does not count: she keeps the books.
func _that_is(room: Node, what: String) -> void:
	var q := Chains._qdata("tuesday")
	var done: Array = _things_done()
	if not Quests.is_active("tuesday") or what in done or done.size() >= 2:
		return
	done.append(what)
	q["done"] = done
	Quests.quest_changed.emit("tuesday")
	world.hud.refresh_objective()
	if not await until(room, func(): return _free(room) and _beside != null):
		return
	save()
	await bubbles(room, "tuesday_one" if done.size() == 1 else "tuesday_two", {"tess": _beside.who if _beside else null})

## Turning away from a counter without having played is not a thing. (Three misses at the tower and Birdie's finger are one.)
func stall_over(room: Node, stall: Act4Stall) -> void:
	if _out_together(room) and str(stall.id) in ["striker", "ducks", "bottles"] and (stall.hits + stall.misses > 0 or stall.why in ["won", "lever"]):
		_that_is(room, str(stall.id))

## Milk Bottle Alley once more: she swings, he throws. Cousin Gabby has only this one act.
func talk_strand_barker(room: Node, npc: NPC) -> bool:
	if not _out_together(room):
		return false
	var alley: Node = Act4.parts.stalls
	var p: Player = room.player
	var t: NPC = _beside.who
	p.set_calm({})
	p.drop_weapon()
	open(room, 440.0, 1.12)
	var note := Act4Stall.borrow(t)
	if not await alley._places(room, [[t, Vector2(420, 256)], [p, Vector2(clampf(p.position.x, 472.0, 504.0), 268.0)]]):
		return true
	t.equip_weapon("bat")
	face(t, -1)
	face(p, -1)
	face(npc, 1)
	if not await say(room, "a4_strikes_ask"):
		return true
	alley.racks = alley.LANES.map(func(y): return alley.Things.Rack.put(room, Vector2(alley.RACK_X, y), int(num("stalls", "refill", 90.0))))
	await alley._pitch(room, npc, t)
	if not valid(room):
		return true
	for r in alley.racks:
		r.fold()
	alley.racks = []
	Act4Stall.give_back(note)
	close(room)
	return true

func use_lemon(room: Node, prop: Prop) -> void:
	await _treat(room, prop, "lemon")

func use_waffles(room: Node, prop: Prop) -> void:
	await _treat(room, prop, "waffles")

func _treat(room: Node, prop: Prop, what: String) -> void:
	if not _out_together(room):
		await Act4.look(room, what)
		return
	var p: Player = room.player
	var t: NPC = _beside.who
	var x := clampf(prop.position.x, 60.0, room.width - 60.0)
	run._begin(room)
	open(room, x, 1.2)
	walk(room, t, Vector2(x + 20.0, 242), 90.0)
	if not await walk(room, p, Vector2(x - 20.0, 244), 90.0) or not await run.pause(room, 0.3):
		return
	Audio.sfx("coin", -4.0)
	face_each_other(p, t)
	var hands: Array = []
	for a in [p, t]:
		pose(a, "offer")
		var ice := Mine.Treat.new()
		ice.what = what
		ice.position = Vector2(12, -30)          # in the hand of that pose
		a.visual.add_child(ice)
		hands.append(ice)
	for bite in 4:
		if not await run.pause(room, 0.75):
			return
		run._sound(["eat"], -14.0)
		for h in hands:
			h.left = 0.72 - bite * 0.22
	if not await run.pause(room, 0.5):
		return
	for h in hands:
		if is_instance_valid(h):
			h.queue_free()
	for a in [p, t]:
		pose(a, "")
	run._over(room)
	_that_is(room, what)

## The booth on other evenings has something to look at; on a Tuesday it has four flashes.
func use_booth(room: Node, prop: Prop) -> void:
	if not _out_together(room):
		await run.use_booth(room, prop)
		return
	var at: Vector2 = run.BOOTH
	var p: Player = room.player
	var t: NPC = _beside.who
	run._begin(room)
	open(room, at.x, 1.1)
	room.focus_camera(at.x, 1.1, 215.0)
	walk(room, t, Vector2(at.x + 6.0, 230), 90.0)
	if not await walk(room, p, Vector2(at.x - 8.0, 232), 90.0) or not await run.pause(room, 0.2):
		return
	Audio.sfx("coin", -6.0)
	var c := Things.Curtain.new()
	c.position = at + Vector2(0, 1)
	room.world_node.add_child(c)
	c.setup(p, t)
	c.stand(-8.0, 1, 6.0, -1)
	p.visible = false
	t.visible = false
	run._sound(["paper_slide", "whoosh"], -10.0)
	if not await run.pause(room, 0.9):
		return
	var photo := ""
	for i in 4:
		c.push[i % 2] = 1.0
		c.stand(-8.0 + 3.0 * (i % 2), 1, 6.0, -1 if i % 2 else 1)
		if not await run.pause(room, 0.8):
			return
		c.flash = 1.0
		world.hud.screen_flash(0.28)
		run._sound(["camera_flash", "ui_confirm"], -6.0)
		photo += "lpkj"[randi() % 4] if i != 2 else "l"
	if not await run.pause(room, 0.6):
		return
	c.want = 0.0
	p.position = Vector2(at.x - 12.0, 240)
	t.position = Vector2(at.x + 8.0, 244)
	p.visible = true
	t.visible = true
	face_each_other(p, t)
	pose(t, "offer")
	run._sound(["paper_slide", "whoosh"], -8.0)
	var sheet := Things.Sheet.new()
	room.add_child(sheet)
	var s: Control = Things.strip(photo)
	sheet.put(s)
	var v: Rect2 = run._view()
	s.scale = Vector2.ONE * minf((v.size.y - 12.0) / s.size.y, 1.0)
	s.position = Vector2(v.size.x * 0.5 + 80.0, v.position.y + 6.0)
	if not await run.pause(room, 2.6):
		return
	sheet.queue_free()
	c.queue_free()
	pose(t, "")
	run._over(room)
	_that_is(room, "booth")

## One turn on the carousel. Nobody has drawn them on a horse: they step on, and the ride goes round.
func use_tuesday_ride(room: Node, _prop: Prop) -> void:
	if not _out_together(room):
		return
	var p: Player = room.player
	var t: NPC = _beside.who
	run._begin(room)
	open(room, 600.0, 1.05)
	Audio.sfx("coin", -5.0)
	walk(room, t, Vector2(606, 226), 110.0)
	if not await walk(room, p, Vector2(584, 228), 110.0):
		return
	room.focus_camera(560.0, 1.1, 200.0)
	run._spin(room, "ride", 60.0, 2.5)
	run._sound(["ride_motor"], -10.0)
	var tw: Tween = run._glide().set_parallel(true)
	for a in [p, t]:
		tw.tween_property(a, "modulate:a", 0.0, 0.45)
	var fair: bool = await run.pause(room, 9.0)
	run._settle()
	if not fair:
		return
	p.position = Vector2(536, 236)
	t.position = Vector2(560, 230)
	for a in [p, t]:
		a.modulate.a = 1.0
		a.facing = 1
	run._over(room)
	if is_instance_valid(_ride_spot):
		room.remove_prop(_ride_spot)
	_ride_spot = null
	_that_is(room, "ride")

# ---------------------------------------------------------------- the bench
## At the end of the pier; from the wheel it is the one in the middle.
func _bench_x() -> float:
	return 1020.0 if _things_done().size() > 1 and str(_things_done()[1]) == "wheel" else 300.0

## Two things done: at Wheel Pier she goes ahead and sits down.
func _to_the_bench(room: Node, t: NPC) -> void:
	if room.room_id != "bw_wheel" or _things_done().size() < 2:
		return
	var seat := Vector2(_bench_x() + 14.0, 238.0)
	_beside.wait_at = seat
	if t.position.distance_to(seat) < 6.0:
		t.position = Vector2(seat.x, 232.0)
		t.vel = Vector2.ZERO
		t.mode = "idle"
		t.home = t.position
		t.scripted_anim = ""
		t.rest_pose = "sit"
		t.facing = -1
		_beside = null
		_seated = t

func _bench(room: Node) -> void:
	var p: Player = room.player
	var t: NPC = _seated
	_seated = null
	var x := _bench_x()
	var before := int(GameState.stats.get("tuesdays", 0))
	var n := before % TALKS + 1
	var wide := 5.0 if n == TALKS else 0.0
	run._begin(room)
	open(room, x, 1.2)
	Audio.duck_music(true)
	Audio.play_ambient("surf_loop", 2.0, 1.0)
	if not await walk(room, p, Vector2(x - 12.0 - wide, 240), 70.0):
		Audio.duck_music(false)
		return
	p.position = Vector2(x - 12.0 - wide, 232)
	t.position = Vector2(x + 14.0 + wide, 232)
	face(p, -1)                                       # the sea
	face(t, -1)
	pose(p, "sit")
	pose(t, "sit")
	var wes = null
	if wide > 0.0:
		wes = Things.walrus(18.0)
		wes.position = Vector2(x + 1.0, 233)
		room.world_node.add_child(wes)
		if wes.texture:
			wes.offset.y = -wes.texture.get_height() * 0.5 - 12.0 / wes.scale.y
	# she looks at the water and he looks at her, or the other way round
	var on := {}
	var rows: Array = Content.lines("tuesday_%d" % n)
	for i in rows.size():
		var hers := str(rows[i][0]) == "tess"
		on[i] = func():
			face(p, -1 if hers and i % 4 < 2 else 1)
			face(t, -1)
	var ok: bool = await run.pause(room, 1.0) and await run.talk(room, "tuesday_%d" % n, {}, on) and await run.pause(room, 2.0)
	Audio.duck_music(false)
	if not ok:
		return
	if is_instance_valid(wes):
		wes.position.x = x + 34.0
	p.position.x = x - 8.0
	t.position.x = x + 6.0
	if room.pair_start("nico", "tess", "shoulder", Vector2(x, 232)) == null:
		face(p, 1)
		t.lean = -0.13
	if not await run.pause(room, 3.0):
		return
	GameState.stats["tuesdays"] = before + 1
	room.pair_end(true)
	t.lean = 0.0
	pose(p, "")
	pose(t, "")
	p.position = Vector2(x - 14.0, 242)
	t.position = Vector2(x + 14.0, 232)
	t.facing = -1
	run._over(room)
	Quests.complete("tuesday")

# ================================================================ the wheel again
## Nico on the left half of the bench, whether the other half is taken or not. Already so when the picture comes up.
func _climb_in(room: Node) -> void:
	var p: Player = room.player
	p.position = run.ON_BENCH[0]
	p.vel = Vector2.ZERO
	p.facing = -1
	pose(p, "sit")
	if Quests.is_active("harold3") or (Quests.is_active("tuesday") and Chains._qdata("tuesday").get("met", false)):
		pose(person(room, "tess", run.ON_BENCH[1], {"facing": 1}), "sit")
	room.focus_camera(480.0, 1.0, 180.0)

## Twenty seconds: up, a look, down. PUNCH, KICK or ACTION ends it sooner.
func wheel_again(room: Node) -> void:
	var p: Player = room.player
	var t: NPC = room.find_npc("tess")
	run._begin(room)
	open(room, 480.0, 1.0)
	room.focus_camera(480.0, 1.0, 180.0)
	run._live(room)
	p.set_calm({"speed": 0.0, "pose": "sit" if p.has_pose("sit") else "", "act": false, "keys": ["punch", "kick", "interact"], "drop": false})
	run._cabin = true
	run._rock(room)
	run._sound(["cabin_creak"], -14.0)
	room.vis.rise(["city"], 60.0, 9.0)
	for i in 1200:
		if not await run.one(room):
			run._cabin = false
			return
		if run._skips > 0 or p.consume("punch") or p.consume("kick") or p.consume("interact"):
			break
		match i:
			90:
				Audio.stop_music(7.0)
			300:
				if Audio.has_sfx("wind_loop"):
					Audio.play_ambient("wind_loop", -4.0, 2.0)
			570:
				_from_up_here(room, p, t)
			800:
				room.vis.rise(["city"], -60.0, 7.0)
				music("", 6.0)
	run._cabin = false
	p.set_calm({})
	var pier := await go("bw_wheel", "door:gondola", 0.5)
	if pier == null:
		return
	_that_is(pier, "wheel")
	await dark(false, 0.5)

## The red lamp on Rosie's roof.
func _from_up_here(room: Node, p: Player, t: NPC) -> void:
	face(p, 1)
	if t == null:
		toast("wheel_again_alone")
		return
	face(t, -1)
	if await wait(room, 0.5):
		face(t, 1)
		bubbles(room, "wheel_again", {"tess": t})
