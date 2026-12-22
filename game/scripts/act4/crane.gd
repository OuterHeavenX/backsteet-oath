extends Act4Part
## Four in the morning on the Midway, and the last fight: Georgina Crane in her crane (docs/ACT_FOUR.md, 6.3; the words:
## SCENES['a4_four'], ['a4_crane'], ['a4_crane_again']). Here are the staged moments: the coffee, the horn, the barge, the lamps going
## out, the call, the eleventh and the twelfth address, the wheel winding the crane in. What the ball does is in boss_crane.gd, what
## the machine looks like in crane_rig.gd.
##
## Flags: a4_four_seen, a4_ball_p2, a4_ball_p3, a4_dark, a4_lamp1 to a4_lamp12, boss_georgina.

const Painted := preload("res://scripts/act4/stall_things.gd")
const Rig := preload("res://scripts/act4/crane_rig.gd")
const DateThings := preload("res://scripts/act4/date_things.gd")
const BOARDWALK := ["bw_midway", "bw_carousel", "bw_wheel"]
const LIT_WHEEL := 7.0                    # degrees a second, once all twelve have answered
const RAIL_X := 645.0                     # Tess waits here with her bat, at the bandstand

var rig: Node2D
var words: RollWords
var horn_heard := false
var rang := false

func enter(room: Node) -> void:
	rig = null
	if GameState.stage != "a4_sunrise":
		return
	if has("boss_georgina"):
		if room.room_id == "bw_wheel" and not has("a4_evening"):
			_wreck(room)
		return
	if room.room_id == "bw_midway":
		_sleepers(room)
		if not has("a4_four_seen"):
			_at_the_urn(room)               # they stand there already when the picture comes back
	if has("a4_four_seen") and not has("a4_ball_p3") and room.room_id in BOARDWALK:
		_beside_him(room)
		if room.room_id == "bw_midway":
			_horn(room)

func leave(_room: Node) -> void:
	_hud_off()

## A defeat in phase 2 or 3: TRY AGAIN goes on there. The way back to the hub starts the whole fight again.
func defeat(_room: Node, retrying: bool) -> void:
	_hud_off()
	if retrying or GameState.stage != "a4_sunrise" or has("boss_georgina"):
		return
	for f in ["a4_ball_p2", "a4_ball_p3", "a4_dark", "a4_carousel"]:
		flag(f, false)
	for n in range(1, 13):
		flag("a4_lamp%d" % n, false)

func retry_bw_wheel() -> String:
	if GameState.stage != "a4_sunrise" or has("boss_georgina"):
		return ""
	if has("a4_ball_p3"):
		return "x:1400"
	if has("a4_ball_p2"):
		return "x:960"
	return "x:700" if has("georgina_intro_seen") else ""

func _hud_off() -> void:
	_prompts(true)
	Audio.duck_music(false)
	if words != null and is_instance_valid(words):
		words.clear()
	if world and world.hud:
		world.hud.set_bulbs(0, 0)

## "Ring the bell" has no business under the most important words of the act.
func _prompts(on: bool) -> void:
	if world and world.hud:
		world.hud.prompt_label.visible = on

# ---------------------------------------------------------------- small things
## The first of these sounds that exists: some of the act's own sounds are younger than its scenes.
func sound(ids: Array, db: float = 0.0) -> void:
	for id in ids:
		if Audio.has_sfx(id):
			Audio.sfx(id, db)
			return

func _frame(room) -> bool:
	await get_tree().physics_frame
	return valid(room)

## Several people walk at once; it is over when the last one is there.
func _gather(room, places: Array, limit: float = 6.0) -> bool:
	var left := [places.size()]
	for pl in places:
		_one(room, pl[0], pl[1], left)
	await until(room, func(): return left[0] <= 0, limit)
	return valid(room)

func _one(room, who, to: Vector2, left: Array) -> void:
	var a := figure(room, who)
	if a != null:
		var v := clampf(a.position.distance_to(to) / 2.0, 60.0, 190.0)
		await walk(room, a, to, v, "run" if v > 125.0 else "walk")
	left[0] -= 1

func _at_ease(p: Player) -> void:
	p.vel = Vector2.ZERO
	if p.state in ["guard", "attack", "walk", "run", "carry"]:
		p.set_state("idle")

## Tess comes along, the bat on her shoulder.
func _beside_him(room) -> NPC:
	var t := bat(room)
	t.walk_speed = 128.0
	t.talkable = not room.boss_active
	return t

# ================================================================ four in the morning (bw_midway)
## Who has not gone home: [sheet, x, y, sits]. Nobody else is about on the boardwalk tonight.
const PATRONS := [["townc", 92, 233, false], ["towna", 172, 230, true], ["townd", 246, 234, false], ["townb", 332, 229, false], ["towna", 398, 336, false],
	["townb", 562, 233, false], ["townc", 692, 230, true], ["towna", 838, 233, false], ["townd", 902, 337, false], ["townb", 1062, 231, false],
	["townd", 1150, 230, true], ["townc", 1184, 338, false], ["towna", 1362, 230, true], ["townb", 1352, 337, false], ["townc", 1484, 232, false],
	["townd", 1612, 230, true], ["towna", 1655, 334, false], ["townb", 1808, 232, false]]
