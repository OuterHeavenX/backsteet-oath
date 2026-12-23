extends "res://tests/act4_base.gd"
## What Act IV changed in the machinery of the whole game, tried in the rooms of the first three acts.

const PARTS := ["juggle", "finish", "sound", "words", "rooms", "epilogue", "corner", "standstill", "offline", "far_file", "cut_short", "picture", "states", "lights_out", "edges",
	"same_names"]

func _thug(hp: int, away: float = 26.0, id: String = "dogs_brawler") -> Enemy:
	var e := dummy(nico().position.x + away, nico().position.y, id)
	e.hp = hp
	e.guard_chance = 0.0
	e.react = 9999
	nico().facing = 1
	return e

## How a man with no health left goes down when nobody stops hitting him: [blows that landed, ticks in the air, highest point].
func _keep_hitting(e: Enemy, atk: String, every: int) -> Array:
	var landed := [0]
	e.damaged.connect(func(_a, _d): landed[0] += 1)
	var t := 0
	var top := 0.0
	while is_instance_valid(e) and not e.dead and t < 900:
		if t % every == 0:
			nico().position = Vector2(e.position.x - 22.0, e.position.y)
			nico().z = 0.0
			nico().facing = 1
			nico().set_state("idle")
			nico().start_attack(atk)
		await frames(1)
		t += 1
		if is_instance_valid(e):
			top = maxf(top, e.z)
	return [landed[0], t, top]

func _juggle() -> void:
	await start("oq_brickrow", "x:700", "act2", [], {"level": 20})
	for atk in ["punch_a", "kick", "rising_kick", "hurricane_kick", "dragon_uppercut", "shoulder"]:
		var got := await _keep_hitting(_thug(1), atk, 14)
		print("NOTE juggle %s: %s" % [atk, got])
		check(got[1] < 240, "%s: he comes down (%s)" % [atk, got])
		await frames(20)
	nico().equip_weapon("bat")
	var e := _thug(1)
	var got2 := await _keep_hitting(e, "swing_long", 16)
	print("NOTE juggle bat: ", got2)
	check(got2[1] < 240 and got2[0] >= 2, "the bat still catches him in the air (%s)" % [got2])

## Every finishing move of level 20 against a man who falls at its first blow: how many of its blows still land.
func _finish() -> void:
	await start("oq_brickrow", "x:700", "act2", [], {"level": 20})
	for atk in Content.attacks:
		var d: Dictionary = Content.attack(atk)
		if atk.begins_with("e_") or not (d.get("multi", false) or d.has("hits")) or atk.get_slice("_", 0) in ["duke", "otto", "rook", "jett", "sabine", "pike", "lou", "kowal", "birdie", "quill", "tuck", "crisp", "nc"]:      # moves of bosses and of the crews' hats, never his
			continue
		var res := []
		for hp in [100000, 1]:
			var e := _thug(hp)
			if hp > 1:
				e.max_hp = hp
			var n := [0]
			var top := 0.0
			e.damaged.connect(func(_a, _d): n[0] += 1)
			nico().position = Vector2(700, 290)
			nico().facing = 1
			nico().vel = Vector2.ZERO
			e.position = Vector2(722, 290)
			nico().set_state("idle")
			nico().start_attack(atk)
			for i in 110:
				await frames(1)
				if is_instance_valid(e):
					top = maxf(top, e.z)
			res.append([n[0], int(top)])
			if is_instance_valid(e):
				room().remove_actor(e)
			await frames(5)
		print("NOTE %s hits=%s alive %s, beaten %s" % [atk, d.get("hits", 1), res[0], res[1]])
		if res[0][0] > 0:
			check(res[1][0] >= mini(res[0][0], 3), "%s: its blows reach a falling man" % atk)
	# a man in armour dies of a blow that would not have moved him: thrown up like anybody else
	var a := _thug(1)
	a.armor_light = true
	a.start_attack("e_heavy_punch")
	await frames(3)
	a.receive_hit(nico(), {"power": 5, "launch": 200}, 20.0, 1)
	print("NOTE armour: state %s spent %d vz %.0f" % [a.state, a.spent_hits, a.vz])
	check(a.spent_hits == 0, "the blow that ends him is not counted as one after the end")

