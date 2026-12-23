extends Act4Part
## The Crown, the run to the telephone, the door frame at Rosie's. Called by act4.gd; the words are in
## tools/content/act4/text_uptown.py, the plan is docs/ACT_FOUR.md, how scenes are made is in README.md beside this file.
##
##   a4_crown       Georgina Crane at the sofa; Nico walks after her along the glass; the offer beside the golden horse
##   (the run)      stage a4_tell without a4_told: the clock, the staff who point the way, the telephone that rings
##   a4_phone       he tells Tess from the staff kitchen            a4_tell_here   or face to face, wherever she stands
##   a4_frame       the pencil marks on the door frame at Rosie's, and the night and the day after it
##
## a4_crown_seen is set at the horse, stage a4_tell when he has turned round, a4_told at the first ring he answers,
## a4_frame_seen and stage a4_fair at the door frame, a4_tonight_seen in the dark after it. GameState.stats.a4_told is the time of the run in seconds.

const Over := preload("res://scripts/act4/date_things.gd")      # its Sheet and its Title lie on the black

const SOFA := Vector2(400, 236)
const HORSE := Vector2(744, 238)       # she stands here with a hand on the neck of No. 12
const HALF_WAY := 630.0                # the second half of the talk: he has all but reached her (the campaign bot stops at 632)
const FRAME := Vector2(590, 240)       # where Tess stands in the shop, beside the back door
const CHAIR := Vector2(500, 222)       # in the painted armchair at the back of the shop
## In the picture of the room: G., 1933 to 39, on that door's left post, T., 1969 to 79, on its right one. Who stands on the floor in
## front of a post is a step beyond where the player can walk.
const POST_G := Vector2(560, 175)      # the lowest mark
const POST_T := Vector2(616, 152)      # the topmost mark
const WALL_FOOT := 201.0
const HERS := Vector2(616, 168)        # the middle of her marks, and of the old ones, which end lower down
const HIS := Vector2(560, 168)
const DOOR := 1240.0                   # DELIVERIES, on the plaza
const LINE := 560.0                    # the telephone in the staff kitchen

## Who stands about during the run: npc id, sprite, x, y, facing, what he holds, how he waits. Whoever waits in no special way turns
## to look at him; the twins do not ("idle").
const STAFF := {
	"up_crown": [["georgina", "georgina", 744, 238, -1, "", "lean_on"]],
	"up_archive": [["harrow", "twins", 688, 250, -1, "", "idle"], ["stone", "twins", 716, 243, -1, "", "idle"]],
	"up_lobby": [["doorman", "desk_brawler", 1080, 244, -1, "", ""], ["tuck", "tuck", 860, 234, -1, "", "sit"]],
	"up_plaza": [["caddy", "desk_weapon", 1740, 262, -1, "golf_club", ""], ["umbrella_man", "desk_blocker", 1400, 256, -1, "umbrella", ""],
		["carman", "desk_brawler", 780, 242, 1, "", ""]]}
## What they say when he comes near, each only once: BUBBLES id, x, how near, who speaks.
const CUES := {
	"up_crown": [["run_crown", 440, 180, {"georgina": "georgina"}]],
	"up_archive": [["run_archive", 710, 290, {"harrow": "harrow", "stone": "stone"}]],
	"up_lobby": [["run_lobby_1", 1080, 120, {"desk": "doorman"}], ["run_lobby_2", 860, 200, {"tuck": "tuck"}]],
	"up_plaza": [["run_plaza_1", 1740, 170, {"desk": "caddy"}], ["run_plaza_2", 1400, 170, {"desk": "umbrella_man"}],
		["run_wrong_way", 780, 120, {"desk": "carman"}]]}

var said: Dictionary = {}              # lines of the run that have been heard
var _ring_t := 0
var _door_glow: Sprite2D = null        # the light behind DELIVERIES, a little brighter with every ring
var _glows: Array = []                 # torch and lamp in the dark shop
var _telling := false
var _cut := ""                         # a conversation the player has skipped: what is left of it is skipped with it