const WOOL := [Color(0.62, 0.28, 0.26), Color(0.28, 0.42, 0.50), Color(0.52, 0.47, 0.30), Color(0.40, 0.33, 0.48), Color(0.33, 0.45, 0.33)]

func _sleepers(room: Node) -> void:
	for i in PATRONS.size():
		var r: Array = PATRONS[i]
		var n: NPC = room.spawn_npc("patron%d" % (i + 1), r[0], Vector2(r[1], r[2]), {"talk": false, "facing": 1 if i % 3 == 0 else -1})
		if r[3] and n.has_pose("sit"):
			n.rest_pose = "doze" if n.has_pose("doze") else "sit"
		else:
			n.lying = true
			if n.has_pose("lie"):
				n.rest_pose = "lie"
			else:
				n.state = "knockdown"        # lies there
				n.state_t = 60
		n.set_meta("scripted_freeze", true)
		n.frozen = true
		var w := Blanket.new()
		w.wool = WOOL[i % WOOL.size()]
		w.sits = not n.lying
		n.add_child(w)
	var birdie: NPC = room.find_npc("birdie")
	if birdie and birdie.has_pose("sleep"):
		birdie.rest_pose = "sleep"           # arms folded
		birdie.add_child(NapBox.new())

## Dot has her back to them, Tess has hers already, in both hands.
func _at_the_urn(room: Node) -> void:
	room.player.position = Vector2(1240, 285)
	face(room.player, 1)
	var tess := person(room, "tess", Vector2(1262, 270), {"talk": false, "facing": 1})
	tess.mode = "idle"
	Cup.give(tess)
	pose(tess, "offer")
	var dot := person(room, "dot", Vector2(1290, 238), {"facing": 1})
	dot.talkable = false
	face(dot, 1)

## Coffee. The first half of the date (or an old save) leaves the screen black: it is this scene that opens its eyes.
func a4_four(room: Node) -> void:
	var p: Player = room.player
	flag("a4_four_seen")
	horn_heard = false
	open(room, 1265.0, 1.15)
	_at_ease(p)
	_at_the_urn(room)
	var tess := figure(room, "tess")
	var dot := figure(room, "dot")
	save()
	Audio.duck_music(true)
	if SceneFlow.is_black():
		await dark(false, 1.6)
	if not await wait(room, 0.7):
		return
	# she turns round with the third cup
	face(dot, -1)
	pose(dot, "offer")
	var steam := Cup.give(dot)
	if not await wait(room, 0.6):
		return
	steam.queue_free()
	pose(dot, "")
	Cup.give(p)
	pose(p, "offer")
	Audio.sfx("pickup", -6.0)
	if not await wait(room, 0.8):
		return
	sound(["drink", "heal"], -8.0)
	p.hp = p.max_hp
	GameState.hp = p.hp
	if not await say(room, "a4_four"):
		return
	face(dot, 1)
	pose(p, "")
	pose(tess, "")
	for who in [p, tess]:
		Cup.take(who)
	dot.talkable = true
	Audio.duck_music(false)
	_beside_him(room)
	close(room)
	stage("a4_sunrise")               # says where to go now, and saves
	_horn(room)

## On the way west, at the end of the Midway: something very low, far out. Both stop for a second.
func _horn(room: Node) -> void:
	if horn_heard or has("georgina_intro_seen"):
		return
	if not await until(room, func(): return room.player.position.x > 440.0):      # who comes back from the west has heard it
		return
	if not await until(room, func(): return room.player.position.x <= 420.0 and not Story.busy and not room.cutscene and room.player.state in ["idle", "walk", "run"]):
		return
	horn_heard = true
	open(room)
	sound(["foghorn", "bus_horn"], -13.0)
	var tess := figure(room, "tess")
	face(tess, -1)
	var turned := 0
	for n in room.npcs.duplicate():
		if turned < 3 and str(n.npc_id).begins_with("patron") and n.lying and absf(n.position.x - room.player.position.x) < 260.0:
			turned += 1
			_turn_over(room, n, 0.35 * turned)
	if not await wait(room, 1.0):
		return
	await bubbles(room, "a4_horn")
	if valid(room):
		close(room)

func _turn_over(room, n: NPC, after: float) -> void:
	if await wait(room, after) and is_instance_valid(n):
		n.facing = -n.facing
		n.position.x += 5.0 * n.facing

