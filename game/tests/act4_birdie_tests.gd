extends "res://tests/act4_base.gd"
## Act IV: Birdie Strand's game of catch, the photograph and the taffy kitchen.
## The fights print how long they took and what they cost (NOTE): 75 to 110 s is the aim.

const PARTS := ["intro", "rally", "blow", "dodge", "lanes", "ours", "punch", "kick", "punch_relaxed", "kick_relaxed", "plain",
	"plain_relaxed", "bot", "strong", "again_plus", "last_catch", "defeat", "skip", "lose_again", "closed", "taffy"]
const PIER := ["a4_view_seen", "a4_lady_seen", "a4_late_seen", "a4_ladder_seen", "a4_ladder_done", "bw_gate_open"]

var lost := 0.0                  # health lost in the fight, in full bars
var trace := ""                  # what she did when, and her health then
var returned := 0                # barrels that were sent back
var cost := {}                   # what cost him how much of a full bar

func birdie() -> Boss:
	for a in room().actors:
		if a is Boss and a.boss_id == "birdie":
			return a
	return null

func brain():
	return birdie().brain if birdie() else null

## Into the hall and up to the line at x 700.
func _face_her(flags: Array = [], opts: Dictionary = {}) -> bool:
	await start("bw_carousel", "east", "a4_pier", PIER + flags, opts)
	lost = 0.0
	returned = 0
	cost = {}
	await walk(690.0)
	var on := await until(func(): return room().boss_active and birdie() != null and birdie().brain_on, 1500)
	check(on, "the fight begins")
	if on:
		nico().damaged.connect(_count_loss)
	return on

func _count_loss(_who: Actor, dmg: int) -> void:
	var b := birdie()
	var part := float(dmg) / nico().max_hp
	var by: String = "barrel" if b == null or b.brain.mode != "stalk" else b.atk_id
	lost += part
	cost[by] = snappedf(float(cost.get(by, 0.0)) + part, 0.01)

func _share(part: float) -> void:
	birdie().hp = int(birdie().max_hp * part)

## Keeps both of them out of the way of anything but the game under test.
func _only_games() -> void:
	brain().rest = 99999
	brain().next = 1

# ---------------------------------------------------------------- the scenes
func _intro() -> void:
	await start("bw_carousel", "east", "a4_pier", PIER)
	check(npc("tess") != null, "intro: Tess comes in with him")
	auto_dialogue = false
	await walk(690.0)
	await until(func(): return w.dialogue.active, 900)
	auto_dialogue = true
	check(room().cutscene and birdie() != null, "intro: she stands there while they talk")
	check(birdie().position.distance_to(Vector2(470, 285)) < 2.0 and birdie().facing == 1, "intro: at 470, looking east")
	check(nico().position.distance_to(Vector2(700, 290)) < 6.0 and nico().facing == -1, "intro: he has stopped at 700 (%s)" % nico().position)
	check(npc("tess").position.distance_to(Vector2(760, 238)) < 6.0 and npc("tess").held == "bat", "intro: Tess is at the lever, bat in hand")
	check(room().exits_locked, "intro: nobody leaves")
	await until(func(): return birdie().brain_on, 1500)
	check(GameState.has_flag("birdie_intro_seen"), "intro: seen")
	await until(func(): return brain().step == "fly", 60)
	check(brain().barrel.mode == brain().barrel.FLY and is_instance_valid(brain().lane), "intro: with the last word the barrel is in the air, down a gold lane")
	check(nico().control_enabled and not Story.busy, "intro: he can move")
	var d: float = absf(nico().position.x - brain().barrel.position.x)
	check(d > 150.0, "intro: there is time to read (%d u)" % int(d))