# ---------------------------------------------------------------- where everybody is when a room loads
func enter(room: Node) -> void:
	_door_glow = null
	_glows.clear()
	_telling = false
	_ring_t = 30
	if room.room_id == "up_crown":
		Audio._ambient.volume_db = -22.0      # the traffic is a long way down
	if GameState.stage == "a4_tower":
		if has("a4_crown_seen"):       # the game was closed during her last words: he is on his way
			_begin_run()
		elif room.room_id == "up_crown":
			_on_the_sofa(room)
	if GameState.stage != "a4_tell":
		said.clear()
		return
	if not has("a4_told"):
		# out of the door and into the open: what stands along the wall must not stop a man who only holds "left"
		room.player.position.y = maxf(room.player.position.y, room.walk_top + 50.0)
		_staff(room)
		if room.room_id == "up_plaza":
			_light_the_door(room)
		elif room.room_id != "int_records":      # there the room's own event does it
			a4_tell_here(room)
	elif room.room_id == "int_records":
		_dim(room, 0.05)
		_at_the_frame(room)

func leave(_room: Node) -> void:
	_door_glow = null
	_glows.clear()

# ---------------------------------------------------------------- the clock
func told() -> float:
	return float(GameState.stats.get("a4_told", 0.0))

func _running() -> bool:
	return GameState.stage == "a4_tell" and not has("a4_told")

## One step per physics tick of play. It stands still in menus (the tree is paused), in scenes and boxes, and while a room loads.
func _physics_process(_dt: float) -> void:
	if not _running() or not is_instance_valid(Story.world):
		return
	var r = world.room
	if not valid(r) or r.player == null:
		return
	var t := "%s %d:%02d" % [short("hud tell_clock"), int(told()) / 60, int(told()) % 60]
	if world.hud.timer_label.text != t:          # also after every room load, which wipes it
		world.hud.set_timer(t, short("hud tell_way") if r.room_id != "int_kitchen" else "")      # there he hears it ring
	if r.cutscene or world.transitioning or world.is_sim_paused() or world.dialogue_active() or SceneFlow.is_black():
		return
	GameState.stats["a4_told"] = told() + 1.0 / 60.0
	_listen(r)
	_ring(r)

func _begin_run() -> void:
	GameState.stats["a4_told"] = 0.0
	said.clear()
	stage("a4_tell")

func _clock_off() -> void:
	if world:
		world.hud.set_timer("")

# ---------------------------------------------------------------- the Crown
func _on_the_sofa(room) -> NPC:
	var g := person(room, "georgina", SOFA, {"facing": 1})
	room.act(g, "sit", 1)
	return g

func a4_crown(room) -> void:
	var fell := "none"
	for how in ["arrested", "exposed", "paid"]:
		if has("fell_" + how):
			fell = how
			break
	var p: Player = room.player
	var g := _on_the_sofa(room)
	Courier.call_off()
	room.lock_exits(true, short("lock up_crown a4_crown"))
	open(room, 360.0)
	if not await walk(room, p, Vector2(300, 270), 70.0):
		return
	face(p, 1)
	if not await wait(room, 0.8):
		return
	face(g, -1)                        # she has been looking at the city until she says his name
	if not await boxes(room, "a4_crown_sofa", 0, 1):
		return
	room.act(p, "shy", 1)              # the sofa, then his jeans. He stays standing
	if not await beat(room, "a4_crown_sofa", 0.9):
		return
	room.act(p, "", 1)
	if not await boxes(room, "a4_crown_sofa", 1):
		return
	if g.has_pose("sit_offer"):        # her hand, without the glove. He does not take it
		room.act(g, "sit_offer", -1)
	if not await wait(room, 0.5) or not await say(room, "a4_crown_1"):
		return
	room.act(g, "sit", -1)
	face(g, 1)                         # she turns one of the roses the right way round
	if not await wait(room, 0.8):
		return
	face(g, -1)
	if not await say(room, "a4_crown_fell_" + fell) or not await say(room, "a4_crown_2"):
		return
	# she walks along the glass, he after her by himself; closed here, it begins again at the sofa
	close(room)
	room.act_end()
	p.set_calm({"speed": 54.0, "pose": "stroll", "drop": false})
	var there := [false]
	_lead(room, g, there)
	if not await until(room, func(): return p.position.x >= HALF_WAY):
		return
	p.set_calm({})
	flag("a4_crown_seen")
	open(room, 690.0, 1.2)
	if not await walk(room, p, Vector2(650, 262), 60.0):
		return
	face(p, 1)
	await until(room, func(): return there[0], 8.0)
	if not valid(room):
		return
	g.position = HORSE
	room.act(g, "lean_on", -1)
	if not await wait(room, 0.4) or not await boxes(room, "a4_crown_3", 0, 6):
		return
	if not await beat(room, "a4_crown_3", 2.0):      # "The wording was mine." The red lamp on the roof edge: on, off, on
		return
	if not await boxes(room, "a4_crown_3", 6, 8):
		return
	face(p, -1)                        # "Time me.": he is already turning round
	if not await boxes(room, "a4_crown_3", 8):
		return
	unlock(room)
	close(room)
	room.act(g, "lean_on", -1)         # she does not look after him, she looks at the gap
	_begin_run()
	music()