func _sound() -> void:
	await start("oq_kettle", "x:900", "act2")
	Audio.unlocked = true
	Audio.play_ambient("street_loop")
	Audio.hush_ambient(true, 1.0)
	await frames(20)
	w._load_room("oq_brickrow", "west")
	await frames(120)
	check(Audio._ambient.volume_db > -11.0, "the next street is not silent because the last scene was (%.0f dB)" % Audio._ambient.volume_db)
	Audio.play_music("old_quarter", 0.1)
	await frames(30)
	Audio.music_speed(2.0)
	w._load_room("oq_brickrow", "west")
	await frames(10)
	check(Audio.current_music() != "" and is_equal_approx(Audio._active_music.pitch_scale, 1.0), "the same piece in the next room is not in a hurry any more (%.1f)" % Audio._active_music.pitch_scale)
	Audio.hold_music(true)
	w._load_room("oq_kettle", "west")
	await frames(10)
	check(not Audio._active_music.stream_paused, "music that stood still plays again in the next room")

func _words() -> void:
	await start("oq_kettle", "x:900", "act2")
	var who := []
	for i in 3:
		who.append(_thug(100, 40.0 + 30 * i))
		room().call_out(who[i], "One.", 3.0)
	await frames(3)
	room().call_out(who[0], "Two.", 3.0)
	await frames(3)
	var texts: Array = room().bubbles.filter(func(b): return is_instance_valid(b) and not b.is_queued_for_deletion()).map(func(b): return b._label.text)
	check("Two." in texts and texts.size() == 3, "a new line takes the place of the speaker's old one, even with three on the screen (%s)" % [texts])

## Every old room, entered and left at once, and left in the middle of a walk, a hug and a stroll.
func _rooms() -> void:
	await start("oq_kettle", "x:900", "act2")
	for id in Content.rooms:
		if str(Content.rooms[id].get("district", "")) in ["uptown", "boardwalk", "sea_line"]:      # a tunnel without a service sends him to the landing by itself
			continue
		w._load_room(id, "west")
		await frames(4)
		var r := room()
		r.set_cutscene(true)
		r.walk_to(r.player, r.player.position + Vector2(60, 0), 60.0)
		if r.npcs.size() > 0:
			r.pair_meet("nico", r.npcs[0].npc_id, "hug")
			r.walk_together("nico", r.npcs[-1].npc_id, r.player.position + Vector2(90, 0))
		await frames(3)
		check(room() == r and is_instance_valid(r.player), "%s stands" % id)
	w._load_room("oq_kettle", "west")
	await quiet_moment()
	check(nico().control_enabled and not Story.busy, "nothing of it is left")

## The way from Rook's last word into Act IV: no save in between that could not go on, and nothing left set.
func _epilogue() -> void:
	await start("rw_floor", "west", "rook", ["-boss_rook", "-act3_done"])
	check(true, "in the warehouse")
	Story.busy = true
	room().set_cutscene(true)
	var ok := await play(func(): await Story._rook_ending(room()), 9000)
	check(ok, "the ending comes to its end")
	await quiet_moment()
	check(GameState.stage == "a4_west" and room().room_id == "int_diner" and nico().control_enabled, "Act IV begins in the diner (%s, %s)" % [GameState.stage, room().room_id])
	check(Audio.current_music() != "ending", "with the diner's music (%s)" % Audio.current_music())
	await close_and_load()
	check(GameState.stage == "a4_west", "and the save goes on there")

