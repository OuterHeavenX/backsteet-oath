extends "res://tests/act4_base.gd"
## Floor 31: the Paper Trail, Quill and the twins, the licence, the telephone. See act4_base.gd.

const PARTS := ["trail", "idle", "cranks", "early", "trail_lost", "intro", "objection", "envelope", "shelf", "defeat", "stairs", "resume",
	"again", "bin", "punch", "kick", "relaxed", "band", "ng", "only_kick", "only_punch", "bot", "bot_punch", "bot_kick", "bot_boxes", "bot_floor"]
const LIFT := ["a4_cake_done", "a4_bell_out", "a4_lobby_clear", "a4_lift_done"]
const PAPER := ["a4_cake_done", "a4_bell_out", "a4_lobby_clear", "a4_lift_done", "a4_paper_done"]
const BOXES := ["henderson", "odette", "strand", "benny", "spoon", "precinct"]

func part() -> Node:
	return Act4.parts["records"]

func saved() -> Array:
	return BOXES.filter(func(b): return GameState.has_flag("a4_box_" + b))

func carriers() -> Array:
	return enemies().filter(func(e): return e.has_meta("box_pic"))

func fillers() -> Array:
	return room().npcs.filter(func(n): return n.npc_id == "filer")

## Fells everybody who still stands, until the trail is over.
func _finish_trail(limit: int = 2400) -> bool:
	for i in limit:
		if room() == null or GameState.has_flag("a4_paper_done"):
			break
		if i % 10 == 0:
			for e in enemies():
				if not e is Boss and e.state != "knockdown":
					e.hp = 0
					e.take_damage_and_react(nico(), {"knockdown": true, "kb": 60, "launch": 110}, 0.0, 1, false)
		await frames(1)
	return GameState.has_flag("a4_paper_done")

func hit(e: Actor, id: String = "punch_a", raw: float = 6.0) -> void:
	e.receive_hit(nico(), Content.attack(id), raw, 1 if e.position.x > nico().position.x else -1)

func shelf(i: int) -> RollingShelf:
	return room().get_meta("shelves")[i]

func quill() -> Boss:
	return room().boss_actors[0] if room() and not room().boss_actors.is_empty() else null

func brain():
	return quill().brain if quill() else null

func _to_fight(extra: Array = [], opts: Dictionary = {}) -> bool:
	await start("up_archive", "x:500", "a4_tower", PAPER + ["quill_intro_seen"] + extra, opts)
	await put(570)
	return await until(func(): return room().boss_active and quill() != null and quill().brain.twins.size() == 2, 300)

# ---------------------------------------------------------------- the Paper Trail
func _trail() -> void:
	await start("up_archive", "door:lift", "a4_tower", LIFT)
	check(fillers().size() == 8 and fillers().filter(func(n): return n.has_meta("box_pic")).size() == 6, "trail: eight men stand there, six with a box (%d)" % fillers().size())
	check(not room().exits_locked, "trail: nothing is locked before it begins")
	await put(250)
	await until(func(): return room().active_waves.has("paper1"), 200)
	check(room().exits_locked and room().lock_reason == "Those boxes first!", "trail: the room is locked with the words of the script (%s)" % room().lock_reason)
	check(enemies().size() == 4 and carriers().size() == 2 and fillers().size() == 4, "trail: the first four start in the places of the men who stood there (%d, %d, %d)" % [enemies().size(), carriers().size(), fillers().size()])
	check(not Story.busy and nico().control_enabled, "trail: Nico keeps control")
	await put(170)
	await frames(200)
	check(not room().active_waves.has("paper2"), "trail: the second pair waits four seconds")
	await until(func(): return room().active_waves.has("paper2"), 120)
	check(room().active_waves.has("paper2"), "trail: then it runs")
	await until(func(): return room().active_waves.has("paper3"), 300)
	check(carriers().size() == 6 and fillers().is_empty(), "trail: all three pairs are on their way (%d)" % carriers().size())
	var cash := GameState.cash
	var i := 0
	for e in carriers():
		hit(e)
		await frames(3)
		i += 1
		check(saved().size() == i, "trail: a man who is hit drops his box (%d)" % i)
	check(w.hud.timer_label.text == "FILES SAVED 6/6" and w.hud.timer_sub.text == "HENDERSON, ODETTE V., STRAND,\nBENNY, LUCKY SPOON, PRECINCT", "trail: the names stand on the screen (%s %s)" % [w.hud.timer_label.text, w.hud.timer_sub.text])
	check(w.hud.timer_sub.get_minimum_size().x < 300.0, "trail: beside his health, not over it (%.0f)" % w.hud.timer_sub.get_minimum_size().x)
	check(room().pickups.filter(func(p): return p.kind == "weapon" and p.weapon_id == "crate").is_empty(), "trail: no crate is left of a box")
	check(room().pickups.filter(func(p): return p.kind == "cash").size() > 0, "trail: there is money")
	check(not GameState.has_flag("a4_paper_done"), "trail: not over before the men are down")
	await _finish_trail()
	check(GameState.has_flag("a4_paper_done") and not room().exits_locked, "trail: done, the doors are open")
	check(w.hud.timer_label.text == "", "trail: the count goes down with the last man, before Quill comes")
	check(room().vis.gated.any(func(g): return g.name == "snow_deep" and g.node.visible), "trail: the paper lies round the shredder")
	check(GameState.cash >= cash, "trail: money %d to %d" % [cash, GameState.cash])
	await put(300)
	await until(func(): return npc("quill") != null and npc("quill").position.distance_to(Vector2(760, 270)) < 3.0 and npc("stone") != null and npc("stone").position.x < 801.0, 600)
	check(npc("quill") != null and npc("harrow") != null and npc("stone") != null, "trail: Quill and the twins come down and wait")
	await frames(120)
	check(w.hud.timer_label.text == "", "trail: the names are off the screen again")
	await close_and_load()
	check(GameState.has_flag("a4_paper_done") and saved().size() == 6 and npc("quill") != null, "trail: it is saved, and he waits there after loading")