func _lead(room, g: NPC, there: Array) -> void:
	await walk(room, g, HORSE, 60.0)
	there[0] = true
	if valid(room):
		face(g, -1)

## The boxes a to b (not included) of a conversation, for a scene that does something in the middle of it. SKIP ends all of it.
func boxes(room, id: String, a: int, b: int = 99) -> bool:
	if a == 0:
		_cut = ""
	if valid(room) and _cut != id:
		var part: Array = Content.lines(id).slice(a, b)
		await world.say_lines(part)
		if valid(room) and world.dialogue.idx < part.size():
			_cut = id
	return valid(room)

## A silence in the middle of it, for somebody who has not skipped it.
func beat(room, id: String, secs: float) -> bool:
	return valid(room) and (_cut == id or await wait(room, secs))

# ---------------------------------------------------------------- the run
func _staff(room) -> void:
	for s in STAFF.get(room.room_id, []):
		var n := person(room, str(s[0]), Vector2(float(s[2]), float(s[3])), {"sprite": s[1], "facing": int(s[4])})
		n.rest_pose = str(s[6])
		if str(s[5]) != "":
			n.equip_weapon(str(s[5]))
	if room.room_id == "up_archive":
		_swing(room)
		_collect(room, room.find_npc("harrow"), 0.2)
		_collect(room, room.find_npc("stone"), 1.1)

func _listen(room) -> void:
	for c in CUES.get(room.room_id, []):
		if not said.has(c[0]) and absf(room.player.position.x - float(c[1])) < float(c[2]):
			said[c[0]] = true
			if c[0] == "run_plaza_2":
				_umbrella(room, room.find_npc("umbrella_man"), c)
				continue
			bubbles(room, str(c[0]), c[3])
			if c[0] == "run_plaza_1":
				_cap(room, room.find_npc("caddy"))

## The twins pick Quill's papers off the floor, one after the other, and do not look up.
func _collect(room, who: NPC, first: float) -> void:
	await wait(room, first)
	while valid(room) and is_instance_valid(who) and _running():
		who.scripted_anim = "pickup"
		if not await wait(room, 0.7) or not is_instance_valid(who):
			return
		who.scripted_anim = ""
		await wait(room, 1.2)

## The caddy lifts his cap.
func _cap(room, man: NPC) -> void:
	if man == null or not man.has_pose("wave"):
		return
	room.act(man, "wave")
	if await wait(room, 1.3) and is_instance_valid(man):
		room.act(man, "")

