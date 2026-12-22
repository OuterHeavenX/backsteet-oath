extends Act4Part
## Birdie Strand's fight on the carousel, the photograph, the taffy kitchen. Called by act4.gd; the words are in
## tools/content/act4/text_*.py, the plan is docs/ACT_FOUR.md, how scenes are made is in README.md beside this file.
## What she does in the fight is in boss_birdie.gd.
##
## Cousin Pepper's kitchen: her row of CHAT, then her shop. The rest of it is data.

const LEVER := Vector2(760, 238)
const HALF_DARK := 0.72
const NEXT_EVENING := ["oq_kettle", "door:diner"]      # where the second evening begins (velvet.gd, _kettle)
const DateThings := preload("res://scripts/act4/date_things.gd")      # words on black

func enter(room: Node) -> void:
	if room.room_id != "bw_carousel":
		return
	if room.vis and room.vis.life and not has("a4_lights_done"):
		room.vis.life.set_spin("carousel", 0.0, 0.01)      # it stands still until somebody pulls the lever
	if GameState.stage == "a4_pier" and not has("boss_birdie"):
		bat(room)
		flag("a4_carousel", false)
		if room.vis:
			room.vis.refresh_state()
			room.vis.set_darkness(HALF_DARK, 0.01)

## A lost fight starts from the beginning, and in the beginning the ride stands still.
func defeat(_room: Node, _retrying: bool) -> void:
	if GameState.stage == "a4_pier" and not has("boss_birdie"):
		flag("a4_carousel", false)

# ---------------------------------------------------------------- the taffy kitchen
## She says what she thinks of him and sells to him all the same, in the middle of a fight with her family too.
func talk_pepper(room: Node, npc: NPC) -> bool:
	await Story._chat(npc)
	if valid(room):
		await world.open_shop(npc.shop)
	return true

# ---------------------------------------------------------------- before the fight
func intro_birdie(room: Node, bosses: Array) -> void:
	var b: Boss = bosses[0]
	var p: Player = room.player
	flag("a4_carousel", false)
	save()
	room.set_arena(40.0, 1080.0)
	b.position = Vector2(470, 285)
	b.facing = 1
	b.brain.take_barrel()
	if room.vis:
		room.vis.warm_mood("ride")
	var tess := person(room, "tess", _beside(room))
	tess.mode = "idle"
	tess.talkable = false
	if tess.held == "":
		tess.equip_weapon("bat")
	room.batter = null
	if has("birdie_intro_seen"):
		# a second try: no boxes, she only has to say it. Until then she cannot be hit, and does nothing
		_still(b, true)
		walk(room, tess, LEVER, 120.0)
		await bubbles(room, "birdie_again")
		if valid(room):
			_still(b, false)
		return
	open(room, 585.0)
	Audio.sfx("boss_intro")
	if not await _gather(room, [["nico", Vector2(700, 290)], ["tess", LEVER]]):
		return
	face(p, -1)
	face(tess, -1)
	if not await say(room, "birdie_intro"):
		return
	close(room)

func _beside(room: Node) -> Vector2:
	var t: NPC = room.find_npc("tess")
	return t.position if t else room.clamp_ground(room.player.position + Vector2(36, -10))

func _still(b: Boss, on: bool) -> void:
	b.set_meta("scripted_freeze", on)
	b.frozen = on
	b.invuln = 12