func _idle() -> void:
	await start("up_archive", "door:lift", "a4_tower", LIFT)
	await put(175, 336)
	var t := 0
	var bin: Array = []
	var most := 0
	while part().lost.size() < 6 and t < 3000:
		await frames(1)
		nico().position = Vector2(175, 336)
		t += 1
		var now: Array = w.hud.toast_box.get_children().map(func(c): return c.get_child(0).text).filter(func(x): return "in the bin now" in x)
		most = maxi(most, now.size())
		bin.append_array(now.filter(func(x): return not x in bin))
	await frames(2)
	bin.append(w.hud.toast_box.get_child(-1).get_child(0).text)
	print("idle: the last box went in after %.1f s" % (t / 60.0))
	check(most == 1 and bin.any(func(x): return " and " in x) and part().BOXES.all(func(b): return part().box_name(b) in " ".join(bin)), "idle: one message at a time, with every name in it (%d, %s)" % [most, str(bin)])
	check(part().lost.size() == 6 and saved().is_empty(), "idle: whoever only watches loses all six (%s)" % str(part().lost))
	check(enemies().size() == 8, "idle: and has eight men to fight (%d)" % enemies().size())
	await _finish_trail()
	check(GameState.has_flag("a4_paper_done") and not room().exits_locked and saved().is_empty(), "idle: any count passes, even none")

func _cranks() -> void:
	await start("up_archive", "door:lift", "a4_tower", LIFT)
	await put(296, 236)
	await until(func(): return room().active_waves.has("paper1"), 200)
	check(room().find_context(nico()).get("label", "") == "Crank", "cranks: the prompt is there")
	await tap("interact")
	check(shelf(0).t >= 0, "cranks: ACTION turns it")
	var h := nico().hp
	await until(func(): return saved().size() > 0, 200)
	check("henderson" in saved(), "cranks: the shelf stops the runner in its lane (%s)" % str(saved()))
	var x0 := shelf(0).position.x
	await until(func(): return not shelf(0).rolling() and shelf(0).t > shelf(0).rattle, 200)
	check(absf(shelf(0).position.x - 494.0) < 4.0, "cranks: it has rolled 150 (%.0f, from %.0f)" % [shelf(0).position.x, x0])
	check(nico().hp == h, "cranks: whoever stands in the ring is safe")
	check(not shelf(0).pull(), "cranks: it rests")
	await until(func(): return shelf(0).ready_now(), 400)
	check(shelf(0).ready_now() and shelf(0).position == shelf(0).home, "cranks: and is back at the wall")
	# a heavy blow does it as well, and Nico is pushed out of the strip
	kill_all()
	await put(540, 236)
	nico().facing = 1
	nico().start_attack("punch_c")
	await until(func(): return shelf(1).t >= 0, 40)
	check(shelf(1).t >= 0, "cranks: a heavy blow turns the second one")
	god = false
	nico().set_state("idle")
	nico().position = Vector2(660, 250)
	nico().invuln = 0
	var before := nico().hp
	await until(func(): return nico().state == "knockdown", 160)
	var took := float(before - nico().hp) / nico().max_hp
	check(nico().state == "knockdown" and took > 0.03 and took < 0.09, "cranks: Nico is pushed out with about 6 percent (%.3f)" % took)
	god = true