## He comes to meet Nico, holds his umbrella over him for three steps, shuts it and says his line.
func _umbrella(room, man: NPC, cue: Array) -> void:
	if man == null:
		return
	var open_one := Canopy.new()
	man.add_child(open_one)
	man.move_child(open_one, 0)       # his glove closes round the handle
	man.held = ""
	man.weapon_spr.visible = false
	man.scripted_anim = "shelter" if man.has_pose("shelter") else "walk"      # one arm up, and no second umbrella in the other hand
	var steps := 0
	for i in 90:
		if not valid(room) or not is_instance_valid(man):
			return
		var p: Player = room.player
		var beside: Vector2 = room.clamp_ground(p.position + Vector2(-25 * p.facing, -4))
		if not room.cutscene:
			man.position = man.position.move_toward(beside, 3.4)
			man.facing = p.facing if steps > 0 else (1 if beside.x > man.position.x else -1)
		open_one.scale.x = man.facing
		steps += 1 if steps > 0 or man.position.distance_to(beside) < 6.0 else 0
		if steps > 36:
			break
		await get_tree().physics_frame
	open_one.queue_free()
	man.equip_weapon("umbrella")
	man.scripted_anim = ""
	man.facing = -1
	bubbles(room, str(cue[0]), cue[3])

## The telephone in the staff kitchen: louder the nearer he comes. Without sound the light behind the door and the telephone show it.
func _ring(room) -> void:
	var at := DOOR if room.room_id == "up_plaza" else (LINE if room.room_id == "int_kitchen" else -1.0)
	if at < 0.0:
		return
	_ring_t -= 1
	if _ring_t > 0:
		return
	_ring_t = 160
	var far := absf(room.player.position.x - at)
	Audio.sfx("phone_ring", (-9.0 if at == DOOR else -3.0) - minf(far / 40.0, 20.0), 0.0)
	for pr in room.props:
		if is_instance_valid(pr) and pr.type == "wall_phone":
			pr.shake_t = 50
	if is_instance_valid(_door_glow):
		var s := _door_glow.scale
		var tw := _door_glow.create_tween()
		tw.tween_property(_door_glow, "scale", s * 1.3, 0.15)
		tw.tween_property(_door_glow, "scale", s, 0.9)

func _light_the_door(room) -> void:
	_door_glow = _glow(room, Vector2(DOOR, 186), 44.0, Color(1.0, 0.80, 0.48), 0.42)

## What is left of Floor 31's telephone swings from the shredder.
func _swing(room) -> void:
	for pr in room.props:
		if is_instance_valid(pr) and pr.type == "phone_receiver":
			var top := Vector2(0, -pr.spr.texture.get_height() * pr.spr.scale.y)
			var t := 0.0
			while valid(room) and is_instance_valid(pr) and _running():
				t += 1.0 / 60.0
				pr.spr.rotation = sin(t * 2.6) * 0.16
				pr.spr.position = top - top.rotated(pr.spr.rotation)
				await get_tree().physics_frame
			return

func _glow(room, at: Vector2, radius: float, col: Color, energy: float) -> Sprite2D:
	if room.vis == null:
		return null
	var g: Sprite2D = room.vis.new_glow(radius)
	room.vis.paint_glow(g, col, energy)
	g.position = at
	room.glow_front.add_child(g)
	return g

# ---------------------------------------------------------------- the staff kitchen
func a4_phone(room) -> void:
	if has("a4_told"):                 # she knows already: from the telephone the way leads home
		await _home(room)
		return
	var how := _how_fast()
	var paid := has("fell_paid")
	flag("a4_told")
	_clock_off()
	open(room, 520.0, 1.2)
	Audio.stop_music(0.6)
	var p: Player = room.player
	var mags: NPC = room.find_npc("mags")
	if not await walk(room, p, Vector2(548, 262), 130.0, "run"):
		return
	room.act(p, "phone", 1)
	Audio.sfx("phone_click")
	face(mags, -1)                     # she turns her back and polishes a pan that is clean
	if not await wait(room, 1.4):      # he has to breathe twice before he can say a word
		return
	if not await say(room, "a4_phone_1") or not await wait(room, 1.8):      # one plate goes all the way past
		return
	if not await say(room, "a4_phone_" + how) or not await say(room, "a4_phone_2"):
		return
	if paid and not await _fell(room):
		return
	if not await say(room, "a4_phone_3") or not await wait(room, 0.5):
		return
	room.act(p, "")
	Audio.sfx("phone_click", -6.0)
	if not await wait(room, 0.5) or not await walk(room, p, Vector2(436, 276), 80.0):
		return
	var bag := _paper_bag(p)
	room.act(p, "offer", -1)
	Audio.sfx("pickup", -8.0)
	if not await bubbles(room, "a4_phone_mags"):
		return
	await _home(room)
	if is_instance_valid(bag):
		bag.queue_free()