# ---------------------------------------------------------------- after it
func beaten_birdie(room: Node) -> void:
	var p: Player = room.player
	# everything is given and saved before the first word
	GameState.defeat_boss("birdie")
	GameState.give_gear("medal_belt")
	GameState.give_key("band_photo")
	GameState.set_stage("a4_uptown")
	flag("a4_carousel")
	var b := _body(room)
	var at: Vector2 = b.position if b else Vector2(470, 270)
	open(room, at.x)
	# whoever closes the game in the middle of this wakes up at the beginning of the next evening
	var here := [GameState.room, GameState.spawn]
	GameState.room = NEXT_EVENING[0]
	GameState.spawn = NEXT_EVENING[1]
	save()
	GameState.room = here[0]
	GameState.spawn = here[1]
	if p.state in ["guard", "attack", "walk", "run"]:
		p.set_state("idle")
	Audio.play_music("boardwalk", 1.2)
	if room.vis:
		room.vis.set_darkness(1.0, 1.0)
		if room.vis.life:
			room.vis.life.set_spin("carousel", 0.0, 4.0)
	# she lies on her back and laughs until the medals ring
	bubbles(room, "birdie_down", {"birdie": b} if b else {})
	for i in 5:
		Audio.sfx("cash")
		if b and is_instance_valid(b):
			b.position.y += 1.0 if i % 2 == 0 else -1.0
		if not await wait(room, 0.42):
			return
	var tess := person(room, "tess", _beside(room), {"talk": false})
	tess.held = ""
	tess.weapon_spr.visible = false
	tess.mode = "idle"
	# a hand up, and she nearly pulls him over
	var side := 1 if p.position.x >= at.x else -1
	if not await _gather(room, [["nico", room.clamp_ground(at + Vector2(side * 26.0, 3.0))]]):
		return
	face(p, -side)
	pose(p, "offer")
	if not await wait(room, 0.5):
		return
	var birdie := _get_up(room, b, at, side)
	pose(p, "")
	Audio.sfx("grab")
	if not await walk(room, p, room.clamp_ground(at + Vector2(side * 12.0, 5.0)), 150.0, "run"):
		return
	if not await wait(room, 0.3):
		return
	room.focus_camera(515.0, 1.15)
	if not await _gather(room, [["birdie", Vector2(470, 262)], ["nico", Vector2(520, 280)], ["tess", Vector2(566, 262)]]):
		return
	face(birdie, 1)
	face(p, -1)
	face(tess, -1)
	if not await say(room, "birdie_defeat_1"):
		return

	# the wall: the belt, and what hung behind it
	room.focus_camera(254.0, 1.3)
	if not await _gather(room, [["birdie", Vector2(250, 240)], ["nico", Vector2(318, 262)], ["tess", Vector2(190, 244)]]):
		return
	face(birdie, -1)
	face(p, -1)
	face(tess, 1)
	pose(birdie, "look_up")
	if not await wait(room, 0.7):
		return
	Audio.sfx("grab")
	if room.vis:
		room.vis.refresh_state()          # the nail is bare, the photograph whole (boss_birdie is set)
	if not await walk(room, birdie, Vector2(292, 254), 60.0):
		return
	pose(birdie, "offer")
	toast("a4_got_belt", UIKit.MUSTARD)
	Audio.sfx("cash_big")
	walk(room, tess, Vector2(226, 236), 40.0)      # she has not heard a word of that
	if not await bubbles(room, "birdie_belt"):
		return
	pose(birdie, "")
	pose(tess, "back")                # right before the photograph; she turns round when Birdie answers
	if not await wait(room, 2.0):
		return
	if not await say(room, "birdie_defeat_2"):
		return
	pose(tess, "")
	face(tess, 1)
	# from the hook beside the frame: rose satin, under tissue paper
	if not await walk(room, birdie, Vector2(256, 241), 60.0):
		return
	face_each_other(birdie, tess)
	pose(birdie, "offer")
	pose(tess, "offer")
	Jacket.over(tess)
	Audio.sfx("pickup")
	if not await wait(room, 3.0):
		return
	pose(birdie, "")
	pose(tess, "")
	face(tess, 1)
	if not await say(room, "birdie_defeat_3"):
		return
	# a small print of the same picture was stuck behind the frame
	if not await walk(room, birdie, Vector2(290, 254), 70.0):
		return
	face_each_other(birdie, p)
	pose(birdie, "offer")
	toast("a4_got_photo", UIKit.MUSTARD)
	Audio.sfx("pickup")
	if not await wait(room, 0.9):
		return
	pose(birdie, "")
	await _goodbye(room, birdie, tess)

## Tess goes out by the east door, the jacket over her arm. Birdie sees her off, and then she is off to the organ: that is the
## end of the evening.
func _goodbye(room: Node, birdie: NPC, tess: NPC) -> void:
	room.focus_camera(400.0, 1.0)
	walk(room, tess, Vector2(room.width - 14.0, 262.0), 92.0)
	face(room.player, 1)
	face(birdie, 1)
	if not await bubbles(room, "birdie_defeat_end"):
		return
	walk(room, birdie, Vector2(872, 240), 84.0)
	if await wait(room, 0.7):
		await _two_days(room)