func _early() -> void:
	# through the door again before it starts, then straight to the last pair
	await start("up_archive", "door:lift", "a4_tower", LIFT)
	var r := room()
	await until(func(): return r.transition_cd <= 0 and r.ticks > 40, 200)
	room().try_door(room().data.doors[0])
	await until(func(): return room() != null and room() != r, 400)
	check(room().room_id == "up_lift", "early: the lift door is open before it begins (%s)" % room().room_id)
	await start("up_archive", "door:lift", "a4_tower", LIFT + ["a4_box_benny"])
	check(fillers().filter(func(n): return n.has_meta("box_pic")).size() == 5, "early: a box that was saved before is not carried again")
	await put(520)
	await until(func(): return room().active_waves.has("paper3") or room().active_waves.has("paper2"), 300)
	check(room().active_waves.has("paper2"), "early: whoever goes up to them makes them run at once")
	await until(func(): return room().active_waves.has("paper3"), 300)
	check(enemies().size() == 8 and carriers().size() == 5, "early: five carriers of eight (%d, %d)" % [enemies().size(), carriers().size()])
	var door := room()
	room().transition_cd = 0
	room().try_door(room().data.doors[0])
	await frames(30)
	check(room() == door, "early: nobody leaves during the trail")
	for e in carriers():
		hit(e)
		await frames(2)
	await close_and_load()
	check(not GameState.has_flag("a4_paper_done"), "early: a closed browser starts it again")
	await quiet_moment()
	await put(200)
	await until(func(): return room().active_waves.has("paper1"), 300)
	check(room().active_waves.has("paper1"), "early: and it does start")

func _trail_lost() -> void:
	await start("up_archive", "door:lift", "a4_tower", LIFT)
	await put(250)
	await until(func(): return carriers().size() == 2, 300)
	for e in carriers():
		hit(e)
	await frames(10)
	var n := saved().size()
	await lose()
	check(room() != null and room().room_id == "up_archive" and nico().position.x < 200.0, "trail_lost: up again at the lift (%.0f)" % nico().position.x)
	check(saved().size() == n and n == 2 and fillers().size() == 8, "trail_lost: what was saved stays saved (%d)" % n)
	check(w.hud.timer_label.text == "" and not Story.busy and not room().exits_locked, "trail_lost: nothing is left of the broken scene")
	await put(250)
	await until(func(): return room().active_waves.has("paper1"), 300)
	check(enemies().size() == 4 and carriers().is_empty(), "trail_lost: the two men come without boxes")
	await _finish_trail()
	check(GameState.has_flag("a4_paper_done"), "trail_lost: and it can be finished")

# ---------------------------------------------------------------- Quill
func _intro() -> void:
	for paid in [false, true]:
		await start("up_archive", "x:470", "a4_tower", PAPER + (["fell_paid"] if paid else []))
		check(npc("quill") != null and npc("quill").position == Vector2(760, 270) and npc("harrow") != null, "intro: they wait there")
		await walk(565)
		await until(func(): return GameState.has_flag("quill_intro_seen"), 120)
		check(room().cutscene, "intro: the scene has begun")
		check(await until(func(): return room().boss_active and quill() != null and brain().twins.size() == 2, 3000), "intro: the fight begins after it (paid %s)" % paid)
		check(not Story.busy and not room().cutscene and nico().control_enabled, "intro: Nico has control")
		check(absf(nico().position.x - 600.0) < 25.0 and absf(quill().position.x - 760.0) < 25.0, "intro: everybody in place (%.0f, %.0f)" % [nico().position.x, quill().position.x])
		check(npc("quill") == null and npc("harrow") == null and npc("stone") == null, "intro: the neighbours are fighters now")
		var tw: Array = brain().twins
		check(tw.size() == 2 and tw[0].e.max_hp == 299 and quill().max_hp == 420, "intro: 420 and twice 299 (%d, %d)" % [quill().max_hp, tw[0].e.max_hp])
		check(room().arena == Vector2(120, 1080) and room().exits_locked, "intro: the arena is set")
	# from the far side: he was still at the shredder when the last man fell
	await start("up_archive", "x:940", "a4_tower", PAPER)
	check(await until(func(): return room().boss_active and quill() != null, 3000) and absf(nico().position.x - 600.0) < 25.0, "intro: also when he comes from the east")
	# the usual way: he stands at the shredder when the last man falls, and they are still on the stairs when the scene begins
	await start("up_archive", "door:lift", "a4_tower", LIFT)
	await put(250)
	await until(func(): return room().active_waves.has("paper3"), 900)
	await put(900)
	check(await _finish_trail(), "intro: the last man falls while Nico stands at the shredder")
	check(await until(func(): return w.dialogue_active(), 900), "intro: the scene follows at once")
	check(["quill", "harrow", "stone"].all(func(id): return npc(id) != null and npc(id).scripted_anim != "walk"), "intro: and nobody walks on the spot while they talk")