## Out of Mags's hand into his: brown paper, warm at the bottom.
func _paper_bag(p: Player) -> Sprite2D:
	var bag := Sprite2D.new()
	bag.texture = SpriteLib.pickup("parcel").texture
	bag.scale = Vector2.ONE * 9.0 / maxf(bag.texture.get_width(), 1.0)
	bag.position = Vector2(-12, -25)
	p.add_child(bag)
	return bag

## fast, mid or slow: tuning.json act4.run, in seconds.
func _how_fast() -> String:
	return "fast" if told() < num("run", "fast", 45.0) else ("mid" if told() < num("run", "slow", 120.0) else "slow")

## Fell's six hundred go to Ray Dukes's wife, but never more than half of what he has.
func _fell(room) -> bool:
	if not await wait(room, 0.6):
		return false
	GameState.spend(mini(600, GameState.cash / 2))
	return await say(room, "a4_phone_fell")

## To Rosie's shop, where she stands at the door frame. The gate of the plaza is open again too, for somebody who comes back up.
func _home(room) -> void:
	if not valid(room):
		return
	open(room)
	var r = await go("int_records", "south")
	if r != null:
		await dark(false)

# ---------------------------------------------------------------- face to face
## A save that put him in front of her with the truth untold: it begins when he is near her, wherever that is.
func a4_tell_here(room) -> void:
	var tess: NPC = room.find_npc("tess")
	if tess == null:
		return
	var near := func(): return has("a4_told") or (not Story.busy and not room.cutscene and is_instance_valid(tess) and room.player.position.distance_to(tess.position) < 120.0)
	if await until(room, near):
		await _face_to_face(room, tess)

func talk_tess(room, npc: NPC) -> bool:
	if GameState.stage != "a4_tell":
		return false
	if not has("a4_told"):
		await _face_to_face(room, npc)
		return true
	if room.room_id == "int_records":
		await a4_frame(room)
		return true
	return false

func _face_to_face(room, tess: NPC) -> void:
	if _telling or has("a4_told") or not valid(room):
		return
	_telling = true
	var paid := has("fell_paid")
	flag("a4_told")
	_clock_off()
	world.hud.refresh_objective()
	var p: Player = room.player
	var side := -1.0 if p.position.x <= tess.position.x else 1.0
	var spot: Vector2 = room.clamp_ground(tess.position + Vector2(40.0 * side, 8.0))
	open(room, (spot.x + tess.position.x) * 0.5, 1.15)
	Audio.duck_music(true)
	if not await walk(room, p, spot, 130.0, "run"):
		return
	room.act(tess, "", "nico")
	face_each_other(p, tess)
	if not await wait(room, 0.9):      # he is out of breath
		return
	if not await say(room, "a4_tell_here_1"):
		return
	if paid and not await _fell(room):
		return
	Audio.duck_music(false)
	if room.room_id != "int_records":
		await _home(room)
		return
	# she has to look at something: with the torch to the back of the shop. He comes after her
	close(room)
	save()
	_dim(room, 1.2)
	tess.talkable = false
	if await walk(room, tess, FRAME, 70.0) and not has("a4_frame_seen"):
		_at_the_frame(room)

# ---------------------------------------------------------------- Rosie's, the door frame
## The shop at night: one lamp at the back, and Tess with a torch at the frame of the back door.
func _dim(room, secs: float) -> void:
	if room.vis:
		room.vis.set_darkness(0.5, secs)
	if _glows.is_empty():
		_glows = [_glow(room, Vector2(588, 160), 88.0, Color(1.0, 0.74, 0.42), 0.11), _glow(room, Vector2(588, 172), 26.0, Color(1.0, 0.95, 0.78), 0.18)]      # on the door between the two posts: the marks are pencil, light bleaches them