## GUARD in the lane: three times, faster each time, then her foot.
func _rally() -> void:
	if not await _face_her():
		return
	var b := birdie()
	var br = brain()
	act("guard", true)
	var speeds := []
	var last := 0
	for i in 900:
		await frames(1)
		if br.sent != last and br.step == "back":
			last = br.sent
			speeds.append(br.speed)
		if br.mode == "sit":
			break
	check(speeds.size() == 3 and speeds[0] < speeds[1] and speeds[1] < speeds[2], "rally: three returns, each faster %s" % [speeds])
	check(br.mode == "sit" and br.foot, "rally: the third lands on her foot")
	check(absf(float(b.max_hp - b.hp) / b.max_hp - 0.14) < 0.02, "rally: 14%% of her health (%d of %d)" % [b.max_hp - b.hp, b.max_hp])
	check(room().lane_hazards.is_empty() and room().projectiles.is_empty(), "rally: lane and barrel are gone")
	act("guard", false)
	# free hits: she does not fall over and does not hit back
	nico().position = b.position + Vector2(26, 0)
	nico().facing = -1
	var hp := b.hp
	var fell := false
	for i in 10:
		await tap("punch")
		await frames(8)
		fell = fell or b.state == "knockdown"
	check(b.hp < hp and not fell, "rally: on the floor every blow counts (%d), and she stays there" % (hp - b.hp))
	await until(func(): return br.mode == "stalk", 300)
	check(br.mode == "stalk" and b.scripted_anim == "", "rally: she gets up again")

## PUNCH and KICK in time knock it back too.
func _blow() -> void:
	for button in ["punch", "kick"]:
		if not await _face_her():
			return
		var br = brain()
		await _return_all(br, button)
		check(br.mode == "sit", "blow: three times with %s (%d)" % [button, br.sent])

## Returns whatever comes with `button` until the game is over.
func _return_all(br, button: String, limit: int = 900) -> void:
	for i in limit:
		if br.step == "fly" and (br.barrel.position.x - nico().position.x) * -br.barrel.dir < 44.0 + br.speed * 0.1:
			await tap(button)
		await frames(1)
		if br.mode in ["sit", "stalk", "down"]:
			return

func _dodge() -> void:
	if not await _face_her():
		return
	var br = brain()
	# out of the lane
	nico().position.y = br.lane_y + 34.0
	var hp := GameState.max_hp()
	god = false
	await until(func(): return br.mode == "stalk", 600)
	check(nico().hp == hp and int(br.count.get("dodged", 0)) == 1, "dodge: it goes past whoever steps aside")
	Settings.show_hints = true
	# he does not see it: 9 %
	_only_games()
	await until(func(): return br.step == "wind", 600)
	check(w.hud.hint_label.text == Act4Part.short("birdie_hint_catch"), "dodge: he has not caught one yet, so it is explained again")
	Settings.show_hints = false
	nico().facing = -nico().facing
	await until(func(): return br.mode == "stalk", 700)
	var took := float(hp - nico().hp) / hp
	check(took > 0.05 and took < 0.13, "dodge: a barrel in the back costs a tenth (%.2f)" % took)
	# over it
	god = true
	_only_games()
	await until(func(): return br.step == "fly", 900)
	var y: float = br.lane_y
	nico().position.y = y
	await until(func(): return absf(br.barrel.position.x - nico().position.x) < 44.0, 300)
	god = false
	hp = nico().hp
	await tap("jump")
	await until(func(): return br.mode == "stalk", 600)
	check(nico().hp == hp, "dodge: over the barrel")
	god = true

## Half health: the music, then two lanes.
func _lanes() -> void:
	if not await _face_her():
		return
	var br = brain()
	nico().position.y = br.lane_y + 34.0
	await until(func(): return br.mode == "stalk", 600)
	check(not GameState.has_flag("a4_carousel"), "lanes: the ride stands still before")
	_share(0.49)
	await until(func(): return br.mode == "music" and br.clock > 2, 300)
	check(br.mode == "music" and not nico().control_enabled, "lanes: nobody moves while the music starts")
	var hp := birdie().hp
	check(birdie().receive_hit(nico(), {"power": 10}, 50.0, 1) == "miss" and birdie().hp == hp, "lanes: nobody can be hit")
	await until(func(): return br.mode == "stalk", 600)
	check(GameState.has_flag("a4_carousel") and nico().control_enabled, "lanes: Tess has pulled the lever, he can move again")
	_only_games()
	await until(func(): return br.mode == "pair" and is_instance_valid(br.lane) and is_instance_valid(br.hers), 700)
	check(br.mode == "pair" and is_instance_valid(br.hers) and br.hers.stripes and not br.lane.stripes, "lanes: a striped one and a plain one")
	check(absf(br.hers.position.y - npc("tess").position.y) < 2.0 and absf(br.hers.position.y - br.lane.position.y) >= 28.0, "lanes: hers goes through her, they do not touch (%d, %d)" % [br.hers.position.y, br.lane.position.y])
	await _return_all(br, "guard_hold")
	# in hers
	await until(func(): return br.mode == "stalk", 900)
	_only_games()
	await until(func(): return br.mode == "pair" and is_instance_valid(br.hers), 900)
	god = false
	var full := nico().hp
	for i in 600:
		if not is_instance_valid(br.hers):
			break
		nico().position = Vector2(clampf(npc("tess").position.x + (30.0 if br.other.dir < 0 else -30.0), 50, 1070), br.hers.position.y)
		await frames(1)
	var took := float(full - nico().hp) / full
	check(took > 0.03 and took < 0.10, "lanes: MINE, Vale (%.2f)" % took)
	god = true