# ================================================================ the last fight (bw_wheel)
## The machine and the lady in it. The brain asks for it too, should somebody put the ball into a room without this scene.
func rig_for(room: Node, ball: Boss) -> Node2D:
	if rig != null and is_instance_valid(rig):
		return rig
	var her := person(room, "georgina", Vector2(300, 198), {"talk": false, "facing": 1})
	her.set_meta("scripted_freeze", true)
	her.frozen = true
	her.facing = 1
	# whoever asks for "georgina" means the lady, not the ball: she stands before it in the list
	room.actors.erase(her)
	room.actors.insert(0, her)
	rig = Rig.new()
	rig.name = "CraneRig"
	room.add_child(rig)
	rig.setup(room, ball, her)
	return rig

func _hide(ball: Boss) -> void:
	ball.z = 330.0
	ball.lying = true
	ball._update_visual()

## Pictures of her: pulls the lever, leans out to shout, looks at the lamps, hand on the brooch.
func her_pose(id: String) -> void:
	if rig == null or not is_instance_valid(rig) or rig.her == null or not is_instance_valid(rig.her):
		return
	rig.window = 1.0 if id == "lean" else 0.0
	rig.her.scripted_anim = id if rig.her.has_pose(id) else ("talk" if id == "lean" else "")

## One line of the fight, from her cab or from Tess.
func line_from(room, who: String, text: String, secs: float) -> void:
	var a := figure(room, who)
	if a == null:
		return
	if has_method("make_room"):
		call("make_room", room, a)
	room.call_out(a, Story.format_text(text), secs)
	if who == "georgina":
		her_pose("lean")
		if await wait(room, secs):
			her_pose("lever")

func from_the_floor(room, who, id: String) -> void:
	if not valid(room) or who == null or not is_instance_valid(who):
		return
	for r in Content.bubbles.get(id, []):
		if not is_instance_valid(who) or not await voice(room, who.position + Vector2(0, -18), str(r[1])):
			return

func from_the_wheel(room, id: String) -> void:
	sound(["radio_static", "ui_open"], -10.0)
	for r in Content.bubbles.get(id, []):
		if not await voice(room, Vector2(1500, 64), str(r[1])):
			return

## Before the fight: she arrives. A second try leaves the boxes out.
func intro_georgina(room: Node, bosses: Array) -> void:
	var ball: Boss = bosses[0]
	var p: Player = room.player
	room.fired_events["a4_crane_again"] = true     # that one is for whoever comes in with a4_ball_p2, not for this fight's second phase
	_hide(ball)
	rig_for(room, ball)
	var tess := _beside_him(room)
	tess.talkable = false
	if room.vis:
		room.vis.warm_mood("dark")
	if has("georgina_intro_seen"):
		ball.brain.says("a4_crane_again")
		return
	save()
	open(room, 420.0, 1.0)
	_at_ease(p)
	tess.mode = "idle"
	room.batter = null
	Audio.stop_music(1.2)
	sound(["foghorn", "bus_horn"], -2.0)
	rig.cab_x = -330.0
	rig.cab_to = 262.0                     # between two lamp posts
	rig.speed = 190.0
	sound(["creak", "ride_motor"], -6.0)
	if not await _gather(room, [["nico", Vector2(520, 285)], ["tess", Vector2(560, 270)]]):
		return
	for who in [p, tess]:
		face(who, -1)
		pose(who, "look_up")
	if not await until(room, func(): return rig.cab_x > 260.0, 6.0):
		if not valid(room):
			return
	rig.cab_x = 262.0
	rig.speed = 140.0
	sound(["creak", "metal_clang"], -10.0)
	her_pose("lean")                       # one elbow on the sill, as if she had stopped to ask the way
	if not await wait(room, 0.7):
		return
	if not await say(room, "georgina_intro"):
		return
	her_pose("lever")
	Audio.sfx("door", -8.0)
	if not await wait(room, 0.5):
		return
	pose(p, "")
	pose(tess, "")
	p.position = Vector2(520, 285)
	tess.position = Vector2(560, 270)
	_beside_him(room).talkable = false
	close(room)

## After a defeat in phase 2 or 3: at once, in the phase reached, no boxes.
func a4_crane_again(room: Node) -> void:
	if room.boss_active:
		return
	var p: Player = room.player
	var range_x := Vector2(920, 1880) if has("a4_ball_p3") else Vector2(480, 1440)
	if p.position.x < range_x.x + 20.0 or p.position.x > range_x.y - 20.0:
		p.position = Vector2(1400 if has("a4_ball_p3") else 960, 285)      # saved by hand somewhere else on the pier
	var ball: Boss = room.spawn_enemy("georgina", Vector2(p.position.x, 285), {})
	_hide(ball)
	rig_for(room, ball)
	rig.cab_x = Rig.clear_view(p.position.x - 230.0, p.position.x)
	rig.cab_to = rig.cab_x
	Audio.play_music("crane", 0.4)
	room.begin_boss_fight(room.enc.get("boss", {}), [ball])
	if has("a4_dark"):
		_lamps_out(room, 0.01)
		Audio.duck_music(true)
	elif not has("a4_ball_p3"):
		_beside_him(room).talkable = false
	ball.brain.says("a4_crane_again")