func _light_again(room) -> void:
	if room.vis:
		room.vis.set_darkness(1.0, 1.6)
	for g in _glows:
		if is_instance_valid(g):
			var tw: Tween = g.create_tween()
			tw.tween_property(g, "modulate", Color(0, 0, 0, 0), 1.2)
			tw.tween_callback(g.queue_free)
	_glows.clear()

func _at_the_frame(room) -> NPC:
	var t := person(room, "tess", FRAME, {"facing": -1, "talk": true})
	t.mode = "idle"                    # not behind her counter tonight
	t.rest_pose = ""
	t.talkable = true
	room.act(t, "offer", -1)           # the torch in her hand, at the wood
	return t

func a4_frame(room) -> void:
	if has("a4_frame_seen"):
		return
	flag("a4_frame_seen")
	GameState.add_note("a4_gc")
	GameState.set_stage("a4_fair")     # said aloud and saved at the end: closed in the middle, the scene is still there
	open(room)
	room.focus_camera(588.0, 1.9, 200.0)      # the wood over their heads belongs to the picture
	_dim(room, 0.3)
	var p: Player = room.player
	var tess := person(room, "tess", room.find_npc("tess").position if room.find_npc("tess") else FRAME)
	if tess.position.distance_to(FRAME) > 4.0:      # he was quicker than she
		walk(room, tess, FRAME, 110.0)
	if not await walk(room, p, Vector2(551, 237), 75.0):
		return
	face(p, 1)
	await until(room, func(): return tess.position.distance_to(FRAME) <= 4.0, 4.0)
	if not valid(room):
		return
	_at_the_frame(room)
	if not await wait(room, 0.4):
		return
	# both look at the wood: at her own marks first, then at those on the other side
	var near := Close.put(room, HERS)
	room.act(tess, "offer", 1)
	room.act(p, "look_up", 1)
	if not await wait(room, 0.7):
		return
	var dot := {"here": false, "hurry": false}
	_dot_comes(room, dot)
	if not await boxes(room, "a4_frame_1", 0, 1):
		return
	near.to = HIS
	room.act(tess, "offer", -1)
	if not await boxes(room, "a4_frame_1", 1, 2):
		return
	near.shut = true
	room.act(p, "")
	room.act(tess, "", "nico")
	if not await boxes(room, "a4_frame_1", 2):
		return
	dot.hurry = true
	await until(room, func(): return dot.here, 6.0)
	if not valid(room):
		return
	var d := person(room, "dot", Vector2(516, 262), {"facing": 1})
	if not await boxes(room, "a4_frame_2", 0, 1):
		return
	face(p, -1)
	room.act(tess, "", -1)
	if not await boxes(room, "a4_frame_2", 1):
		return
	# nobody says anything. She steps up to the wood and puts her thumb on the lowest G. It is as high as a counter
	if not await walk(room, tess, Vector2(POST_G.x + 19.0, WALL_FOOT + 1.0), 55.0):
		return
	room.act(tess, "offer", -1)
	face(p, 1)
	if not await beat(room, "a4_frame_2", 1.2) or not await boxes(room, "a4_frame_3", 0, 1):
		return
	if not await walk(room, p, Vector2(POST_T.x - 13.0, WALL_FOOT), 70.0):
		return
	room.act(p, "point_up", 1)         # the flat of his hand on the topmost T
	room.act(tess, "look_up", "nico")  # she looks at the hand
	if not await beat(room, "a4_frame_3", 0.5) or not await boxes(room, "a4_frame_3", 1, 2):
		return
	room.act(tess, "", "nico")
	if not await boxes(room, "a4_frame_3", 2):
		return
	room.act(p, "")
	_dot_goes(room, d)
	if not await wait(room, 0.9):
		return
	await room.pair_meet("nico", "tess", "hug", Vector2(574, 246), 45.0)
	if not await wait(room, 2.4) or not await _next_evening(room, p):
		return
	close(room)
	stage("a4_fair")