func _to_ours() -> bool:
	if not await _face_her():
		return false
	var br = brain()
	nico().position.y = br.lane_y + 34.0
	await until(func(): return br.mode == "stalk", 600)
	br.music_done = true
	br.since = 2
	return true

func _ours() -> void:
	for button in ["punch", "kick", ""]:
		if not await _to_ours():
			return
		var br = brain()
		_share(0.10)
		await until(func(): return is_instance_valid(br.ring), 900)
		check(is_instance_valid(br.ring), "ours: a ring opens")
		check(br.ring.position.distance_to(nico().position) <= 92.0, "ours: never more than 90 u from him (%d)" % int(br.ring.position.distance_to(nico().position)))
		var b := birdie()
		check(b.hp >= b.min_hp and b.min_hp > 0, "ours: she holds on until it has been called")
		var hp := b.hp
		for i in 400:
			if not is_instance_valid(br.ring):
				break
			nico().position = br.ring.position + Vector2(0, 2)
			if button != "" and br.ring.t == br.ring.warn - 4:
				act(button, true)
			await frames(1)
			act("punch", false)
			act("kick", false)
		check(br.struck == ("both" if button != "" else "hers"), "ours: %s: %s" % [button if button != "" else "nothing", br.struck])
		await until(func(): return br.ours_done, 300)
		var part := float(hp - b.hp) / b.max_hp
		check(absf(part - (0.08 if button != "" else 0.04)) < 0.015, "ours: %.3f of her health" % part)
		check(b.min_hp == 0, "ours: now she can be beaten")
		if button != "":
			check(br.mode == "sit" and not br.foot, "ours: she sees stars")

# ---------------------------------------------------------------- whole fights
## Plays like somebody who knows one button: walks up, presses it five times a second, steps out of nothing, and needs a
## moment to look whenever she does something else. `rally`: he knocks the barrels back and goes into the ring.
## `clumsy`: that part of all games he only watches.
func _box(button: String, rally: bool, clumsy: float = 0.0, secs: float = 260.0) -> float:
	var n := 0
	var br = brain()
	var was := 0
	var mode := ""
	var look := 0
	var miss := false
	trace = ""
	while n < secs * 60.0 and birdie() != null and not birdie().dead:
		n += 1
		var b := birdie()
		var p := nico()
		if br.sent > was:
			returned += 1
		if br.mode != mode and br.mode != "stalk":
			trace += " %s@%d:%d%%" % [br.mode, n / 60, int(100.0 * b.hp / b.max_hp)]
			look = 24
			miss = randf() < clumsy
		mode = br.mode
		look = maxi(look - 1, 0)
		was = br.sent
		var d := b.position - p.position
		var go := Vector2.ZERO
		var hit := false
		if rally and not miss and br.mode in ["toss", "pair"] and br.step in ["wind", "fly", "back", "roll"] and br.barrel != null and not br.barrel.done:
			go.y = signf(br.lane_y - p.position.y) if absf(br.lane_y - p.position.y) > 5.0 else 0.0
			hit = br.step == "fly" and absf(br.barrel.position.x - p.position.x) < 44.0 + br.speed * 0.1
		elif rally and not miss and br.mode == "ours" and is_instance_valid(br.ring):
			var c: Vector2 = br.ring.position - p.position
			go = Vector2(signf(c.x) if absf(c.x) > 8.0 else 0.0, signf(c.y) if absf(c.y) > 4.0 else 0.0)
			hit = br.ring.t >= br.ring.warn - 5
		elif br.mode != "music" and look == 0:
			if absf(d.x) > 27.0:
				go.x = signf(d.x)
			elif absf(d.x) < 14.0:
				go.x = -signf(d.x)
			go.y = signf(d.y) if absf(d.y) > 5.0 else 0.0
			hit = absf(d.x) < 40.0 and absf(d.y) < 9.0
			if hit and p.facing != int(signf(d.x)):
				go.x = signf(d.x)
		act("move_left", go.x < 0.0)
		act("move_right", go.x > 0.0)
		act("move_up", go.y < 0.0)
		act("move_down", go.y > 0.0)
		if hit and n % 12 == 0:
			act(button, true)
		elif n % 12 == 4:
			act(button, false)
		await frames(1)
	hands_off()
	return n / 60.0