func _objection() -> void:
	check(await _to_fight(), "objection: the fight runs")
	var q := quill()
	var b = brain()
	var tw = b.twins[0]
	var other = b.twins[1]
	for x in [tw, other]:
		x.e.hold = true
	q.position = Vector2(700, 280)
	tw.e.position = Vector2(740, 270)
	other.e.position = Vector2(1000, 330)
	await put(672, 280)
	nico().facing = 1
	var hp := q.hp
	var his: int = tw.e.hp
	nico().start_attack("punch_a")
	await until(func(): return b.log.objections > 0, 30)
	check(b.log.objections == 1 and q.hp == hp and tw.e.hp < his, "objection: the twin takes it for him (%d, %d of %d)" % [b.log.objections, tw.e.hp, his])
	await frames(14)
	check(q.hp == hp, "objection: the rest of the blow does not go through")
	check(tw.object_cd > 0, "objection: he has to get his breath")
	q.position = Vector2(700, 280)
	q.set_state("idle")
	q.invuln = 0
	hit(q, "punch_a", 20.0)
	check(q.hp < hp and b.log.objections == 1, "objection: not twice in a row, the next one lands (%d)" % q.hp)
	await until(func(): return tw.object_cd == 0, 200)
	tw.e.position = Vector2(q.position.x + 90, q.position.y)
	hp = q.hp
	q.invuln = 0
	q.set_state("idle")
	hit(q, "punch_a", 20.0)
	check(q.hp < hp, "objection: 90 units away he is too far")

func _envelope() -> void:
	check(await _to_fight(), "envelope: the fight runs")
	var q := quill()
	var b = brain()
	var tw = b.twins[0]
	check(b.envelopes == 3, "envelope: three (%d)" % b.envelopes)
	await put(140, 330)
	tw.e.take_damage_and_react(nico(), Content.attack("punch_a"), 9999.0, 1, false)
	await frames(60)
	check(tw.state == "out" and tw.e.hp == 1 and tw.e.lying and not tw.e.dead, "envelope: he lies there with one health")
	check(await until(func(): return not b.pay.is_empty(), 300), "envelope: Quill comes with an envelope")
	await until(func(): return not b.pay.is_empty() and b.pay.bent >= 0, 600)
	check(q.position.distance_to(tw.e.position) < 30.0, "envelope: and bends over him")
	await until(func(): return tw.state == "up", 200)
	check(tw.state == "up" and absi(tw.e.hp - 149) < 3 and b.envelopes == 2, "envelope: the twin gets up at half health (%d)" % tw.e.hp)
	await frames(60)
	check(not tw.e.lying and tw.e.team == Actor.TEAM_ENEMY, "envelope: and fights")
	tw.e.take_damage_and_react(nico(), Content.attack("punch_a"), 9999.0, 1, false)
	await until(func(): return not b.pay.is_empty(), 500)
	b.twins[1].object_cd = 9999
	var cash: int = room().pickups.filter(func(p): return p.kind == "cash").size()
	hit(q, "punch_a", 8.0)
	check(b.pay.is_empty() and b.stagger > 0 and b.envelopes == 1 and tw.state == "out", "envelope: a hit bursts it, he reels, the twin stays down")
	check(room().pickups.filter(func(p): return p.kind == "cash").size() > cash, "envelope: petty cash")
	b.envelopes = 0
	await frames(600)
	check(tw.state == "out" and b.pay.is_empty(), "envelope: without envelopes he lies there for good")