## In each other's arms the picture goes dark, and a day goes by. He wakes in the armchair, the sun is low again, and she has gone
## ahead to the pier. Closed in the dark, the game goes on with that evening.
func _next_evening(room, p: Player) -> bool:
	await dark(true, 1.1)
	if not valid(room):
		return false
	flag("a4_tonight_seen")            # the card at the arch (crew.gd) says the same to whoever has not been here
	room.pair_end()
	room.act_end()
	for id in ["tess", "dot"]:
		gone(room, id)
	_light_again(room)
	p.position = CHAIR
	room.act(p, "sit", -1)
	room.focus_camera(CHAIR.x, 1.4, 205.0)
	room._update_camera(true)
	save()
	var sheet := Over.Sheet.new(125)   # above the black
	room.add_child(sheet)
	var title := Over.Title.new(short("hud a4_fair"))
	var day := Over.Title.new(short("hud a4_next_evening"))
	day.position.y = -24.0
	day.get_child(0).add_theme_font_size_override("font_size", 12)
	day.get_child(0).add_theme_color_override("font_color", UIKit.MUSTARD)
	for t in [day, title]:
		sheet.put(t)
		var tw: Tween = t.create_tween()
		tw.tween_interval(0.0 if t == day else 0.7)
		tw.tween_property(t, "modulate:a", 1.0, 0.5)
		tw.tween_interval(1.9 if t == day else 1.2)
		tw.tween_property(t, "modulate:a", 0.0, 0.4)
	if not await wait(room, 3.0):
		return false
	sheet.queue_free()
	await dark(false, 1.2)
	if not await wait(room, 0.5) or not await bubbles(room, "a4_wake"):
		return false
	room.act(p, "")
	p.position = room.clamp_ground(CHAIR + Vector2(-4, 8))
	return true

## Dot comes in from the street behind their backs, a plate under a cover in her hands, and is there when they need her.
func _dot_comes(room, dot: Dictionary) -> void:
	await until(room, func(): return dot.hurry, 2.6)
	if not valid(room):
		return
	Audio.sfx("door", -4.0)
	if room.vis:                       # light from the street while the door is open
		room.vis.set_darkness(0.62, 0.3)
	var pace := 120.0 if dot.hurry else 85.0
	var d := person(room, "dot", Vector2(190 if dot.hurry else 85, 318), {"facing": 1})
	d.equip_weapon("cloche")
	if not await walk(room, d, Vector2(250, 300), pace):
		return
	if room.vis:
		room.vis.set_darkness(0.5, 0.5)
	await walk(room, d, Vector2(516, 262), pace)
	dot.here = true

## The plate stays on the counter; she has a kitchen to close.
func _dot_goes(room, d: NPC) -> void:
	if not await walk(room, d, Vector2(424, 276), 75.0):
		return
	var plate := Sprite2D.new()
	plate.texture = d.weapon_spr.texture
	plate.scale = d.weapon_spr.scale
	plate.position = Vector2(404, 263)
	plate.offset = Vector2(0, -34.0 / maxf(plate.scale.y, 0.01))
	room.world_node.add_child(plate)
	d.held = ""
	d.weapon_spr.visible = false
	Audio.sfx("pickup", -10.0)
	if await walk(room, d, Vector2(85, 336), 85.0):
		Audio.sfx("door", -6.0)
		gone(room, "dot")