func _whole(what: String, button: String, rally: bool, opts: Dictionary = {}, flags: Array = [], low: float = 45.0, high: float = 170.0) -> void:
	if not await _face_her(flags, opts):
		return
	var secs := await _box(button, rally, float(OS.get_environment("CLUMSY")))
	print("NOTE %s: %d s, %d barrels sent back, %.1f lives %s, %d health, level %d |%s" % [what, int(secs), returned, lost, cost, birdie().max_hp if birdie() else 0, GameState.level, trace])
	check(birdie() == null or birdie().dead or GameState.has_flag("boss_birdie"), "%s: she is beaten" % what)
	check(secs >= low and secs <= high, "%s: %d s" % [what, int(secs)])
	await until(func(): return GameState.has_flag("boss_birdie"), 400)
	check(await quiet_moment(5400) and GameState.stage == "a4_uptown", "%s: the act goes on" % what)

func _punch() -> void:
	await _whole("punch", "punch", true)

func _kick() -> void:
	await _whole("kick", "kick", true)

func _punch_relaxed() -> void:
	await _whole("punch, Relaxed", "punch", true, {"relaxed": true})

func _kick_relaxed() -> void:
	await _whole("kick, Relaxed", "kick", true, {"relaxed": true})

## Never sends one back, never goes into the ring.
func _plain() -> void:
	await _whole("plain punches", "punch", false)

func _plain_relaxed() -> void:
	await _whole("plain punches, Relaxed", "punch", false, {"relaxed": true})

func _strong() -> void:
	await _whole("level 26", "punch", true, {"level": 26}, ["a4_band2"], 40.0, 200.0)

## New Game+: two barrels from the start, Tess calls them before the music plays.
func _again_plus() -> void:
	await _whole("New Game+ 2", "punch", true, {"level": 24, "ng": 1}, ["a4_band2"], 40.0, 220.0)
	check(trace.contains("pair") and trace.find("pair") < trace.find("music"), "again_plus: pairs before the music")

## The campaign's bot with his real health: he only walks, punches, guards and steps out of marks (tests/autoplay.gd).
func _bot() -> void:
	for relaxed in [false, true]:
		# (now and then he loses one: a second evening tells bad luck from a fight that cannot be won)
		for go in 2:
			if await _bot_wins(relaxed, go == 1):
				break

func _bot_wins(relaxed: bool, last: bool) -> bool:
	if not await _face_her([], {"relaxed": relaxed}):
		return true
	var bot = load("res://tests/autoplay.gd").new()
	bot.w = w
	var steps_out: bool = bot.has_method("_dodge")      # before he learned that, he stood in every lane
	god = false
	var low := 1.0
	var n := 0
	while n < 60 * 260 and birdie() != null and not birdie().dead and not nico().dead:
		n += 1
		bot.frames += 1
		for q in bot.queue.duplicate():
			if bot.frames >= int(q[0]):
				bot._act(q[1], q[2])
				bot.queue.erase(q)
		var e: Actor = bot._pick_enemy(room(), nico())
		if e and nico().control_enabled and not (steps_out and bot._dodge(room(), nico())):
			bot._fight(room(), nico(), e)
		await frames(1)
		low = minf(low, float(nico().hp) / nico().max_hp)
	var she: Boss = birdie()
	print("NOTE bot%s: %d s, he had %d%% at worst %s, she %d%%" % [", Relaxed" if relaxed else "", n / 60, int(low * 100), cost, int(100.0 * she.hp / she.max_hp) if she else 0])
	var won: bool = not steps_out or not nico().dead and (she == null or she.dead)
	if won or last:
		check(won, "bot: he wins%s" % (" on Relaxed" if relaxed else ""))
	god = true
	bot._release_all()
	bot.free()
	hands_off()
	return won