# ---------------------------------------------------------------- phase 2
## Mr. Tuck brings his last three men, milk bottles stand about, Tess waits at the rail of the bandstand.
func second(room: Node, _brain) -> void:
	room.start_wave("w1")
	if GameState.band() == 2:
		room.wave_queue.append([room.ticks + 150, {"id": "desk_brawler"}, "w1", "right"])
		room.wave_alive["w1"] = int(room.wave_alive.get("w1", 0)) + 1
	for x in [610, 800, 1080, 1260, 1390]:
		room.spawn_weapon_pickup("milk_bottle", Vector2(x, 326 if x % 200 else 252), 1, 0.0)
	var tess: NPC = room.find_npc("tess")
	if tess:
		tess.mode = "idle"
		room.batter = null
		await walk(room, tess, Vector2(RAIL_X, 232), 130.0, "run")

## The first bottle he picks up: from now on she runs ahead of him with her bat.
func play_ball(room: Node) -> void:
	if room.find_npc("tess") == null:
		return
	_beside_him(room).talkable = false
	bubbles(room, "a4_crane_play")

## The ball swings out to sea for the second time. What is left of the Front Desk lies down; Tess goes to work.
func second_over(room: Node, tuck) -> void:
	room.wave_queue = room.wave_queue.filter(func(q): return str(q[2]) != "w1")      # nobody comes late
	for a in room.actors.duplicate():
		if a is Enemy and not (a is Boss) and not a.dead and a.team == Actor.TEAM_ENEMY:
			a.hp = 0
			a.take_damage_and_react(room.hazard_actor, {"knockdown": true, "kb": 90, "launch": 120}, 0.0, 1 if a.position.x > room.player.position.x else -1, false)
	if room.vis:
		room.vis.warm_mood("sunrise")
	_goes_to_work(room)
	if await wait(room, 2.6):
		from_the_floor(room, tuck, "a4_tuck_out")

func _goes_to_work(room: Node) -> void:
	var tess: NPC = room.find_npc("tess")
	if tess == null:
		return
	tess.mode = "idle"
	room.batter = null
	var x := clampf(tess.position.x, 620.0, 1080.0)
	if not await walk(room, tess, Vector2(x, 226), 170.0, "run"):
		return
	# she leans the bat against the bandstand, carefully
	tess.held = ""
	tess.weapon_spr.visible = false
	if rig and is_instance_valid(rig):
		rig.bat_at = Vector2(x + 11.0, 224)
	Audio.sfx("drop", -10.0)
	await bubbles(room, "a4_tess_goes")
	if not await walk(room, tess, Vector2(1480, 224), 190.0, "run"):
		return
	if not await walk(room, tess, Vector2(1486, -40), 64.0, "climb" if tess.has_pose("climb") else "walk"):
		return
	gone(room, "tess")

# ---------------------------------------------------------------- phase 3: the dark, the call
## Every lamp dies: the picture "dark", a light on Nico, the crane's searchlight. Also after a defeat.
func _lamps_out(room: Node, secs: float) -> void:
	flag("a4_dark")
	if room.vis:
		room.vis.refresh_state(secs)
		room.vis.set_darkness(num("crane", "dark", 0.75), secs)
		room.vis.add_follow_light(room.player, 104.0, Color(1.0, 0.86, 0.62), 0.42, Vector2(0, -8), true)
		if room.vis.life:
			room.vis.life.set_spin("wheel", 0.0, 1.2)
	rig.searching = true
	rig.pools = true
	bulbs()

## The ball comes down on the junction box.
func lights_out(room: Node, brain) -> void:
	var p: Player = room.player
	var ball: Boss = brain.b
	var box := Vector2(1130, 238)
	open(room, 1130.0, 1.0)
	_at_ease(p)
	if p.position.distance_to(box) < 60.0:
		walk(room, p, Vector2(1196, 288), 130.0)
	ball.position = box
	sound(["chain_rattle", "crate_fall"], -3.0)
	if not await wait(room, 0.5):
		return
	for i in 19:
		ball.position = box
		ball.z = 260.0 * (1.0 - pow(i / 18.0, 2.0))
		pose(ball, "slam" if i >= 14 else "fall")
		if not await _frame(room):
			return
	brain.at = box
	sound(["ball_thud", "slam"])
	room.shake(8)
	room.spawn_fx("shockwave", box, 0.0)
	room.spawn_debris("debris_metal", box + Vector2(0, -20))
	sound(["breaker_off", "neon_buzz_loop"], -4.0)
	Audio.stop_music(0.05)
	_lamps_out(room, 0.12)
	stamps("", 2.0)                        # LIT goes grey, without a sound
	if not await wait(room, 2.0):
		return
	var r: Array = Content.bubbles["a4_crane_dark"][0]
	line_from(room, str(r[0]), str(r[1]), reading(str(r[1])))
	if not await wait(room, 1.2):
		return
	face(p, 1)
	close(room)
	brain._go("still")                     # the ball hangs over the pier, and she looks for him
	if not await wait(room, reading(str(r[1])) - 0.6):
		return
	# one loudspeaker is still alive: it hangs on Otto's lead
	sound(["radio_static", "ui_open"], -4.0)
	if not await wait(room, 0.6):
		return
	if not await captions(room, "a4_call"):
		return
	Audio.play_music("crane", 1.5)
	Audio.duck_music(true)
	world.hud.set_bosses([])
	toast("a4_hint_dark")
	brain.start_roll(60)