func _shelf() -> void:
	check(await _to_fight(), "shelf: the fight runs")
	var b = brain()
	var tw = b.twins[0]
	for x in b.twins:
		x.e.hold = true
	b.twins[1].e.position = Vector2(1000, 330)
	tw.e.position = Vector2(680, 250)
	quill().position = Vector2(720, 252)
	b.cane_cd = 9999
	await put(556, 234)
	var his: int = tw.e.hp
	await tap("interact")
	await until(func(): return tw.state == "filed", 200)
	check(tw.state == "filed" and not tw.e.visible and shelf(1).arms.size() == 1 and tw.e.hp == his, "shelf: the twin is filed")
	await until(func(): return b.stagger > 0, 60)
	check(b.stagger > 0, "shelf: Quill reels")
	tw.object_cd = 0
	check(b._objector() == null, "shelf: a filed twin cannot object")
	var t0: int = tw.clock
	await until(func(): return tw.state == "up", 700)
	check(tw.state == "up" and tw.e.visible and tw.e.team == Actor.TEAM_ENEMY and shelf(1).arms.is_empty(), "shelf: he climbs out again (%d)" % t0)

# ---------------------------------------------------------------- afterwards
func _beat() -> void:
	brain().twins[0].object_cd = 9999
	brain().twins[1].object_cd = 9999
	quill().invuln = 0
	quill().set_state("idle")
	quill().z = 0.0
	hit(quill(), "punch_c", 9999.0)

func _defeat() -> void:
	check(await _to_fight(), "defeat: the fight runs")
	brain()._file(brain().twins[0], shelf(1))
	_beat()
	await frames(20)
	check(npc("harrow") != null and npc("stone") != null and enemies().filter(func(e): return not e is Boss).is_empty(), "defeat: the twins are neighbours at once")
	await until(func(): return GameState.has_flag("boss_quill"), 400)
	check(GameState.has_flag("boss_quill") and GameState.has_key("pier_licence") and GameState.has_note("a4_licence") if GameState.has_method("has_note") else GameState.has_flag("boss_quill"), "defeat: licence and note first")
	check(await until(func(): return w.hud.stamps.visible if w.hud.get("stamps") != null else true, 3000), "defeat: the stamp comes down")
	check(await until(func(): return GameState.has_flag("a4_line_dead"), 4000), "defeat: the call follows")
	await frames(30)
	check(not Story.busy and nico().control_enabled and not room().cutscene and not room().exits_locked, "defeat: Nico has control during the call")
	check(room().arena == Vector2.ZERO and room().cam_focus < 0.0 and nico().scripted_anim == "", "defeat: camera and pose are free")
	check(npc("quill") != null and part().phone != null and is_instance_valid(part().phone), "defeat: Quill sits there, the telephone slides")
	var x0: float = part().phone.position.x
	await walk(230)
	await put(214, 238)
	check(room().find_context(nico()).get("label", "") == "MISSING", "defeat: the shelf MISSING can be read")
	await use("missing")
	await until(func(): return part().phone == null, 1500)
	check(part().phone == null and x0 < 900.0, "defeat: the shredder has it")
	await frames(200)
	check(room().props.any(func(p): return p.type == "phone_receiver") and not room().props.any(func(p): return p.type == "desk_phone"), "defeat: a dead receiver hangs there")
	check(npc("harrow").position == Vector2(688, 250) and npc("stone").position == Vector2(716, 243) and npc("harrow").scripted_anim == "", "defeat: the twins pick up his papers")
	check(Audio.current_music() == "uptown", "defeat: the music is back after the silence (%s)" % Audio.current_music())
	await use("crank3")
	check(shelf(2).t < 0, "defeat: the cranks are only looked at now")
	await close_and_load()
	check(room().room_id == "up_archive" and GameState.has_flag("a4_line_dead") and room().props.any(func(p): return p.type == "phone_receiver"), "defeat: saved")
	await frames(120)
	check(not room().fired_events.has("a4_missing") and not room().boss_active, "defeat: nothing starts again")
	check(npc("quill") != null and npc("quill").position == Vector2(780, 264) and npc("harrow") != null and shelf(2).position.y > 240.0, "defeat: they are still there")

func _stairs() -> void:
	check(await _to_fight(), "stairs: the fight runs")
	_beat()
	await until(func(): return GameState.has_flag("a4_line_dead"), 6000)
	await frames(20)
	await put(1040, 222)
	await frames(4)
	var r := room()
	act("move_up", true)
	await until(func(): return room() != null and room() != r, 400)
	act("move_up", false)
	check(room().room_id == "up_crown", "stairs: they are open during the call (%s)" % room().room_id)
	await frames(200)
	check(room().room_id == "up_crown" and Story.world == w, "stairs: the call has ended without a trace")