## Nico with his back to the wall and somebody beside him in the same corner: he has to come out of it and go on fighting.
func _corner() -> void:
	await start("oq_brickrow", "x:700", "act2", [], {"level": 20})
	var wait: int = Content.tuning.throwers.rethink
	Content.tuning.throwers.rethink = 150        # a thrower of the old acts who chooses his fists would think that over for a minute
	for place in [["the west end", 12.0], ["the east end", room().width - 12.0]]:
		for id in ["strands_thrower", "dogs_thrower", "dogs_flanker", "dogs_brawler"]:
			nico().position = Vector2(place[1], 250.0)
			nico().z = 0.0
			nico().set_state("idle")
			nico().facing = 1 if place[1] < 100.0 else -1
			room()._update_camera(true)
			var e := dummy(place[1], 264.0, id)
			e.hold = false
			e.react = 6
			e.token = true
			e.intent = "attack"
			e.pending_attack = "e_throw" if e.ranged else "e_jab"
			var t := 0
			var blows := 0
			var far := 0.0
			var was := ""
			while t < 900 and blows < 2:
				await frames(1)
				t += 1
				nico().hp = nico().max_hp
				nico().position = Vector2(place[1], 250.0)
				if e.state == "attack" and was != "attack":
					blows += 1
				was = e.state
				far = maxf(far, absf(e.position.x - place[1]))
			print("NOTE corner %s %s: %d ticks, %d blows, %.0f u away" % [place[0], id, t, blows, far])
			check(blows >= 2, "%s, %s: he comes out of the corner and attacks (%d in %d ticks)" % [place[0], id, blows, t])
			room().remove_actor(e)
			await frames(2)
	Content.tuning.throwers.rethink = wait

## Whatever goes wrong with the last man of a wave: the wave comes to its end.
func _standstill() -> void:
	await start("oq_brickrow", "x:700", "act2", [], {"level": 20})
	var r := room()
	var e := dummy(760, 280, "dogs_brawler")
	e.hold = false
	e.wave_id = "test"
	r.active_waves["test"] = true
	r.wave_alive["test"] = 1
	# no health left, and back on his feet
	e.set_state("carried")
	e.hp = 0
	e.set_state("idle")
	var ok := await until(func(): return r.waves_done.has("test"), 400)
	check(ok, "a man without health lies down and is counted")
	# somebody who cannot reach Nico: a wall right through the street
	r.waves_done.erase("test")
	r.patience = 240
	e = dummy(r.cam_right() + 60.0, 280, "dogs_brawler")
	e.hold = false
	e.ai_speed = 0.0
	e.wave_id = "test"
	r.active_waves["test"] = true
	r.wave_alive["test"] = 1
	await frames(200)
	check(not r.on_screen(e, 0.0), "at first he is out of the picture")
	e.ai_speed = 90.0
	var wall := Rect2(r.cam_right() + 10.0, 150, 12, 260)
	r.blockers.append(wall)
	ok = await until(func(): return is_instance_valid(e) and r.on_screen(e, 24.0) and not e.entering, 900)
	check(ok, "after a while without a blow he comes in from the other side (%s)" % [e.position])
	r.blockers.erase(wall)
	# and a fight that goes on is left alone
	r._still_since = r.ticks
	r._still_sum = 0
	e.intent = "attack"
	e.pending_attack = "e_jab"
	for i in 8:
		e.hp -= 1
		await frames(40)
	check(r.ticks - r._still_since < 120, "while blows fall nobody starts afresh")
	r.remove_actor(e)
	r.active_waves.erase("test")