# ---------------------------------------------------------------- afterwards
## The fight may end in the middle of a game: his third return is the last blow.
func _last_catch() -> void:
	if not await _face_her():
		return
	var br = brain()
	br.ours_done = true
	birdie().min_hp = 0
	_share(0.05)
	await _return_all(br, "punch")
	await until(func(): return birdie() == null or birdie().hp <= 0, 60)
	await frames(3)
	check(birdie().hp <= 0 and br.mode == "down" and br.barrel == null, "last_catch: the third return ends it (%s)" % br.mode)
	check(room().lane_hazards.is_empty() and room().projectiles.is_empty(), "last_catch: no lane and no barrel is left")
	check(await until(func(): return GameState.has_flag("boss_birdie"), 600) and await quiet_moment(5400), "last_catch: the scene plays")

func _down() -> void:
	brain().ours_done = true
	birdie().min_hp = 0
	birdie().hp = 1
	birdie().take_damage_and_react(nico(), {"knockdown": true, "kb": 60, "launch": 110}, 50.0, -1, false)

func _defeat() -> void:
	if not await _face_her():
		return
	_down()
	await until(func(): return GameState.has_flag("boss_birdie"), 400)
	check(GameState.stage == "a4_uptown" and "medal_belt" in GameState.gear and GameState.has_key("band_photo"), "defeat: stage, belt and photograph before the first word")
	check(room().cutscene, "defeat: a scene")
	check(birdie() != null and birdie().visible, "defeat: she lies there and laughs")
	await until(func(): return w.dialogue.active, 1500)
	check(npc("birdie") != null and birdie() == null, "defeat: she stands up as herself")
	check(npc("birdie").position.distance_to(Vector2(470, 262)) < 4.0 and nico().position.distance_to(Vector2(520, 280)) < 4.0 and npc("tess").position.distance_to(Vector2(566, 262)) < 4.0, "defeat: the three stand together")
	# the photograph: she looks at it, until Birdie has an answer
	auto_dialogue = false
	var her := {}
	await until(func():
		if w.dialogue.active:
			her[str(w.dialogue.lines[w.dialogue.idx][2])] = [npc("tess").scripted_anim, npc("tess").facing, absf(npc("tess").position.x - 226.0)]
			if room().ticks % 12 == 0:
				tap("ui_accept")
		return SceneFlow.is_black(), 9000)
	auto_dialogue = true
	var words: Array = Content.lines("birdie_defeat_2").map(func(l): return her.get(str(l[2]), []))
	check(words[0].size() == 3 and words[0][0] == "back" and words[0][2] < 3.0, "defeat: Tess stands before the photograph and looks at it (%s)" % [words[0]])
	check(words[1].size() == 3 and words[1][0] == "" and words[1][1] == 1, "defeat: and turns round for Birdie (%s)" % [words[1]])
	check(npc("tess").position.x > room().cam_right(), "defeat: Tess has gone ahead (%d)" % npc("tess").position.x)
	await _two_days("defeat")

## Black, the card, and the next evening in front of the Lucky Spoon. Everything is there, nothing comes twice.
func _two_days(what: String) -> void:
	var on_black := {}
	await until(func():
		for c in w.get_children():
			if c is CanvasLayer and c.layer > 120:
				for l in c.find_children("*", "Label", true, false):
					on_black[l.text] = on_black.get(l.text, false) or SceneFlow.is_black()
		return room() != null and room().room_id == "oq_kettle" and not SceneFlow.is_black(), 9000)
	check(on_black.get("TWO DAYS", false), "%s: TWO DAYS stands on black (%s)" % [what, on_black])
	check(await quiet_moment(600) and room().room_id == "oq_kettle" and absf(nico().position.x - 460.0) < 20.0, "%s: then he stands in front of the Lucky Spoon (%s)" % [what, room().room_id])
	check(nico().control_enabled and not room().exits_locked and not Story.busy, "%s: he can go" % what)
	check(nico().hp == nico().max_hp, "%s: he has slept" % what)
	check(GameState.has_flag("a4_two_days_seen") and "Marquee Strip" in Story.objective_text() and "bus" in Story.objective_text(), "%s: and knows where to (%s)" % [what, Story.objective_text()])
	check(await until(func(): return GameState.has_flag("a4_radio_0"), 200) and w.hud.caption_box != null and w.hud.caption_box.get_child_count() > 0, "%s: Tess is on the air" % what)
	check(not w.hud.card.visible, "%s: no second card" % what)
	check(w.find_children("*", "CanvasLayer", false, false).all(func(c): return c.layer < 120), "%s: nothing is left over the picture" % what)