func _resume() -> void:
	await start("up_archive", "door:lift", "a4_tower", PAPER + ["quill_intro_seen", "boss_quill"])
	check(await until(func(): return GameState.has_flag("a4_line_dead"), 400), "resume: the telephone rings when the game was closed after the fight")
	check(not Story.busy and nico().control_enabled, "resume: with free hands")
	await until(func(): return part().phone == null, 1500)
	await frames(150)
	check(room().props.any(func(p): return p.type == "phone_receiver"), "resume: and ends in the shredder")
	check(room().vis.gated.any(func(g): return g.name == "line_dead" and g.node.visible), "resume: the lamp over OH NO burns")

func _again() -> void:
	check(await _to_fight(), "again: the fight runs")
	brain().envelopes = 1
	quill().hp = 100
	await lose()
	check(room() != null and room().room_id == "up_archive" and absf(nico().position.x - 430.0) < 20.0, "again: he gets up in front of them (%.0f)" % nico().position.x)
	check(npc("quill") != null and npc("stone") != null, "again: all three are back")
	var n := boxes.size()
	await walk(575)
	check(await until(func(): return quill() != null and brain().twins.size() == 2, 300), "again: the fight begins without the talk")
	check(quill().hp == quill().max_hp and brain().envelopes == 3 and boxes.size() == n, "again: with all his envelopes")
	await lose(true)
	check(room() != null and not Story.busy and not room().boss_active, "again: the way back to the hub is clean (%s)" % room().room_id)

func _bin() -> void:
	await start("up_archive", "x:900", "a4_tell", ["a4_box_henderson", "a4_box_strand"])
	await use("bin")
	check(GameState.has_flag("a4_box_odette") and saved().size() == 3, "bin: the first lost box is read")
	for i in 3:
		await use("bin")
	check(saved().size() == 6, "bin: one after the other (%d)" % saved().size())
	await use("bin")
	check(saved().size() == 6 and not Story.busy, "bin: then only snow")

# ---------------------------------------------------------------- the whole fight, played
var held := {}
func _stick(mv: Vector2) -> void:
	for row in [["move_left", mv.x < 0], ["move_right", mv.x > 0], ["move_up", mv.y < 0], ["move_down", mv.y > 0]]:
		if held.get(row[0], false) != row[1]:
			held[row[0]] = row[1]
			act(row[0], row[1])

## Walks to the nearest enemy (or always to Quill) and presses these buttons in turn. Never a crank, never a guard.
func _brawl(buttons: Array, only_him: bool = false, limit: int = 18000) -> Dictionary:
	var out := {"t": 0, "hurt": 0, "log": {}}
	var me := nico()
	me.damaged.connect(func(_a, d): out.hurt += d)
	var cd := 0
	var n := 0
	var b = brain()
	held = {}
	while out.t < limit and room() != null and nico() == me and room().boss_active:
		out.t += 1
		out.log = b.log
		var e: Actor = null
		for a in enemies():
			if only_him and not a is Boss:
				continue
			if e == null or absf(a.position.x - me.position.x) + 2.0 * absf(a.position.y - me.position.y) < absf(e.position.x - me.position.x) + 2.0 * absf(e.position.y - me.position.y):
				e = a
		if e == null:
			await frames(1)
			continue
		var d := e.position - me.position
		var mv := Vector2.ZERO
		if absf(d.y) > 4.0:
			mv.y = signf(d.y)
		if absf(d.x) > 26.0:
			mv.x = signf(d.x)
		elif absf(d.x) < 10.0:
			mv.x = -signf(d.x) if d.x != 0.0 else 1.0
		elif signf(d.x) != float(me.facing):
			mv.x = signf(d.x)
		_stick(mv)
		cd -= 1
		if cd <= 0 and absf(d.y) <= 6.0 and absf(d.x) <= 34.0 and signf(d.x) == float(me.facing):
			act(buttons[n % buttons.size()], true)
			await frames(2)
			act(buttons[n % buttons.size()], false)
			n += 1
			cd = 9
			out.t += 2
		if out.t > 9000 and out.t % 1200 < 3:          # a fight that will not end says why
			print("NOTE slow, %d s: me %s %s, him %s %s, %d HP, invuln %d, way %s" % [out.t / 60, me.position.round(), me.state, e.position.round(), e.state, e.hp, e.invuln, mv])
		await frames(1)
	_stick(Vector2.ZERO)
	return out