## The web version without a connection: the second file does not come. Nico may stay where he is, by an exit and on the bus.
func _offline() -> void:
	await start("oq_brickrow", "east", "act2", [], {"level": 5, "cash": 100})
	Packs.packs = [{"file": "none.pck", "size": 100, "rooms": ["cm_gate"], "state": "loading", "got": 0, "pause": 0.0}]
	Packs.patience = 0.3
	var before: String = room().room_id
	w.change_room("cm_gate", "west", true)
	check(await until(func(): return Packs._button != null and Packs._button.visible, 600), "offline: after a while he may stay")
	check(Packs._screen.visible and get_tree().paused and SceneFlow.is_black(), "offline: until then the street stands still behind the dark")
	Packs._button.pressed.emit()
	check(await until(func(): return not w.transitioning and not SceneFlow.is_black() and nico().control_enabled, 200), "offline: he has the controls again")
	check(room().room_id == before and not get_tree().paused and not Packs._screen.visible, "offline: in the street he came from")
	var x: float = nico().position.x
	check(x >= 10.0 and x <= room().width - 10.0, "offline: a step away from the exit (%d)" % x)
	var cash := GameState.cash
	GameState.spend(5)
	w.ride("cm_gate", "x:300", 5)
	await until(func(): return Packs._button.visible, 600)
	Packs._button.pressed.emit()
	await until(func(): return not w.transitioning and GameState.cash == cash, 200)
	check(GameState.cash == cash, "offline: the fare is back ($%d)" % GameState.cash)
	check(w.hud.cash_label.text == "$%d" % cash, "offline: and the purse on the screen says so (%s)" % w.hud.cash_label.text)
	# somebody has begun to talk behind the waiting screen: he stays, and hears it standing still
	auto_dialogue = false
	w.change_room("cm_gate", "west", true)
	await until(func(): return Packs._screen.visible, 200)
	Story._say("courier_intro")
	await until(func(): return Packs._button.visible, 600)
	Packs._button.pressed.emit()
	await until(func(): return not w.transitioning and not SceneFlow.is_black(), 200)
	check(w.dialogue.active and room().cutscene and not nico().control_enabled, "offline: nobody walks about while they talk")
	w.dialogue.close()
	await frames(2)
	check(nico().control_enabled and not room().cutscene, "offline: afterwards he can")
	auto_dialogue = true
	# a scene that is on its way somewhere cannot stay: there the way out is the title screen
	check(Packs._button.text == "Stay here for now", "offline: he may stay (%s)" % Packs._button.text)
	var came := []
	(func(): came.append(await Packs.need("cm_gate"))).call()
	check(await until(func(): return Packs._button.visible, 600) and Packs._button.text == "Back to the title", "offline: a scene leads back to the title (%s)" % Packs._button.text)
	Packs.packs[0].state = "ready"
	await frames(3)
	check(came == [true] and not Packs._screen.visible, "offline: unless the file comes after all")
	Packs.packs[0].state = "loading"
	# two scenes wait for the same file, then it comes
	w.change_room("cm_gate", "west", true)
	await until(func(): return Packs._screen.visible, 200)
	var other := []
	(func(): other.append(await Packs.need("cm_gate"))).call()
	await frames(3)
	Packs.packs[0].state = "ready"
	check(await until(func(): return room().room_id == "cm_gate" and not SceneFlow.is_black(), 400), "offline: the file has come, on he goes")
	check(other == [true] and not get_tree().paused and not Packs._screen.visible and nico().control_enabled, "offline: nothing is left standing")
	# a request that hangs without an error is given up after a while and made again
	Packs.packs[0].state = "loading"
	Packs.hang = 0.4
	Packs.set_process(true)
	check(await until(func(): return Packs.packs[0].state == "waiting" and Packs.packs[0].pause > 0.0, 300), "offline: a request that hangs is given up")
	check(await until(func(): return Packs.packs[0].state == "loading", 600), "offline: and made again")
	Packs.hang = 30.0
	Packs.packs = []
	Packs.patience = 8.0

## The last act's file is big: it is only fetched once this story, or a saved one, has come near it, or somebody stands before it.
func _far_file() -> void:
	await start("oq_brickrow", "east", "act2", [], {"level": 5, "cash": 100})
	var near := {"file": "near.pck", "size": 1, "rooms": ["iy_gate"], "stage": "", "fetch": "", "state": "waiting", "got": 0, "pause": 0.0}
	var far := {"file": "far.pck", "size": 1, "rooms": ["bw_steps"], "stage": "a4_west", "fetch": "floodgate", "state": "waiting", "got": 0, "pause": 0.0}
	Packs.packs = [near, far]
	Packs._saved = []
	for s in [["market", false], ["tess_raid", false], ["floodgate", true], ["rook", true], ["a4_west", true], ["epilogue", true]]:
		GameState.stage = s[0]
		check(Packs.due(far) == s[1], "far file: at %s it is %s" % [s[0], "fetched" if s[1] else "left alone"])
		check(Packs.due(near), "far file: the next districts come at once (%s)" % s[0])
	GameState.stage = "market"
	check(Packs.missing("oq_kettle").is_empty(), "far file: Kettle Street does not wait for it")
	check(Packs.missing("bw_steps") == far, "far file: the pier does")
	Packs._saved = ["market", "rook"]
	check(Packs.due(far), "far file: another saved game has come as far as Rook")
	Packs._saved = ["market", ""]
	check(not Packs.due(far), "far file: none of the saved games has come near it")
	near.state = "loading"
	Packs._next()
	check(far.state == "waiting", "far file: one after the other")
	Packs.packs = []