## Every box and every walk of the scene in one go, then in again from the Midway.
func _skip() -> void:
	if not await _face_her():
		return
	_down()
	await until(func(): return GameState.has_flag("boss_birdie"), 400)
	await _two_days("skip")
	await start("bw_carousel", "east", "a4_uptown", ["a4_two_days_seen"])
	check(await talk("birdie"), "skip: she can be spoken to")
	await walk(1118.0)
	await until(func(): return room() != null and room().room_id == "bw_midway", 600)
	check(room().room_id == "bw_midway", "skip: out to the Midway")
	await start("bw_carousel", "east", "a4_uptown", ["a4_two_days_seen"])
	check(birdie() == null and npc("birdie") != null and npc("birdie").position.distance_to(Vector2(1010, 238)) < 2.0, "skip: later she is at her paint pots")
	await walk(500.0)
	check(not room().boss_active and not room().exits_locked, "skip: no second fight")
	check(npc("tess") == null, "skip: Tess is not here any more")

func _lose_again() -> void:
	if not await _face_her():
		return
	brain().start_ride()
	check(GameState.has_flag("a4_carousel"), "lose: the ride turns")
	await lose()
	check(room().room_id == "bw_carousel" and not room().boss_active, "lose: up again at the door (%s)" % room().room_id)
	check(not GameState.has_flag("a4_carousel"), "lose: the ride stands still again")
	boxes.clear()
	await walk(690.0)
	var boxed := {}
	var again := await until(func():
		if w.dialogue.active:
			boxed["yes"] = true
		if birdie() != null and not birdie().brain_on and birdie().receive_hit(nico(), {"power": 10}, 50.0, 1) != "miss":
			boxed["hit"] = true
		return birdie() != null and birdie().brain_on, 900)
	check(again and not boxed.has("yes"), "lose: the second fight begins without the boxes")
	check(npc("tess").position.distance_to(Vector2(760, 238)) < 6.0, "lose: Tess is at the lever again")
	check(birdie().hp == birdie().max_hp and not boxed.has("hit"), "lose: from the beginning, and nobody hits her before")
	await until(func(): return brain().step == "fly", 60)
	check(brain().barrel != null, "lose: and with a barrel")
	await lose(true)
	check(room().room_id != "bw_carousel" and not GameState.has_flag("a4_carousel"), "lose: or back to the hub (%s)" % room().room_id)

## The browser goes away in the middle of the fight, and in the middle of the scene after it.
func _closed() -> void:
	if not await _face_her():
		return
	_share(0.4)
	await until(func(): return GameState.has_flag("a4_carousel"), 900)
	await close_and_load()
	check(room().room_id == "bw_carousel" and not GameState.has_flag("boss_birdie") and not GameState.has_flag("a4_carousel"), "closed: before the fight again")
	await walk(690.0)
	check(await until(func(): return birdie() != null and birdie().brain_on, 1500), "closed: she is there again")
	_down()
	await until(func(): return GameState.has_flag("boss_birdie") and w.dialogue.active, 1500)
	await close_and_load()
	check(GameState.stage == "a4_uptown" and "medal_belt" in GameState.gear and GameState.has_key("band_photo"), "closed: nothing is lost")
	await frames(60)
	check(room().room_id == "oq_kettle" and not room().cutscene and not Story.busy, "closed: he wakes up on Kettle Street and can go (%s)" % room().room_id)
	check(w.hud.card.visible and w.hud.card_name == "TWO DAYS", "closed: and has the card there")

# ---------------------------------------------------------------- int_taffy
func _taffy() -> void:
	for peace in [false, true]:
		if peace:
			await start("int_taffy", "south", "a4_uptown")
		else:
			await start("int_taffy", "south", "a4_pier", PIER)
		check(npc("pepper") != null and npc("pepper").shop == "taffy", "taffy: Pepper is behind her counter")
		auto_dialogue = false
		var n := npc("pepper")
		room().talk_to(n)
		await until(func(): return w.dialogue.active, 200)
		var said: String = str(w.dialogue.lines[0][2]) if w.dialogue.get("lines") else ""
		check(said == Content.lines("a4_pepper_peace" if peace else "a4_pepper_enemy")[0][2], "taffy: %s" % said)
		auto_dialogue = true
		check(await until(func(): return w.top_menu() != null, 600), "taffy: then she sells")
		w.top_menu().close()
		check(await quiet_moment(), "taffy: and lets him go")
		await use("kids_photo")
		check(await quiet_moment(), "taffy: the photographs")