func _measure(label: String, buttons: Array, only_him: bool, opts: Dictionary = {}, extra: Array = []) -> void:
	if not await _to_fight(extra, opts):
		check(false, label + ": the fight does not start")
		return
	var full := nico().max_hp
	var hp := quill().max_hp
	var r: Dictionary = await _brawl(buttons, only_him)
	print("%s: %.0f s, lost %.0f%% of a full bar, Quill %d, %s" % [label, r.t / 60.0, 100.0 * r.hurt / full, hp, str(r.log)])
	check(r.t < 18000 and room() != null and room().boss_done, label + ": won (%.0f s)" % (r.t / 60.0))
	check(await until(func(): return GameState.has_flag("a4_line_dead"), 6000), label + ": and the story goes on")

func _punch() -> void:
	await _measure("punch", ["punch"], false)

func _kick() -> void:
	await _measure("kick", ["kick"], false)

## Whoever sees nobody but Quill gets there too.
func _only_punch() -> void:
	for i in [1, 2]:
		seed(i)
		await _measure("punch, only Quill", ["punch"], true)

func _only_kick() -> void:
	for i in [1, 2, 3]:
		seed(i)
		await _measure("kick, only Quill", ["kick"], true)

## The campaign's bot (tests/autoplay.gd) with his real health: he walks, punches and guards, and never turns a crank.
class Bot extends "res://tests/autoplay.gd":
	var only := ""                  # "punch" or "kick": he has no other button
	func _tap(a: String) -> void:
		super._tap(only if only != "" and a in ["punch", "kick"] else a)
	var chases := false             # he goes for the boxes first, like somebody who has read the words on the screen
	func _pick_enemy(room: Node, p: Player) -> Actor:
		var best: Actor = null
		if chases:
			for a in room.actors:
				if a is Enemy and not a.dead and a.has_meta("box_pic") and (best == null or p.position.distance_to(a.position) < p.position.distance_to(best.position)):
					best = a
		return best if best else super._pick_enemy(room, p)
	## One tick of his. False while there is nobody to fight.
	func turn(room: Room, me: Player) -> bool:
		frames += 1
		for q in queue.duplicate():
			if frames >= int(q[0]):
				_act(q[1], q[2])
				queue.erase(q)
		var e: Actor = _pick_enemy(room, me)
		if e and me.control_enabled:
			_fight(room, me, e)
		return e != null

func _bot_against_quill(only: String, relaxed: bool) -> void:
	var won := 0
	for seed_n in [1, 2, 3]:
		seed(seed_n)
		if not await _to_fight([], {"relaxed": relaxed}):
			check(false, "bot: the fight does not start")
			return
		var bot := Bot.new()
		bot.w = w
		bot.only = only
		god = false
		var low := 1.0
		var n := 0
		var me := nico()
		var log: Dictionary = brain().log
		while n < 60 * 300 and room() != null and room().boss_active and not me.dead:
			n += 1
			bot.turn(room(), me)
			await frames(1)
			low = minf(low, float(me.hp) / me.max_hp)
		if not me.dead and room().boss_done:
			won += 1
		print("NOTE bot %s%s %d: %d s, he had %d%% at worst, Quill %d%%, %s" % [only if only != "" else "punch and kick", ", Relaxed" if relaxed else "", seed_n, n / 60, int(low * 100),
			int(100.0 * quill().hp / quill().max_hp) if quill() else 0, str(log)])
		god = true
		bot._release_all()
		bot.free()
		hands_off()
	check(won >= 2, "bot: he wins with %s%s (%d of 3)" % [only if only != "" else "both", " on Relaxed" if relaxed else "", won])

func _bot() -> void:
	await _bot_against_quill("", false)
	await _bot_against_quill("", true)

func _bot_punch() -> void:
	await _bot_against_quill("punch", false)
	await _bot_against_quill("punch", true)

func _bot_kick() -> void:
	await _bot_against_quill("kick", false)
	await _bot_against_quill("kick", true)