## The row of twelve in place of the boss bar. A string that has been put out leaves a gap in it.
func bulbs() -> void:
	var top := 0
	var gap := -1
	for n in range(1, 13):
		if has("a4_lamp%d" % n):
			top = n
	for n in range(1, top):
		if not has("a4_lamp%d" % n):
			gap = n - 1
	world.hud.set_bosses([])
	world.hud.set_bulbs(top, 12, gap)

func lamp(room: Node, n: int, on: bool) -> void:
	flag("a4_lamp%d" % n, on)
	if room.vis:
		room.vis.refresh_state(0.25)
	sound(["lamp_on", "perfect_guard"] if on else ["lamp_off", "bottle_break"], -4.0)
	bulbs()

## The words of address n, hanging under its lamp.
func words_at(n: int, who: String, text: String, secs: float, loud: bool = false) -> void:
	if words == null or not is_instance_valid(words):
		words = RollWords.new()
		words.hud = world.hud
		world.hud.bulbs.add_child(words)
	words.put(n, Content.character_name(who), Story.format_text(text), secs, loud)

## Something comes flying out of the east and stops at his feet. How Dot and Mara throw that far is never explained.
func gift(room: Node, what: String) -> void:
	var g := Gift.new()
	g.foil = what == "meatloaf"
	room.fx_root.add_child(g)
	Audio.sfx("throw", -4.0)
	var from := Vector2(room.cam_right() + 60.0, 150.0)
	var to: Vector2 = room.player.position
	for i in 52:
		to = room.clamp_ground(room.player.position + Vector2(9, 1))
		var k := (i + 1) / 52.0
		g.position = from.lerp(to + Vector2(0, -5), k) - Vector2(0, sin(k * PI) * 60.0)
		g.rotation = -12.0 * k
		if not await _frame(room):
			return
	g.queue_free()
	Audio.sfx("drop", -4.0)
	if what == "meatloaf":
		room.spawn_heal(60, to)
		toast("a4_meatloaf")
	else:
		room.spawn_weapon_pickup("wrench", to, -1, 10.0)
		toast("a4_wrench")

# ---------------------------------------------------------------- eleven, twelve
## Everything stops. He can walk about, and nothing can hurt him.
func eleven(room: Node, brain) -> void:
	_prompts(false)
	await _eleven(room, brain)
	_prompts(true)

func _eleven(room: Node, brain) -> void:
	Audio.duck_music(false)
	Audio.stop_music(1.5)
	her_pose("brooch")
	if not await wait(room, 1.0):
		return
	if not await captions(room, "a4_eleven") or not await wait(room, 1.0):
		return
	var rows: Array = Content.bubbles["a4_roll_12"]
	sound(["radio_static", "ui_open"], -6.0)
	words_at(12, str(rows[0][0]), str(rows[0][1]), 1.5)
	if not await wait(room, 1.5):
		return
	# much too loud, right into the microphone at Rosie's
	sound(["radio_static", "alarm"], 0.0)
	room.shake(3)
	words_at(12, str(rows[1][0]), str(rows[1][1]), 3.4, true)
	lamp(room, 12, true)
	if not await wait(room, 0.5):
		return
	for i in 12:                             # and with it the whole wheel, spoke by spoke
		rig.spokes = i + 1
		sound(["lamp_on", "perfect_guard"], -9.0)
		if not await wait(room, 0.13):
			return
	all_lit(room)
	sound(["ride_motor"], -6.0)
	stamps("LIT", 3.0)
	if not await wait(room, 1.6):
		return
	her_pose("lamps")
	if not await bubbles(room, "a4_crane_at_12"):
		return
	her_pose("lever")                        # because that is what she came for
	brain.last_stand()

## Twelve strings, the wheel turns, music.
func all_lit(room: Node) -> void:
	rig.spokes = 12
	rig.turning = deg_to_rad(LIT_WHEEL)
	if room.vis and room.vis.life:
		room.vis.life.set_spin("wheel", LIT_WHEEL, 3.0)
	bulbs()
	Audio.duck_music(false)
	Audio.play_music(_in_major(), 0.3)

## The crane's own music in major, should the act ever get it; until then the fair's: the whole pier plays again.
func _in_major() -> String:
	return "crane_major" if ResourceLoader.exists(Audio.MUSIC_DIR + "crane_major.ogg") else "fair"