## A state of the picture by name, or an empty one.
func _state(id: String) -> Dictionary:
	for g in room().vis.gated:
		if g.name == id:
			return g
	return {}

func _seen(id: String) -> bool:
	var g := _state(id)
	return not g.is_empty() and (g.node as CanvasItem).visible and (g.node as CanvasItem).modulate.a > 0.98

## The picture of an old room follows the story while Nico stands in it.
func _picture() -> void:
	await start("oq_chainlot", "x:900", "chain_dogs", ["-boss_duke"], {"level": 20})
	check(not _state("gate_open").is_empty() and not _state("ball_court").is_empty(), "the lot has both pictures")
	check(not _seen("gate_open") and not _seen("ball_court"), "with Duke about, the gate is shut and the lot is his")
	GameState.set_flag("boss_duke")
	await frames(20)
	check(not _seen("gate_open"), "the gate takes its time")
	check(await until(func(): return _seen("gate_open"), 240), "then it stands open")
	await frames(120)
	check(not _seen("ball_court"), "nobody paints lines on the ground while he looks on")
	w._load_room("oq_chainlot", "x:900")
	await frames(10)
	check(_seen("gate_open") and _seen("ball_court"), "on the next visit it is a ball court again")
	# a scene that knows the moment better
	await start("int_switch", "x:400", "ironworks", [], {"level": 20})
	var v = room().vis
	check(not _seen("breaker_on") and _seen("gus_held"), "the breaker is off and Gus is tied up")
	v.show_state("breaker_on")
	await frames(150)
	check(_seen("breaker_on"), "shown before its time, it stays")
	GameState.set_flag("rescued_gus")
	check(await until(func(): return not (_state("gus_held").node as CanvasItem).visible, 240), "the rope is gone when Gus is free")
	check(is_equal_approx((_state("gus_held").node as CanvasItem).modulate.a, 1.0), "ready to be shown again")
	# what hangs on a stage of the story waits
	await start("int_records", "x:300", "tess_raid", flags_until("tess_raid"), {"level": 20, "done": ["i1"]})
	check(_seen("raid"), "the shop is a mess")
	GameState.set_stage("floodgate")
	GameState.set_flag("tess_raid_done")
	await frames(200)
	check(_seen("raid"), "it does not tidy itself up while he looks on")
	# the rooms of Act IV look after themselves
	await start("bw_steps", "x:400", "a4_pier", flags_until("a4_pier"), {"level": 20})
	check(not room().vis.follows, "Act IV has its own timing")

## Every old room: whatever changes, in one frame, in the dark or half-way through, he soon sees what the next visit shows.
func _states() -> void:
	await start("oq_brickrow", "x:700", "act2", [], {"level": 20})
	for id in Content.rooms:
		if str(Content.room(id).get("district", "")) in ["boardwalk", "uptown"] or id == "oq_kettle":
			continue
		if id == "ul_train":      # without her last run Number 9 lets nobody stay on board
			continue
		w._load_room(id, "x:300")
		var vis = room().vis
		var all := {}
		for g in vis.gated:
			for f in (str(g.gate.get("requires", "")) + " " + str(g.gate.get("unless", ""))).replace("(", " ").replace(")", " ").replace("!", " ").split(" ", false):
				if f.length() > 1 and not f.contains("=") and not f.contains(":") and not f.contains(">"):
					all[f] = GameState.has_flag(f)
		if all.is_empty():
			continue
		Story.busy = true
		vis.set_darkness(0.5, 0.3)
		for turn in 3:                       # there, half of the way back, there again
			for f in all:
				GameState.set_flag(f, not all[f] if turn % 2 == 0 else all[f])
			await frames(75 if turn < 2 else 200)
		var wrong := []
		for g in vis.gated:
			if is_instance_valid(g.node) and not vis._waits(g.gate) and (g.node.visible != vis._visible_by_state(g.gate) or (g.soft and g.node.modulate.a < 1.0)):
				wrong.append(g.gate)
		check(wrong.is_empty(), "%s: the picture shows how things are (%s)" % [id, wrong])
		for f in all:
			GameState.set_flag(f, all[f])