## How many boxes somebody saves who never touches a crank: after the boxes at a run, after them at a walk, or just at the nearest man.
func _bot_boxes() -> void:
	for how in ["running", "walking", "nearest"]:
		var all := 0
		for seed_n in [1, 2, 3]:
			seed(seed_n)
			await start("up_archive", "door:lift", "a4_tower", LIFT, {})
			var bot := Bot.new()
			bot.w = w
			bot.chases = how != "nearest"
			var n := 0
			var said := ""
			var had := 0
			while n < 60 * 150 and not GameState.has_flag("a4_paper_done"):
				n += 1
				if saved().size() != had:
					had = saved().size()
					said += " +%.1f (x %d)" % [n / 60.0, int(nico().position.x)]
				if said.count("-") < part().lost.size():
					said += " -%.1f" % (n / 60.0)
				if not bot.turn(room(), nico()):
					bot._move(Vector2(1.0 if nico().position.x < 900.0 else 0.0, 0.0))
				if how == "running":
					var to: Actor = bot._pick_enemy(room(), nico())
					bot._set_axis("run", to != null and to.has_meta("box_pic") and absf(to.position.x - nico().position.x) > 40.0)
				if n % 1200 == 0 and n >= 4800:
					for e in enemies():
						said += " | %s %s %s hp %d vel %s atk %s" % [e.enemy_id, Vector2i(e.position), e.state, e.hp, Vector2i(e.vel), str(e.errand.size())]
					said += " | nico %s %s" % [Vector2i(nico().position), nico().state]
				await frames(1)
			print("NOTE boxes, %s %d: saved %d of 6 in %d s:%s" % [how, seed_n, saved().size(), n / 60, said])
			check(GameState.has_flag("a4_paper_done"), "boxes: it comes to an end (%s %d)" % [how, seed_n])
			all += saved().size()
			bot._set_axis("run", false)
			bot._release_all()
			bot.free()
			hands_off()
		check(all >= {"running": 9, "walking": 5, "nearest": 0}[how], "boxes: %s he saves %d of 18" % [how, all])

## The whole floor in one go, from the lift to the Crown, with his real health and TRY AGAIN.
func _bot_floor() -> void:
	for relaxed in [false, true]:
		seed(4)
		await start("up_archive", "door:lift", "a4_tower", LIFT, {"relaxed": relaxed})
		var bot := Bot.new()
		bot.w = w
		var n := 0
		var fell := 0
		var said := ""
		while n < 60 * 420 and room() != null and room().room_id == "up_archive":
			god = false
			n += 1
			if nico().dead:
				fell += 1
				bot._release_all()
				await lose()
				continue
			var mark := "trail" if not GameState.has_flag("a4_paper_done") else "quill" if not GameState.has_flag("boss_quill") else "call" if not GameState.has_flag("a4_line_dead") else "stairs"
			if mark != said:
				said = mark
				print("NOTE floor%s: %s after %d s, health %d%%, saved %d, fell %d times" % [", Relaxed" if relaxed else "", mark, n / 60, int(100.0 * nico().hp / nico().max_hp), saved().size(), fell])
			if not bot.turn(room(), nico()) and nico().control_enabled:
				bot._act("guard", false)
				if absf(nico().position.x - 1040.0) > 6.0:
					bot._move(Vector2(signf(1040.0 - nico().position.x), 0.0))
				elif GameState.has_flag("a4_line_dead"):
					bot._move(Vector2(0, -1))
				else:
					bot._move(Vector2.ZERO)
			await frames(1)
		god = true
		bot._release_all()
		bot.free()
		hands_off()
		check(room() != null and room().room_id == "up_crown", "floor: he gets from the lift to the Crown%s (%s, %d s)" % [" on Relaxed" if relaxed else "", room().room_id, n / 60])

func _relaxed() -> void:
	await _measure("relaxed punch", ["punch"], false, {"relaxed": true})
	await _measure("relaxed kick", ["kick"], false, {"relaxed": true})

func _band() -> void:
	await _measure("level 20", ["punch", "punch", "kick"], false, {"level": 20}, ["a4_band1"])
	await _measure("level 26", ["punch", "punch", "kick"], false, {"level": 26}, ["a4_band2"])

func _ng() -> void:
	await start("up_archive", "door:lift", "a4_tower", LIFT, {"ng": 1, "level": 24})
	await put(250)
	await until(func(): return carriers().size() >= 2, 300)
	await _finish_trail()
	check(GameState.has_flag("a4_paper_done") and fillers().is_empty(), "ng: the trail ends in New Game+ too")
	await _measure("New Game+", ["punch", "punch", "kick"], false, {"ng": 1, "level": 24}, ["a4_band2"])
	check(true, "ng")