## A point on the gold cross for the ring to go to by itself.
func cross_mark(room: Node) -> Node2D:
	var m: Node2D = room.get_node_or_null("GoldCross")
	if m == null:
		m = Node2D.new()
		m.name = "GoldCross"
		m.position = Rig.CROSS
		room.add_child(m)
	return m

# ---------------------------------------------------------------- the wheel winds the crane in
func beaten_georgina(room: Node) -> void:
	var p: Player = room.player
	var ball: Boss = null
	for a in room.actors:
		if a is Boss and a.boss_id == "georgina":
			ball = a
	# everything is decided and saved before the first word: whoever closes the game now wakes up at dawn
	GameState.defeat_boss("georgina")
	for f in ["a4_ball_p2", "a4_ball_p3", "a4_dark"]:
		flag(f, false)
	for n in range(1, 13):
		flag("a4_lamp%d" % n)
	p.hp = maxi(p.hp, 1)
	open(room, 1470.0, 1.0)
	GameState.spawn = "x:1300"
	save()
	var risen: bool = world.hud.levelup.visible      # a new level is told after the scene, not in front of it
	world.hud.levelup.visible = false
	if ball:
		ball.set_meta("scripted_freeze", true)
		ball.frozen = true
		ball.visible = true
		pose(ball, "idle")                   # it hangs in the spokes and has left the planks behind
	rig.searching = false
	rig.cab_to = Rig.HOME
	room.shake(6)
	var eli := person(room, "eli", Vector2(1612, 236), {"facing": -1})
	face(eli, -1)
	var skipper := DateThings.Skipper.new()  # the winding takes eight seconds, and nobody speaks in a box before the sun is up
	skipper.quiet = true
	skipper.room = room
	var enough := [false]
	skipper.pressed.connect(func(): enough[0] = true)
	room.add_child(skipper)
	pose(eli, "cower")                       # he shuts his eyes and throws the lever
	if not await wait(room, 0.7):
		return
	pose(eli, "throw")
	sound(["breaker", "block"])
	Audio.sfx("metal_clang", -4.0)
	rig.turning = deg_to_rad(-34.0)
	if room.vis and room.vis.life:
		room.vis.life.set_spin("wheel", -34.0, 1.0)
	bubbles(room, "a4_crane_wheel", {"georgina": rig.her, "eli": eli})
	her_pose("lean")
	# the chain goes round the hub like wool, and the arm has to follow it down to the deck
	for i in 300:
		if enough[0]:
			break
		var k := (i + 1) / 300.0
		if ball and is_instance_valid(ball):
			ball.position = Rig.CROSS + Vector2(60.0 * k, 0)
			ball.z = 520.0 * k * k
		rig.bend = pow(k, 2.2)
		if i % 42 == 0:
			sound(["chain_rattle", "weapon_hit_chain"], -5.0)
		if i == 120:
			pose(eli, "")
			_at_ease(p)
			face(p, 1)
		if not await _frame(room):
			return
	sound(["ball_thud", "slam"])
	room.shake(8)
	room.spawn_fx("dust", Vector2(1150, 300), 0.0)
	room.spawn_fx("dust", Vector2(1158, 250), 0.0)
	if not await wait(room, 0.1 if enough[0] else 0.8):
		return
	Audio.stop_music(0.4)
	Audio.play_ambient("")
	if not await wait(room, 0.1 if enough[0] else 0.7):
		return
	skipper.queue_free()
	if not await _white(room):
		return
	_clear(room, ball)
	room.fired_events["a4_dawn"] = true      # it is played from here, not a second time by the room
	if Act4.wants("a4_dawn"):
		await Act4.on_event(room, "a4_dawn")
	else:
		close(room)
		music("")
	if risen:
		_tell_level()

## As soon as he is free again, wherever that is.
func _tell_level() -> void:
	var w = world
	while is_instance_valid(w) and (w.room == null or Story.busy or w.room.cutscene or w.dialogue.active or SceneFlow.is_black()):
		await get_tree().create_timer(0.5).timeout
	if is_instance_valid(w):
		w.hud.levelup.visible = true
		w.hud.levelup_t = 3.2

## One second of white. The room changes under it; it goes away by itself.
func _white(room: Node) -> bool:
	var layer := CanvasLayer.new()
	layer.layer = 70
	var r := ColorRect.new()
	r.color = Color(1.0, 0.985, 0.95, 0.0)
	r.set_anchors_preset(Control.PRESET_FULL_RECT)
	r.mouse_filter = Control.MOUSE_FILTER_IGNORE
	layer.add_child(r)
	world.add_child(layer)
	var tw := layer.create_tween()
	tw.tween_property(r, "color:a", 1.0, 0.25 if Settings.flash > 0.5 else 0.8)
	tw.tween_interval(1.7 if Act4.wants("a4_dawn") else 1.0)        # dawn.gd goes on in white, it needs a moment to get there
	tw.tween_property(r, "color:a", 0.0, 1.2)
	tw.tween_callback(layer.queue_free)
	return await wait(room, 0.9)

