extends Act4Part
## The Crown, the run to the telephone, the door frame at Rosie's. Called by act4.gd; the words are in
## tools/content/act4/text_uptown.py, the plan is docs/ACT_FOUR.md, how scenes are made is in README.md beside this file.
##
##   a4_crown       Georgina Crane at the sofa; Nico walks after her along the glass; the offer beside the golden horse
##   (the run)      stage a4_tell without a4_told: the clock, the staff who point the way, the telephone that rings
##   a4_phone       he tells Tess from the staff kitchen            a4_tell_here   or face to face, wherever she stands
##   a4_frame       the pencil marks on the door frame at Rosie's
##
## a4_crown_seen is set at the horse, stage a4_tell when he has turned round, a4_told at the first ring he answers,
## a4_frame_seen and stage a4_fair at the door frame. GameState.stats.a4_told is the time of the run in seconds.

const SOFA := Vector2(400, 236)
const HORSE := Vector2(744, 238)       # she stands here with a hand on the neck of No. 12
const HALF_WAY := 630.0                # the second half of the talk: he has all but reached her (the campaign bot stops at 632)
const FRAME := Vector2(590, 240)       # where Tess stands in the shop, beside the back door
const JAMB := Vector2(567, 177)        # the lowest mark on that door's left post, in the picture
const WOOD := Vector2(567, 201)        # the floor right in front of that post, a step beyond where the player can walk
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
	if room.room_id == "int_records" and has("a4_frame_seen"):
		_marks(room)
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
	man.held = ""
	man.weapon_spr.visible = false
	man.scripted_anim = "walk"
	var steps := 0
	for i in 90:
		if not valid(room) or not is_instance_valid(man):
			return
		var p: Player = room.player
		var beside: Vector2 = room.clamp_ground(p.position + Vector2(-8 * p.facing, -4))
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
		_glows = [_glow(room, Vector2(618, 168), 88.0, Color(1.0, 0.74, 0.42), 0.34), _glow(room, JAMB + Vector2(0, -8), 30.0, Color(1.0, 0.95, 0.78), 0.55)]
	_marks(room)

func _marks(room) -> void:
	if room.bg_root.get_node_or_null("Marks") == null:
		var m := Marks.new()
		m.name = "Marks"
		m.position = JAMB
		room.bg_root.add_child(m)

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
	open(room, 570.0, 1.55)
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
	if not await wait(room, 0.6):
		return
	var dot := {"here": false, "hurry": false}
	_dot_comes(room, dot)
	if not await say(room, "a4_frame_1"):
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
	if not await walk(room, tess, WOOD + Vector2(17, 1), 55.0):
		return
	room.act(tess, "offer", -1)
	face(p, 1)
	if not await beat(room, "a4_frame_2", 1.2) or not await boxes(room, "a4_frame_3", 0, 1):
		return
	if not await walk(room, p, WOOD + Vector2(-13, 0), 70.0):
		return
	room.act(p, "point_up", 1)         # the flat of his hand on the topmost T
	room.act(tess, "look_up", -1)      # she looks at the hand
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
	if not await wait(room, 2.4):
		return
	room.pair_end()
	if not await wait(room, 0.5) or not await walk(room, tess, FRAME, 45.0):
		return
	p.position = room.clamp_ground(p.position)
	close(room)
	room.act_end()
	face(tess, -1)
	tess.talkable = false              # she has said it: run your errands, then come and open a fair
	_light_again(room)
	stage("a4_fair")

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

## The umbrella while it is open, over both of them. (Looking to the right; the man's own sheet only has it as a shield.)
class Canopy extends Node2D:
	func _draw() -> void:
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

## The pencil marks: T, eleven birthdays, up to her shoulder. Under them, under old paint, G, up to her elbow. After the act a third
## name, once, a little crooked.
class Marks extends Node2D:
	func _draw() -> void:
		var t := Color(0.98, 0.93, 0.80, 0.95)
		var g := Color(0.88, 0.70, 0.60, 0.80)
		for i in 11:
			draw_line(Vector2(0.2, -1.5 - i * 1.6), Vector2(3.4 if i % 5 == 0 else 2.6, -1.5 - i * 1.6), t, 0.6)
		for i in 7:
			draw_line(Vector2(-3.2, -1.0 - i * 1.5), Vector2(-0.6, -1.0 - i * 1.5), g, 0.6)
		draw_line(Vector2(0.0, -23.4), Vector2(3.6, -23.4), t, 0.8)      # T
		draw_line(Vector2(1.8, -23.4), Vector2(1.8, -19.6), t, 0.8)
		draw_arc(Vector2(-6.2, -9.0), 1.9, 0.7, TAU - 0.7, 10, g, 0.8)    # G
		draw_line(Vector2(-4.4, -8.4), Vector2(-6.2, -8.4), g, 0.8)
		if GameState.has_flag("act4_done"):
			draw_line(Vector2(-3.4, -26.2), Vector2(0.4, -27.4), t, 0.6)
			draw_polyline([Vector2(-7.6, -24.6), Vector2(-7.9, -28.4), Vector2(-5.0, -25.4), Vector2(-5.4, -29.2)], t, 0.8)      # N