class Shown extends Node2D:
	func _draw() -> void:
		SpriteLib.draw_thing(self, "clipboard_late")

## What scenes put into a room gets dark together with it; a card before the screen does not.
func _lights_out() -> void:
	await start("bw_midway", "x:900", "a4_fair", flags_until("a4_fair"), {"level": 20})
	var things: Array = []
	var glass := CanvasLayer.new()
	room().add_child(glass)
	for to in [room().world_node, glass]:
		things.append(Shown.new())
		to.add_child(things[-1])
	await frames(6)
	check(things[0].is_in_group(SpriteLib.THINGS) and is_equal_approx(things[0].self_modulate.r, 1.0), "by day it is as painted")
	things[0].self_modulate.a = 0.4
	room().vis.set_darkness(0.5, 0.1)
	await frames(30)
	check(is_equal_approx(things[0].self_modulate.r, 0.5) and is_equal_approx(things[0].self_modulate.a, 0.4), "the lamps go out, and it is dark")
	check(is_equal_approx(things[1].self_modulate.r, 1.0), "what lies on the screen stays readable")
	things.append(Shown.new())
	room().world_node.add_child(things[-1])
	await frames(6)
	check(is_equal_approx(things[-1].self_modulate.r, 0.5), "what comes in the dark is dark")
	room().vis.set_darkness(1.0, 0.1)
	await frames(30)
	check(is_equal_approx(things[-1].self_modulate.r, 1.0), "the lamps are back")
	room().vis.set_darkness(0.5, 0.1)
	await frames(30)
	w._load_room("bw_steps", "east")
	await frames(6)
	check(is_equal_approx(SpriteLib.daylight.r, 1.0), "the next room has its own light")

## A scene that begins while its street is already being left ends with that street. On the web the next district can be a long time
## coming; whatever the scene did after its talk would call people who no longer exist.
## The first three acts have waves called "s1" and "st1" as well: nothing of the last evening happens there.
func _same_names() -> void:
	var ours := {}
	for id in Content.rooms:
		if Content.room(id).district in ["boardwalk", "uptown"]:
			for wv in Content.encounters.get(id, {}).get("waves", []):
				ours[str(wv.id)] = id
	var twice := 0
	for id in Content.rooms:
		if Content.room(id).district in ["boardwalk", "uptown"]:
			continue
		for wv in Content.encounters.get(id, {}).get("waves", []):
			if not (ours.has(str(wv.id)) and Act4.wants("clear_" + str(wv.id))):
				continue
			twice += 1
			await start(id, "west", "warehouse", flags_until("dockgate"))
			var before := GameState.flags.keys().filter(func(f): return str(f).begins_with("a4_"))
			room().waves_done.clear()
			var people: int = room().npcs.size()
			room()._wave_complete(str(wv.id))
			await Act4.on_wave_clear(room(), str(wv.id))
			await frames(30)
			check(GameState.flags.keys().filter(func(f): return str(f).begins_with("a4_")) == before, "same_names: %s of %s sets no flag of Act IV" % [wv.id, id])
			check(not w.dialogue.active and room().npcs.size() == people, "same_names: nobody of Act IV comes to %s" % id)
	check(twice >= 2, "same_names: %d waves share a name" % twice)