## Nothing of the fight is left in the room: the picture may change to the sunrise.
func _clear(room: Node, ball) -> void:
	_hud_off()
	for a in room.actors.duplicate():
		if a is Enemy:
			room.remove_actor(a)
	gone(room, "georgina")
	if rig and is_instance_valid(rig):
		rig.queue_free()
	rig = null
	var mark = room.get_node_or_null("GoldCross")
	if mark:
		mark.queue_free()
	room.token_cap = -1
	room.wave_queue.clear()
	room.active_waves.clear()
	room.clear_lane_hazards()
	room.clear_arena()
	room.lock_exits(false)
	room.release_camera()
	if room.vis:
		for g in room.vis.glows.duplicate():
			if g.has("follow") and (not is_instance_valid(g.follow) or g.follow == room.player):
				g.spr.queue_free()
				room.vis.glows.erase(g)
		room.vis.set_darkness(1.0, 0.01)
		room.vis.refresh_state(0.01)
		if room.vis.life:
			room.vis.life.set_spin("wheel", LIT_WHEEL, 0.1)
	Audio.play_ambient(str(Content.room(room.room_id).get("ambient", "")))
	var p: Player = room.player
	p.min_hp = 0
	p.position = Vector2(1300, 285)
	p.set_state("idle")
	_wreck(room)

## As long as the room has no picture of the morning, the crane lies there as a drawing: its arm across the planks at x 1150, the
## barge leaning against the pier.
func _wreck(room: Node) -> void:
	if FileAccess.file_exists("res://assets/bg2/bw_wheel/sunrise/room.json"):
		return
	var w := Rig.new()
	w.name = "CraneWreck"
	room.add_child(w)
	w.setup(room, null, null)
	w.cab_x = Rig.HOME
	w.cab_to = Rig.HOME
	w.bend = 1.0

# ---------------------------------------------------------------- the desk bell on the pier
## It works as it does in the Atrium (use_bell belongs to the lobby's part). The first time Mr. Tuck cannot help himself.
func use_wheel_bell(room: Node, prop: Node) -> void:
	var house = Story.prop_uses.get("bell")
	if house is Callable and house.is_valid():
		await house.call(room, prop)
	else:
		sound(["desk_bell", "perfect_guard"])
		if room.enemies_alive() == 0:
			await Act4.look(room, "bell")
	if not valid(room) or not room.boss_active or rang:
		return
	for a in room.actors:
		if a is Enemy and a.named == "Mr. Tuck" and not a.dead:
			rang = true
			if await wait(room, 1.4) and is_instance_valid(a):
				bubbles(room, "a4_tuck_bell", {"tuck": a})
			return

# ================================================================ cups, blankets, what comes flying (pictures: tools/scenery/things/fair.py)
## A paper cup in both hands.
class Cup extends Node2D:
	var who: Actor
	var clock := 0.0

	static func give(a: Actor) -> Cup:
		take(a)
		var c := Cup.new()
		c.name = "PaperCup"
		c.who = a
		a.add_child(c)
		return c

	static func take(a: Actor) -> void:
		var c := a.get_node_or_null("PaperCup")
		if c:
			c.name = "EmptyCup"
			c.queue_free()

	func _process(dt: float) -> void:
		clock += dt
		position = Vector2(who.facing * 12.0, -who.z - 24.0)
		queue_redraw()

	func _draw() -> void:
		if not Painted.Ink.draw(self, "paper_cup", 0, Painted.Ink.UP, 0.7):
			draw_colored_polygon(PackedVector2Array([Vector2(-3.4, -4.6), Vector2(3.4, -4.6), Vector2(2.6, 4.4), Vector2(-2.6, 4.4)]), Color(0.10, 0.07, 0.10))
			draw_colored_polygon(PackedVector2Array([Vector2(-2.7, -4.0), Vector2(2.7, -4.0), Vector2(2.0, 3.8), Vector2(-2.0, 3.8)]), Color(0.95, 0.91, 0.82))
			draw_rect(Rect2(-2.5, -1.4, 5.0, 2.6), Color(0.72, 0.24, 0.20))
		for i in 3:                          # steam: it widens as it goes
			var y := fposmod(clock * 6.0 + i * 5.0, 15.0)
			draw_circle(Vector2(sin(clock * 1.7 + i * 2.1 + y * 0.2) * (0.6 + y * 0.12), -6.0 - y), 1.1 + y * 0.13, Color(1.0, 0.96, 0.92, 0.26 * minf(y / 3.0, 1.0) * (1.0 - y / 15.0)), true, -1.0, true)