## Black. Two knocks on the lid, and it breathes; the card; and the next evening begins in front of the Lucky Spoon.
func _two_days(room: Node) -> void:
	flag("a4_two_days_seen")
	Audio.stop_music(1.6)
	await SceneFlow.fade_out(1.5)
	if not valid(room):
		return
	for i in 2:
		Audio.sfx("block")
		if not await wait(room, 0.34):
			return
	Audio.sfx("organ_wheeze", -8.0)
	if not await wait(room, 0.8):
		return
	var sheet := DateThings.Sheet.new(125)            # above the black
	world.add_child(sheet)
	var title := DateThings.Title.new(short("hud a4_two_days"))
	sheet.put(title)
	create_tween().tween_property(title, "modulate:a", 1.0, 0.5)
	GameState.hp = GameState.max_hp()                 # two nights' sleep
	var street := await go(NEXT_EVENING[0], NEXT_EVENING[1], 0.0)
	if street == null:
		if is_instance_valid(sheet):
			sheet.queue_free()
		return
	open(street)
	await wait(street, 2.4)
	if is_instance_valid(sheet):
		create_tween().tween_property(title, "modulate:a", 0.0, 0.5)
		sheet.get_tree().create_timer(0.6).timeout.connect(sheet.queue_free)
	Audio.sfx("door", -8.0)
	await dark(false, 1.2)
	if valid(street):
		close(street)
		stage("a4_uptown")            # says where to go now, and saves

## She stays where she fell: without this the body would blink and go.
func _body(room: Node) -> Boss:
	for a in room.actors:
		if a is Boss and a.boss_id == "birdie":
			a.set_meta("scripted_freeze", true)
			a.frozen = true
			a.visible = true
			return a
	return null

func _get_up(room: Node, b: Boss, at: Vector2, look: int) -> NPC:
	if b and is_instance_valid(b):
		room.remove_actor(b)
	var n := person(room, "birdie", room.clamp_ground(at), {"talk": true, "facing": look})
	n.facing = look
	room.spawn_fx("dust", at, 0.0)
	return n

## Several people walk at once, each as fast as the way is long, so that nobody waits for the last one.
func _gather(room: Node, places: Array) -> bool:
	var left := [places.size()]
	for pl in places:
		_one(room, pl[0], pl[1], left)
	await until(room, func(): return left[0] <= 0, 5.0)
	return valid(room)

func _one(room: Node, who: String, to: Vector2, left: Array) -> void:
	var a := figure(room, who)
	if a != null:
		var v := clampf(a.position.distance_to(to) / 1.8, 64.0, 230.0)
		await walk(room, a, to, v, "run" if v > 125.0 else "walk")
	left[0] -= 1

## The rose satin jacket over Tess's arm. A thing of its own (tools/scenery/things/pier.py): she never wears it tonight.
class Jacket extends Node2D:
	const Painted := preload("res://scripts/act4/stall_things.gd")
	var who: Actor
	var _was := 0.0
	var _t := 0.0

	static func over(a: Actor) -> void:
		var j := Jacket.new()
		j.who = a
		a.add_child(j)

	func _process(dt: float) -> void:
		position = Vector2(who.facing * 9.0, -who.z - 24.0)
		scale.x = float(who.facing)
		var goes := absf(who.position.x - _was) > 0.05          # satin swings with every step
		_was = who.position.x
		_t = _t + dt if goes else 0.0
		rotation = lerpf(rotation, scale.x * (0.05 + 0.08 * sin(_t * 9.0)) if goes else 0.0, minf(1.0, dt * 10.0))

	func _draw() -> void:
		if Painted.Ink.draw(self, "rose_jacket", 0, Painted.Ink.UP, 0.6):
			return
		var rose := Color(0.85, 0.42, 0.55)
		draw_colored_polygon(PackedVector2Array([Vector2(-7, -3), Vector2(6, -4), Vector2(8, 1), Vector2(6, 13), Vector2(-1, 15), Vector2(-6, 11)]), rose.darkened(0.45))
		draw_colored_polygon(PackedVector2Array([Vector2(-6, -2), Vector2(5, -3), Vector2(7, 1), Vector2(5, 12), Vector2(-1, 14), Vector2(-5, 10)]), rose)
		draw_line(Vector2(-2, 0), Vector2(-2, 12), rose.lightened(0.35), 1.2)
		draw_line(Vector2(3, 0), Vector2(3, 10), rose.darkened(0.2), 1.0)