## The wood as one sees it with one's nose on it: a round piece of the door frame, large, beside the two who look at it, and a thin
## ring round the place itself.
class Close extends Node2D:
	const R := 52.0                    # as large as this it hangs in the room
	const TIMES := 2.55                # so much larger than the wood itself
	const AT := Vector2(468, 185)
	const PICTURE := Vector2(588, 196) # where the picture "door_marks" was taken (tools/scenery/things/tower.py)
	const INK := Color(0.08, 0.05, 0.10)
	const BRASS := Color(1.0, 0.88, 0.62)
	var from := Vector2.ZERO           # the middle of what it shows
	var to := Vector2.ZERO
	var open := 0.0
	var shut := false

	static func put(room, what: Vector2) -> Close:
		var c := Close.new()
		c.position = AT
		c.from = what
		c.to = what
		c.z_index = 25
		room.fx_root.add_child(c)
		return c

	func _physics_process(_d: float) -> void:
		from = from.lerp(to, 0.085)
		open = move_toward(open, 0.0 if shut else 1.0, 0.075)
		if shut and open <= 0.0:
			queue_free()
		queue_redraw()

	func _draw() -> void:
		var pic := SpriteLib.thing("door_marks")
		var k := open * open * (3.0 - 2.0 * open)
		if pic.is_empty() or k <= 0.02:
			return
		var spot := from - AT
		var small := R / TIMES * k
		var way := spot.normalized()
		for w in [[3.0, INK], [1.2, BRASS]]:
			draw_line(way * R * k, spot - way * small, Color(w[1], 0.85 * k), w[0], true)
			draw_arc(spot, small, 0.0, TAU, 48, Color(w[1], 0.85 * k), w[0], true)
		draw_circle(Vector2(0, 2.5), R * k + 4.0, Color(0, 0, 0, 0.35 * k), true, -1.0, true)
		draw_circle(Vector2.ZERO, R * k + 3.4, INK, true, -1.0, true)
		draw_circle(Vector2.ZERO, R * k + 2.2, BRASS, true, -1.0, true)
		draw_circle(Vector2.ZERO, R * k + 0.8, INK, true, -1.0, true)
		var rim := PackedVector2Array()
		var uv := PackedVector2Array()
		for i in 64:
			var p := Vector2(R * k, 0).rotated(TAU * i / 64.0)
			var q: Vector2 = (from + p / (TIMES * maxf(k, 0.01)) - PICTURE) * float(pic.den) + Vector2(pic.ox, pic.oy)
			rim.append(p)
			uv.append(q / Vector2(pic.w, pic.h))
		draw_colored_polygon(rim, Color.WHITE, uv, pic.tex)
		var far := Color(0.10, 0.05, 0.08, 0.55)
		for i in 64:                   # the light ends softly
			var a: Vector2 = rim[i]
			var b: Vector2 = rim[(i + 1) % 64]
			draw_primitive(PackedVector2Array([a * 0.72, b * 0.72, b, a]), PackedColorArray([Color(far, 0.0), Color(far, 0.0), far, far]), PackedVector2Array())

## The umbrella while it is open, over both of them. (Looking to the right; the man's own sheet only has it as a shield.)
class Canopy extends Node2D:
	const Painted := preload("res://scripts/act4/stall_things.gd")
	const AT := Vector2(6.2, -5)      # from where the picture has its handle to where he holds his fist
	var t := 0
	func _physics_process(_d: float) -> void:
		t += 1
		if t == 4 or t == 9:          # it goes up in two jerks
			queue_redraw()
	func _draw() -> void:
		if Painted.Ink.draw(self, "tuck_umbrella", 0 if t < 4 else (1 if t < 9 else 2), AT):
			return
		draw_set_transform(AT)
		var cloth := PackedVector2Array([Vector2(-12, -58)])
		for i in 13:                    # the arch, then the scalloped edge back
			cloth.append(Vector2(6, -58) + Vector2(-18, 0).rotated(PI * i / 12.0) * Vector2(1.0, 0.72))
		for i in range(1, 12):
			cloth.append(Vector2(24 - i * 3.0, -58 - (1.8 if i % 3 != 0 else 0.0)))
		draw_line(Vector2(6, -72.5), Vector2(6, -26), Color(0.13, 0.09, 0.15), 1.6)
		draw_colored_polygon(cloth, Color(0.24, 0.19, 0.30))
		cloth.append(cloth[0])
		draw_polyline(cloth, Color(0.13, 0.09, 0.15), 1.4)
		for x in [-3.0, 6.0, 15.0]:
			draw_line(Vector2(6, -71), Vector2(x, -58), Color(0.38, 0.32, 0.46), 0.8)