## A blanket over somebody who lies or sits there. It breathes.
class Blanket extends Node2D:
	var wool := Color(0.5, 0.3, 0.3)
	var sits := false
	var clock := randf() * 5.0

	func _ready() -> void:
		z_index = 1

	func _process(dt: float) -> void:
		clock += dt
		queue_redraw()

	func _draw() -> void:
		var up := 1.0 + 0.7 * sin(clock * 1.5)
		var f := float((get_parent() as Actor).facing)
		draw_set_transform(Vector2.ZERO, 0.0, Vector2(f, 1.0 + 0.035 * sin(clock * 1.5)))
		var painted := Painted.Ink.draw(self, "blanket_sit" if sits else "blanket_lie", maxi(WOOL.find(wool), 0), Vector2.ZERO, 0.7)
		draw_set_transform(Vector2.ZERO)
		if painted:
			return
		var pts: PackedVector2Array
		if sits:
			pts = PackedVector2Array([Vector2(-10 * f, 0), Vector2(-11 * f, -19 - up), Vector2(-3 * f, -25 - up), Vector2(7 * f, -17), Vector2(12 * f, -8), Vector2(13 * f, 1)])
		else:
			pts = PackedVector2Array([Vector2(-25, 2), Vector2(-24, -5), Vector2(-14, -8 - up), Vector2(0, -10 - up), Vector2(10, -8 - up), Vector2(14, -2), Vector2(14, 2)])
			for i in pts.size():
				pts[i].x *= f
		draw_colored_polygon(pts, wool)
		draw_polyline(pts, Color(0.07, 0.05, 0.09, 0.8), 1.4, true)
		draw_line(pts[1].lerp(pts[pts.size() - 1], 0.3) + Vector2(0, -2), pts[2].lerp(pts[pts.size() - 2], 0.6), wool.lightened(0.3), 1.6, true)

## What Birdie sleeps on.
class NapBox extends Node2D:
	func _ready() -> void:
		z_index = -1
		position.x = -3.0 * (get_parent() as Actor).facing

	func _draw() -> void:
		if SpriteLib.draw_thing(self, "nap_box"):
			return
		draw_rect(Rect2(-14, -14, 28, 15), Color(0.07, 0.05, 0.09))
		draw_rect(Rect2(-13, -13, 26, 13), Color(0.70, 0.50, 0.30))

## A meatloaf in foil, or a wrench, on its way through the air.
class Gift extends Node2D:
	var foil := true

	func _draw() -> void:
		if Painted.Ink.draw(self, "gift_foil" if foil else "gift_spanner", 0, Painted.Ink.UP):
			return
		var ink := Color(0.07, 0.05, 0.09)
		if foil:
			draw_rect(Rect2(-10, -6, 20, 12), ink)
			draw_rect(Rect2(-9, -5, 18, 10), Color(0.80, 0.83, 0.88))
			draw_line(Vector2(-8, 2), Vector2(4, -4), Color(1, 1, 1, 0.8), 1.6, true)
		else:
			draw_line(Vector2(-10, 0), Vector2(8, 0), ink, 6.0, true)
			draw_line(Vector2(-10, 0), Vector2(8, 0), Color(0.62, 0.65, 0.72), 3.6, true)
			draw_arc(Vector2(11, 0), 4.6, 0.7, TAU - 0.7, 12, Color(0.62, 0.65, 0.72), 3.2, true)

## The words of an address: they hang under its lamp in the row at the top of the screen. A child of hud.bulbs.
class RollWords extends Control:
	const W := 210.0
	var hud: Node
	var left := 0.0
	var x := 0.0
	var box: VBoxContainer

	func put(n: int, who: String, text: String, secs: float, loud: bool) -> void:
		clear()
		mouse_filter = Control.MOUSE_FILTER_IGNORE
		left = secs
		x = hud.bulbs.size.x * 0.5 + 14.0 * (n - 6.5)
		box = UIKit.vbox(-1)
		box.mouse_filter = Control.MOUSE_FILTER_IGNORE
		box.add_child(UIKit.outlined(UIKit.label(who, UIKit.MUSTARD, 9, HORIZONTAL_ALIGNMENT_CENTER), 4))
		var l := UIKit.outlined(UIKit.wrap_label(text, W, UIKit.CREAM), 5)
		l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		if loud:
			l.add_theme_font_size_override("font_size", UIKit.base_size() + 9)
		box.add_child(l)
		add_child(box)
		box.position = Vector2(x - W * 0.5, 14)
		box.size = Vector2(W, 0)
		queue_redraw()

	func clear() -> void:
		left = 0.0
		if box != null and is_instance_valid(box):
			box.queue_free()
		box = null
		hud.bulbs_words = 0.0
		queue_redraw()

	func _process(dt: float) -> void:
		if box == null:
			return
		left -= dt
		if left <= 0.0:
			clear()
			return
		box.modulate.a = clampf(left / 0.2, 0.0, 1.0)
		hud.bulbs_words = box.size.y

	func _draw() -> void:
		if box != null:
			draw_line(Vector2(x, 12), Vector2(x, 17), UIKit.MUSTARD, 1.4, true)