func _cut_short() -> void:
	await start("oq_brickrow", "x:700", "act2", [], {"level": 5})
	auto_dialogue = false
	var went_on := []
	var scene := func():
		await Story._say("courier_intro")
		went_on.append(true)
	Packs.packs = [{"file": "none.pck", "size": 100, "rooms": ["cm_gate"], "state": "loading", "got": 0, "pause": 0.0}]
	w.change_room("cm_gate", "west", true)
	await until(func(): return Packs._screen != null and Packs._screen.visible, 200)
	scene.call()
	check(w.dialogue.active, "cut short: the scene begins behind the waiting screen")
	Packs.packs[0].state = "ready"
	check(await until(func(): return room().room_id == "cm_gate" and not SceneFlow.is_black() and not w.transitioning, 400), "cut short: the next street comes")
	check(not w.dialogue.active and not w.dialogue.visible, "cut short: the talk has closed with its street")
	check(went_on.is_empty(), "cut short: nothing of the scene runs on")
	check(nico().control_enabled and not room().cutscene, "cut short: Nico can walk")
	# the next talk belongs to the new street, and its end does not wake the old scene
	var second := []
	(func(): await Story._say("courier_intro"); second.append(true)).call()
	await frames(2)
	check(w.dialogue.active and room().cutscene, "cut short: they talk in the new street")
	w.dialogue.close()
	await frames(2)
	check(second == [true] and went_on.is_empty(), "cut short: only the new scene goes on (%s, %s)" % [second, went_on])
	check(not room().cutscene, "cut short: and lets him go")
	# an open question closes without an answer
	var got := []
	(func(): got.append(await w.ask(["teddy", "happy", "Which one?"], ["This one", "That one"]))).call()
	await frames(4)
	check(w.dialogue.choosing, "cut short: somebody asks")
	w.change_room("oq_brickrow", "east")
	await until(func(): return room().room_id == "oq_brickrow" and not w.transitioning, 400)
	check(got == [-1] and not w.dialogue.active and not room().cutscene, "cut short: no answer, no box (%s)" % [got])
	# .. and whoever had a reply to that keeps it
	(func(): await w.ask(["lacey", "neutral", "Well?"], ["This", "That"]); await Story._say("score_wrong")).call()
	await frames(4)
	w.change_room("cm_gate", "west")
	await until(func(): return room().room_id == "cm_gate" and not w.transitioning, 400)
	check(not w.dialogue.active and not room().cutscene, "cut short: nobody replies in the next street")
	# on the way out no scene begins: it would be over for good before anybody has seen it
	await start("rw_dock", "x:60", "warehouse", ["-mara_arrived"], {"level": 20})
	w.change_room("rw_floor", "west")
	nico().position.x = 200.0
	await until(func(): return room().room_id == "rw_floor" and not w.transitioning, 400)
	check(not GameState.has_flag("mara_arrived"), "cut short: Mara comes when he is there to see it")
	Packs.packs = []
	auto_dialogue = true

## Whoever speaks at the edge of the picture is read in full, also when the camera has come close for a fight.
func _edges() -> void:
	await start("oq_kettle", "x:800", "a4_west")
	Settings.combat_camera = "close"
	var left := dummy(nico().position.x - 90.0, 260.0)
	var right := dummy(nico().position.x + 90.0, 280.0)
	for zoom in [1.0, 1.35]:
		room().focus_camera(nico().position.x, zoom)
		await frames(90)
		check(absf(room().camera.zoom.x - zoom) < 0.05, "edges: the camera is as close as asked (%.2f)" % room().camera.zoom.x)
		for e in [left, right]:
			e.position.x = room().cam_left() - 30.0 if e == left else room().cam_right() + 30.0
			room().call_out(e, "There's more of them by the fence, hon.", 3.0)
		await frames(12)
		var texts: Array = room().bubbles.filter(func(b): return is_instance_valid(b) and not b.is_queued_for_deletion())
		check(texts.size() == 2, "edges: both are heard (%d)" % texts.size())
		for b in texts:
			check(b.position.x - b.box.x * 0.5 >= room().cam_left() and b.position.x + b.box.x * 0.5 <= room().cam_right(),
				"edges: at zoom %.2f all of it is inside (%d to %d of %d to %d)" % [zoom, b.position.x - b.box.x * 0.5, b.position.x + b.box.x * 0.5, room().cam_left(), room().cam_right()])
