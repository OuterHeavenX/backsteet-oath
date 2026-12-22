extends Node
## The four long side-quest chains (docs/SIDE_CHAINS.md): the Diner War (Dot), Bellwether in Colour (Kiki),
## the Last Run (Otis) and Cold Cases (Officer Price). Each chain is four ordinary side jobs in a row
## (quests.json `diner1`..`diner4` and so on), so the journal, rewards and saves work as for any other job.
## Story routes talks, events, cleared waves and room entries here first; a function that returns false leaves the
## moment to Story's usual handling.

var world: Node

func _story() -> Node:
	return Story

func _valid(room) -> bool:
	return Story._valid(room)

func _wait(room, sec: float) -> bool:
	return await Story._wait(room, sec)

## Five texts of the Cold Cases have a second version for whoever plays them after the last act: "<id>_after".
func _say(id: String) -> void:
	if id.begins_with("case") and GameState.has_flag("act4_done") and Content.dialogue.has(id + "_after"):
		id += "_after"
	await Story._say(id)

func _toast(msg: String, col: Color = UIKit.CREAM) -> void:
	if world and world.has_method("toast"):
		world.toast(msg, col)

## The enemy tier for a chain fight: the street's own tier, or a step above where Nico has outgrown it, so a chain
## played late is not a walkover. Never above 6 (tiers 7-8 are for courier runs and New Game+).
func fight_tier(room: Node, base: int) -> int:
	var by_level := clampi(int(floor((GameState.level - 1) / 3.0)) + 1, 1, 6)
	return clampi(maxi(base, by_level - 1), 1, 6)

## Bosses keep their own tier from enemies.json; a late visit gives them more health instead.
func boss_hp_mult(room: Node, base: int) -> float:
	return 1.0 + 0.4 * float(maxi(0, fight_tier(room, base) - base))

func _foe(room: Node, id: String, base_tier: int, extra: Dictionary = {}) -> Dictionary:
	var d := {"id": id, "tier": fight_tier(room, base_tier)}
	d.merge(extra, true)
	return d

# ============================================================================ routing from Story and Quests
## Returns true if the talk was a chain moment (Story then does nothing else).
func talk(room: Node, npc: NPC) -> bool:
	match npc.npc_id:
		"dot":
			return await _dot(room, npc)
		"fong":
			if await _case_witness(npc):
				return true
			return await _diner_supply(npc, "coffee_sack", "diner1_fong")
		"sal", "hollis":
			return await _case_witness(npc)
		"price":
			return await _price(room, npc)
		"alvarez":
			return await _diner_supply(npc, "egg_basket", "diner1_alvarez")
		"pell":
			await _pell(room, npc)
			return true
		"kiki":
			return await _kiki(room, npc)
		"otis":
			return await _otis(room, npc)
		"gus":
			if Quests.is_active("train2") and Quests.step("train2") == 0:
				await _say("train2_gus")
				Quests.set_step("train2", 1)
				return true
			return await _paint_fetch(npc)
		"hank":
			if Quests.is_active("case2") and Quests.step("case2") == 1:
				await _say("case2_hank")
				GameState.give_key("dukes_letter")
				Quests.set_step("case2", 2)
				return true
			return await _paint_fetch(npc)
		"marv":
			return await _paint_fetch(npc)
	return false

func on_event(room: Node, id: String) -> bool:
	match id:
		"dn_backdoor": await _diner_backdoor(room)
		"dn_brawl": await _diner_brawl(room)
		"pt_wall1", "pt_wall2", "pt_wall3", "pt_wall4": await _paint_wall(room, "paint" + id.right(1))
		"tr_switch": await _train_switch(room)
		"tr_walk1", "tr_walk2", "tr_walk3": await _train_walk(room, int(id.right(1)))
		"tr_end": await _train_walk_end(room)
		"cc_chop": await _case_chop(room)
		"cc_fell": await _case_fell(room)
		_: return false
	return true

func on_wave_clear(_room: Node, _wid: String) -> void:
	pass

func on_room_enter(room: Node) -> void:
	_paint_room_enter(room)
	_train_room_enter(room)

## Ground pickups that count toward a chain step. Returns true when the key was one of ours.
func on_key_item(id: String) -> bool:
	match id:
		"coffee_sack", "egg_basket":
			_diner_supply_progress()
			return true
		"locker_tag":
			if Quests.is_active("case2") and Quests.step("case2") == 0:
				Quests.set_step("case2", 1)
			return true
		"chop_logbook":
			if Quests.is_active("case3") and Quests.step("case3") == 0:
				Quests.set_step("case3", 1)
			return true
		"flyer_k", "flyer_b", "flyer_g":
			var n := _flyers()
			if n >= 3 and Quests.is_active("diner2") and Quests.step("diner2") == 0:
				Quests.set_step("diner2", 1)
			elif Quests.is_active("diner2"):
				_toast("Brightside flyers taken (%d/3)" % n)
			return true
	return false

## Extra text for a step, such as a count.
func step_suffix(qid: String, s: int) -> String:
	match qid:
		"diner1":
			if s == 0:
				return " (%d/2)" % (int(GameState.has_key("coffee_sack")) + int(GameState.has_key("egg_basket")))
		"diner2":
			if s == 0:
				return " (%d/3)" % _flyers()
		"case1":
			if s == 0:
				return " (%d/3)" % _case_witnesses()
		"paint1", "paint2", "paint3", "paint4":
			var done := _paint_pct(qid)
			if s == 1 and done > 0.0:
				return " (mural %d%%)" % int(done * 100.0)
		"velvet1":
			if s == 0:
				return " (%d/4)" % _bits_set(int(_qdata(qid).get("lamps", 0)))
		"velvet2":
			if s == 0:
				return " (%d/3)" % _bits_set(int(_qdata(qid).get("mail", 0)))
		"velvet3":
			if s == 0 and int(_qdata(qid).get("in", 0)) > 0:
				return " (%d%%)" % int(int(_qdata(qid).get("in", 0)) / 10.0)
	return ""

func _bits_set(bits: int) -> int:
	var n := 0
	while bits > 0:
		n += bits & 1
		bits >>= 1
	return n

## Safe rooms normally send a knocked-out Nico back to the last street; a chain fight inside one retries in place.
func retry_ok(room: Node) -> bool:
	return room.room_id == "int_diner" and Quests.is_active("diner4")

func on_defeat_reset(retrying: bool = false) -> void:
	if world and world.hud:
		world.hud.set_timer("")
	# Knocked out at one of Kiki's walls: what she has painted stays painted (quest data), and the wall picks up
	# from there the next time Nico walks up to it.
	paint_running = ""
	# Knocked out on the walk: Otis goes back to his platform and asks again (as Mr. Hollis does). Knocked out on
	# Number 9: a retry starts the ride again; waking at the hub leaves the last run waiting at the platform.
	if Quests.is_active("train3"):
		Quests.fail("train3")
	if not retrying:
		night_run = false
	# Knocked out in the dinner rush and waking up at the hub: the night is lost, but Dot asks again whenever Nico is
	# ready (her "failed" branch). Otherwise the brawl would restart every time he walked into the diner.
	if not retrying and Quests.is_active("diner4"):
		Quests.fail("diner4")
		_toast("The dinner rush is over. Dot will ask again when you're ready.")

# ============================================================================ The Diner War (Dot)
const DINER_FIGHT_SPOT := Vector2(400, 300)

func _dot(room: Node, npc: NPC) -> bool:
	if Quests.is_active("diner1") and Quests.step("diner1") >= 1:
		await _say("diner1_return")
		GameState.take_key("coffee_sack")
		GameState.take_key("egg_basket")
		Quests.complete("diner1")
		return true
	if Quests.is_active("diner2") and Quests.step("diner2") >= 1:
		await _say("diner2_return")
		for k in ["flyer_k", "flyer_b", "flyer_g"]:
			GameState.take_key(k)
		Quests.complete("diner2")
		return true
	if Quests.available("diner1"):
		await _say("diner1_offer")
		Quests.start("diner1")
		GameState.set_flag("brightside_open")
		return true
	if Quests.available("diner2"):
		await _say("diner2_offer")
		Quests.start("diner2")
		return true
	if Quests.available("diner3"):
		await _diner3_offer(room)
		return true
	if Quests.available("diner4") or Quests.state("diner4") == "failed":
		await _say("diner4_offer")
		var c: int = await world.ask(["dot", "neutral", "You staying for the dinner rush, hon?"], ["I'll be here", "Not yet"])
		if c != 0:
			return false      # "Not yet": Dot's usual menu, so the chain never blocks the food or the save
		await _say("diner4_start")
		Quests.start("diner4")
		return true
	return false

func _diner_supply(npc: NPC, key: String, line: String) -> bool:
	if not Quests.is_active("diner1") or Quests.step("diner1") >= 1 or GameState.has_key(key):
		return false
	await _say(line)
	GameState.give_key(key)
	_diner_supply_progress()
	return true

func _diner_supply_progress() -> void:
	if not Quests.is_active("diner1") or Quests.step("diner1") >= 1:
		return
	if GameState.has_key("coffee_sack") and GameState.has_key("egg_basket"):
		Quests.set_step("diner1", 1)
	else:
		Audio.sfx("quest_update")
		_toast("Got it. One more stop for Dot (1/2).")

func _flyers() -> int:
	var n := 0
	for k in ["flyer_k", "flyer_b", "flyer_g"]:
		if GameState.has_key(k):
			n += 1
	return n

## Inspector Pell is at the counter when Dot tells Nico about him.
func _diner3_offer(room: Node) -> void:
	var pell: NPC = room.find_npc("pell")
	if pell == null:
		pell = room.spawn_npc("pell", "pell", Vector2(470, 258), {"mode": "idle", "talk": false, "facing": -1})
	await _say("diner3_offer")
	Quests.start("diner3")
	if is_instance_valid(pell):
		pell.talkable = true

func _pell(_room: Node, _npc: NPC) -> void:
	if Quests.is_active("diner3") and GameState.has_key("pell_envelope"):
		await _say("diner3_pell")
		GameState.take_key("pell_envelope")
		GameState.set_flag("pell_flipped")
		Quests.complete("diner3")
		if _valid(_room) and is_instance_valid(_npc):
			Story._walk_off(_room, _npc, Vector2(-40, _npc.position.y))
		return
	await _say("diner3_pell_wait")

## Brightside's back office: a locked fight with the night crew, then the envelope.
func _diner_backdoor(room: Node) -> void:
	Story.busy = true
	room.set_cutscene(true)
	await _say("diner3_backdoor")
	if not _valid(room):
		return
	room.set_cutscene(false)
	var foes := [_foe(room, "grays_brawler", 2, {"name": "Night Manager"}), _foe(room, "grays_blocker", 2), _foe(room, "dogs_weapon", 2)]
	if not await Story._fight(room, foes, "Brightside's night crew won't let you leave!", [1, -1]):
		return
	if not await _wait(room, 0.5):
		return
	room.set_cutscene(true)
	await _say("diner3_found")
	if not _valid(room):
		return
	GameState.give_key("pell_envelope")
	if Quests.is_active("diner3"):
		Quests.set_step("diner3", 1)
	room.set_cutscene(false)
	Story.busy = false
	world.autosave()

## The dinner rush: two crews, then Gil Vance himself.
func _diner_brawl(room: Node) -> void:
	Story.busy = true
	var p: Player = room.player
	room.set_cutscene(true)
	await SceneFlow.fade_out(0.4)
	if not _valid(room):
		return
	var guests: Array = []
	for g in [["towna", Vector2(150, 300)], ["townb", Vector2(236, 318)], ["townd", Vector2(560, 304)]]:
		guests.append(room.spawn_npc(g[0], g[0], g[1], {"mode": "idle", "talk": false}))
	p.position = Vector2(300, 286)
	p.facing = 1
	await SceneFlow.fade_in(0.5)
	if not _valid(room):
		return
	await _say("diner4_rush")
	if not _valid(room):
		return
	# Gil watches from the door while his crews work; he only becomes a fighter for the last round.
	var gil_npc: NPC = room.spawn_npc("gil", "gil", Vector2(590, 268), {"mode": "idle", "talk": false, "facing": -1})
	await _say("diner4_crash")
	if not _valid(room):
		return
	for n in guests:
		if is_instance_valid(n):
			n.mode = "cower"
	room.set_cutscene(false)
	if not await Story._fight(room, [_foe(room, "dogs_brawler", 2, {"name": "Brightside Crew"}), _foe(room, "dogs_flanker", 2, {"name": "Brightside Crew"}), _foe(room, "dogs_weapon", 2, {"name": "Brightside Crew"})], "Not during the dinner rush!", [1, -1]):
		return
	if not await Story._fight(room, [_foe(room, "grays_brawler", 2, {"name": "Brightside Security"}), _foe(room, "grays_blocker", 2, {"name": "Brightside Security"}), _foe(room, "grays_thrower", 2, {"name": "Brightside Security"})], "Not during the dinner rush!", [1, -1]):
		return
	if not _valid(room):
		return
	room.set_cutscene(true)
	await _say("diner4_gil")
	if not _valid(room):
		return
	var gpos: Vector2 = gil_npc.position if is_instance_valid(gil_npc) else Vector2(590, 268)
	if is_instance_valid(gil_npc):
		room.remove_npc(gil_npc)
	var gil: Enemy = room.spawn_enemy("gil", room.clamp_ground(gpos), {"hp_mult": boss_hp_mult(room, 2)})
	gil.facing = -1
	gil.leash = true
	room.set_cutscene(false)
	Audio.play_music("boss", 0.5)
	var helper: Enemy = Story._spawn_from_side(room, "dogs_brawler", -1, {"tier": fight_tier(room, 2), "name": "Brightside Crew"})
	room.boss_actors = [gil]
	room.boss_active = true
	world.boss_bar([gil])
	room.lock_exits(true, "Gil Vance is still standing!")
	if not await Story._await_clear(room, [gil, helper]):
		return
	room.boss_active = false
	room.boss_actors.clear()
	world.boss_bar(null)
	room.lock_exits(false)
	if not await _wait(room, 0.8):
		return
	Audio.play_music("safe_hub", 1.0)
	room.set_cutscene(true)
	for n in guests:
		if is_instance_valid(n):
			n.mode = "idle"
	await _say("diner4_after")
	if not _valid(room):
		return
	GameState.set_flag("brightside_closed")
	Quests.complete("diner4")
	room.set_cutscene(false)
	Story.busy = false

# ============================================================================ Bellwether in Colour (Kiki)
## Each wall (tools/art2/env/murals_chain.py, in world units): where the mural starts and how wide it is, the
## street's own tier, and the crew that comes to stop her.
const PAINT := {
	"paint1": {"room": "iy_foundry", "l": 1175.0, "w": 180.0, "tier": 3, "item": "furnace_orange",
		"crew": ["yard_brawler", "yard_weapon", "yard_flanker", "yard_thrower"]},
	"paint2": {"room": "nm_arcade", "l": 940.0, "w": 315.0, "tier": 4, "item": "uv_lamps",
		"crew": ["saints_flanker", "saints_brawler", "saints_weapon", "saints_thrower"]},
	"paint3": {"room": "fr_dockgate", "l": 640.0, "w": 360.0, "tier": 5, "item": "marine_paint",
		"crew": ["grays_blocker", "grays_brawler", "grays_thrower", "grays_weapon"]},
	"paint4": {"room": "ul_station", "l": 611.0, "w": 219.0, "tier": 5, "item": "line_photo",
		"crew": ["moles_brawler", "moles_flanker", "moles_heavy", "moles_weapon"]},
}
const PAINT_ORDER := ["paint1", "paint2", "paint3", "paint4"]
## Who hands Nico each wall's paint (or, for the last wall, a photo).
const PAINT_FETCH := {"hank": "paint1", "marv": "paint2", "gus": "paint3", "otis": "paint4"}
const PAINT_SECONDS := 45.0      # one wall, painted without a single interruption
const PAINT_GUARD := 70.0        # anyone from the crew this close to Kiki stops her brush
const PAINT_CROWD := 3           # this many of them on their feet and she slows to half speed
const PAINT_MAX_ALIVE := 4
const PAINT_Y := 232.0
const PAINT_LAG := [0.0, 0.07, 0.03, 0.11, 0.05, 0.13, 0.02, 0.09]   # a ragged, brushed edge, strip by strip
var paint_running := ""

func _kiki(_room: Node, _npc: NPC) -> bool:
	for qid in PAINT_ORDER:
		if Quests.is_active(qid):
			await _say(qid + ("_ready" if Quests.step(qid) >= 1 else "_wait"))
			return true
	for qid in PAINT_ORDER:
		if Quests.available(qid):
			await _say(qid + "_offer")
			Quests.start(qid)
			return true
	return false      # Wet Paint and her usual chat (Story._kiki)

func _paint_fetch(npc: NPC) -> bool:
	var qid: String = PAINT_FETCH[npc.npc_id]
	if not Quests.is_active(qid) or Quests.step(qid) >= 1:
		return false
	if npc.npc_id == "marv" and Quests.is_active("score") and not GameState.has_key("arcade_log"):
		return false      # the high-score case asks Marv first; the lamps are there next time
	await _say(qid + "_fetch")
	GameState.give_key(str(PAINT[qid].item))
	Quests.set_step(qid, 1)
	# Otis is on the same platform as the last wall: Kiki comes down the stairs to meet Nico there
	var room: Node = npc.room
	if _valid(room) and room.room_id == str(PAINT[qid].room) and room.find_npc("kiki") == null:
		var k: NPC = room.spawn_npc("kiki", "kiki", Vector2(room.cam_right() + 30.0, PAINT_Y), {"mode": "idle", "talk": false, "facing": -1})
		_stroll(room, k, _paint_x(qid, _paint_pct(qid)))
	return true

## How much of a wall is painted (0..1). Kept in the quest's data as per-mille, since saves store whole numbers.
func _paint_pct(qid: String) -> float:
	var q: Dictionary = GameState.quests.get(qid, {})
	var d: Dictionary = q.get("data", {})
	return clampf(float(d.get("paint", 0)) / 1000.0, 0.0, 1.0)

func _paint_store(qid: String, pct: float) -> void:
	if GameState.quests.has(qid):
		if not GameState.quests[qid].has("data"):
			GameState.quests[qid]["data"] = {}
		GameState.quests[qid].data["paint"] = int(round(pct * 1000.0))

func _paint_x(qid: String, pct: float) -> float:
	var c: Dictionary = PAINT[qid]
	return float(c.l) + 18.0 + (float(c.w) - 36.0) * pct

## Kiki is already at the wall, with her rollers, when Nico arrives with the paint; a wall begun earlier shows as far
## as she got.
func _paint_room_enter(room: Node) -> void:
	for qid in PAINT_ORDER:
		if room.room_id != str(PAINT[qid].room) or not Quests.is_active(qid) or Quests.step(qid) < 1:
			continue
		var pct := _paint_pct(qid)
		if room.find_npc("kiki") == null:
			room.spawn_npc("kiki", "kiki", Vector2(_paint_x(qid, pct), PAINT_Y), {"mode": "idle", "talk": false, "facing": -1})
		if pct > 0.0:
			_paint_reveal(room, qid, pct)

## The unfinished mural is drawn as eight strips, each uncovered from the left a little ahead of or behind the others,
## so the wet edge looks brushed rather than wiped. The strips live on the mural's own layer.
func _paint_strips(room: Node, qid: String) -> Array:
	if room == null or room.vis == null:
		return []
	for L in room.vis.layers:
		if str(L.get("name", "")) != "mural_" + qid:
			continue
		var node: Node2D = L.node
		if node.has_meta("strips"):
			return node.get_meta("strips")
		if node.get_child_count() == 0:
			return []
		var spr := node.get_child(node.get_child_count() - 1) as Sprite2D
		if spr == null or spr.texture == null:
			return []
		var th := float(spr.texture.get_height())
		var strips: Array = []
		for i in PAINT_LAG.size():
			var y0 := floorf(th * i / PAINT_LAG.size())
			var y1 := floorf(th * (i + 1) / PAINT_LAG.size())
			var st := Sprite2D.new()
			st.texture = spr.texture
			st.centered = false
			st.scale = spr.scale
			st.region_enabled = true
			st.region_rect = Rect2(0, y0, 0, y1 - y0)
			st.position = spr.position + Vector2(0, y0 * spr.scale.y)
			st.visible = false
			st.set_meta("lag", PAINT_LAG[i])
			node.add_child(st)
			strips.append(st)
		spr.visible = false
		node.visible = true
		node.set_meta("strips", strips)
		node.set_meta("mural", spr)
		return strips
	return []

func _paint_reveal(room: Node, qid: String, pct: float) -> void:
	for st in _paint_strips(room, qid):
		if not is_instance_valid(st):
			continue
		var tw := float(st.texture.get_width())
		var w := clampf(pct * 1.15 - float(st.get_meta("lag")), 0.0, 1.0) * tw
		st.visible = w >= 1.0
		st.region_rect = Rect2(0, st.region_rect.position.y, w, st.region_rect.size.y)

## The finished wall: the strips go and the mural layer shows as any later visit builds it (quest:paintN=done).
func _paint_finish_art(room: Node, qid: String) -> void:
	for L in room.vis.layers:
		if str(L.get("name", "")) != "mural_" + qid:
			continue
		var node: Node2D = L.node
		if node.has_meta("strips"):
			for st in node.get_meta("strips"):
				if is_instance_valid(st):
					st.queue_free()
			var spr = node.get_meta("mural")
			if is_instance_valid(spr):
				spr.visible = true
			node.remove_meta("strips")
			node.remove_meta("mural")
	room.vis.refresh_state()

## Hold the wall: Kiki paints her way along it while the district's crew comes in from both sides. Anyone from the
## crew near her stops the brush (taggers walk straight to the wall until Nico hits them), and a crowd slows her down.
## The work is saved as it goes, so a knockout costs the fight, not the paint.
func _paint_wall(room: Node, qid: String) -> void:
	var cfg: Dictionary = PAINT[qid]
	Story.busy = true
	while _valid(room) and room.combat_active():
		await get_tree().physics_frame      # a street wave already on its feet is finished first
	if not _valid(room) or not Quests.is_active(qid) or Quests.step(qid) < 1:
		Story.busy = false
		return
	for wv in room.enc.get("waves", []):
		room.waves_done[wv.id] = true       # this visit, the street belongs to the painting
	var pct := _paint_pct(qid)
	var kiki: NPC = room.find_npc("kiki")
	if kiki == null:
		kiki = room.spawn_npc("kiki", "kiki", Vector2(_paint_x(qid, pct), PAINT_Y), {"mode": "idle", "talk": false, "facing": -1})
	kiki.talkable = false
	room.set_cutscene(true)
	room.player.facing = 1 if kiki.position.x > room.player.position.x else -1
	await _say(qid + "_start" if pct <= 0.0 else "paint_wall_back")
	if not _valid(room):
		return
	room.set_cutscene(false)
	room.lock_exits(true, "Kiki's still painting!")
	_paint_reveal(room, qid, pct)
	paint_running = qid
	if world and world.hud:
		world.hud.set_timer("MURAL %d%%" % int(pct * 100.0))
	var crew: Array = cfg.crew
	var tier := fight_tier(room, int(cfg.tier))
	var spawned := 0
	var next_spawn := 0.6
	var side := 1
	var flagged := {}
	var dt := 1.0 / 60.0
	while pct < 1.0:
		await get_tree().physics_frame
		if not _valid(room) or paint_running != qid:
			return
		dt = get_physics_process_delta_time()
		# the crew
		next_spawn -= dt
		if next_spawn <= 0.0 and room.enemies_alive() < PAINT_MAX_ALIVE:
			var e: Enemy = Story._spawn_from_side(room, str(crew[spawned % crew.size()]), side, {"tier": tier})
			if spawned % 3 == 0:
				e.seek_spot = Vector2(kiki.position.x + 26.0 * side, PAINT_Y + 8.0)
			spawned += 1
			side = -side
			next_spawn = 4.5 if pct < 0.5 else 3.5
			if spawned == 1:
				next_spawn = 0.8      # open with two of them
		# the brush
		var near := false
		var alive := 0
		for a in room.actors:
			if not (a is Enemy) or a.dead or a.team != Actor.TEAM_ENEMY:
				continue
			alive += 1
			var en := a as Enemy
			if en.seek_spot != Vector2.INF:
				en.seek_spot = Vector2(kiki.position.x + 26.0 * signf(en.seek_spot.x - kiki.position.x + 0.01), PAINT_Y + 8.0)
			if absf(en.position.x - kiki.position.x) < PAINT_GUARD and absf(en.position.y - kiki.position.y) < 40.0:
				near = true
				if not flagged.has(en.get_instance_id()):
					flagged[en.get_instance_id()] = true
					room.float_text(en.position + Vector2(0, -56), "On the wall!", UIKit.CREAM)
		var rate := 1.0 / PAINT_SECONDS
		var note := ""
		if near:
			rate = 0.0
			note = "  -  get them off Kiki!"
		elif alive >= PAINT_CROWD:
			rate *= 0.5
			note = "  -  too many of them!"
		pct = minf(1.0, pct + rate * dt)
		_paint_store(qid, pct)
		_paint_reveal(room, qid, pct)
		kiki.position.x = move_toward(kiki.position.x, _paint_x(qid, pct), 0.6)
		kiki.facing = 1
		if world and world.hud:
			world.hud.set_timer("MURAL %d%%%s" % [int(pct * 100.0), note])
	# done painting: the ones still here are just a fight now
	paint_running = ""
	if world and world.hud:
		world.hud.set_timer("")
	for a in room.actors:
		if a is Enemy:
			(a as Enemy).seek_spot = Vector2.INF
	while _valid(room) and room.enemies_alive() > 0:
		await get_tree().physics_frame
	if not _valid(room):
		return
	room.lock_exits(false)
	if not await _wait(room, 0.6):
		return
	room.set_cutscene(true)
	if qid == "paint4":
		var otis: NPC = room.find_npc("otis")
		if otis != null:
			await _stroll(room, otis, kiki.position.x - 70.0)
	if not _valid(room):
		return
	await _say(qid + "_done")
	if not _valid(room):
		return
	GameState.take_key(str(cfg.item))
	Quests.complete(qid)
	_paint_finish_art(room, qid)
	room.set_cutscene(false)
	if is_instance_valid(kiki):
		Story._walk_off(room, kiki, Vector2(room.cam_right() + 40.0, kiki.position.y))
	Story.busy = false
	world.autosave()

## A short walk for an NPC who stays in the room afterwards.
func _stroll(room: Node, a: Actor, x: float) -> void:
	var guard := 0
	while _valid(room) and is_instance_valid(a) and absf(a.position.x - x) > 3.0 and guard < 600:
		var d := signf(x - a.position.x)
		a.position.x += d * 1.2
		a.facing = int(d)
		a._update_visual()
		guard += 1
		await get_tree().physics_frame

# ============================================================================ The Last Run (Otis)
## Number 9 (rooms.json ul_train) is a scene-only room: three cars with no exits, entered from Otis's platform.
## The car fights start as Nico walks forward through each car; Otis drives from the cab at the far end.
const TRAIN_ROOM := "ul_train"
const TRAIN_HOME := "x:520"          # where Number 9 lets Nico off at Kessler St. Station
const TRAIN_CARS := [120.0, 560.0, 1040.0]
const TRAIN_CAB_X := 1405.0
const TRAIN_TIER := 5
var night_run := false               # a repeat ride after the last run, started from Otis's question

func _otis(room: Node, npc: NPC) -> bool:
	if npc.escort:
		await _say("train3_walk")
		return true
	if Quests.is_active("paint4") and Quests.step("paint4") == 0:
		return await _paint_fetch(npc)
	if Quests.is_active("train1"):
		if GameState.has_key("deadman_handle"):
			await _say("train1_return")
			GameState.take_key("deadman_handle")
			Quests.complete("train1")
		else:
			await _say("train1_wait")
		return true
	if Quests.is_active("train2"):
		match Quests.step("train2"):
			0: await _say("train2_wait0")
			1: await _say("train2_wait1")
			_:
				await _say("train2_return")
				Quests.complete("train2")
		return true
	if Quests.available("train3") or Quests.state("train3") == "failed":
		if Quests.state("train3") != "failed":
			await _say("train3_offer")
		var c: int = await world.ask(["otis", "neutral", "Walk the line with me?"], ["Let's walk", "Not yet"])
		if c == 0 and _valid(room):
			Quests.start("train3")
			await _say("train3_start")
			if _valid(room):
				var pos: Vector2 = npc.position
				room.remove_npc(npc)
				_train_escort(room, pos)
				world.hint("Walk Otis east through Service Tunnel 3. The Moles will go for him!", 7.0)
		return true
	if Quests.available("train4") or Quests.is_active("train4"):
		if Quests.available("train4"):
			await _say("train4_offer")
		else:
			await _say("train4_again")
		var c: int = await world.ask(["otis", "happy", "Ride Number 9?"], ["All aboard", "Not yet"])
		if c == 0 and _valid(room):
			if not Quests.is_active("train4"):
				Quests.start("train4")
			await _say("train4_depart")
			world.change_room(TRAIN_ROOM, "west")
		return true
	if Quests.state("train4") == "done":
		await _say("night_offer")
		var c: int = await world.ask(["otis", "neutral", "Night run?"], ["Night run", "Not tonight"])
		if c == 0 and _valid(room):
			night_run = true
			await _say("night_depart")
			world.change_room(TRAIN_ROOM, "west")
		return true
	for qid in ["train1", "train2"]:
		if Quests.available(qid):
			await _say(qid + "_offer")
			Quests.start(qid)
			return true
	return false      # Last Train Home (the punch) and his usual chat

func _train_escort(room: Node, pos: Vector2) -> NPC:
	var o: NPC = room.spawn_npc("otis", "otis", room.clamp_ground(pos), {"mode": "follow", "escort": true,
		"hp": 120 + 20 * fight_tier(room, TRAIN_TIER), "talk": true, "label": "Talk to Otis"})
	o.follow_target = room.player
	o.walk_speed = 66.0
	return o

## Otis on the line: he follows Nico through the station and the tunnel, and goes home from anywhere else.
## Number 9: whichever ride is due starts as Nico boards; with none due (an old save made aboard), he steps off.
func _train_room_enter(room: Node) -> void:
	var rid: String = room.room_id
	if Quests.is_active("train3"):
		if rid in ["ul_station", "ul_tunnel"]:
			var p: Player = room.player
			_train_escort(room, p.position + Vector2(-30.0 * p.facing, -6.0))
			for wv in room.enc.get("waves", []):
				if bool(wv.get("respawn", false)):
					room.waves_done[wv.id] = true    # this walk, the Moles come where Otis stops to look
		else:
			Quests.fail("train3")
			_toast("Otis wouldn't leave the line and went back to the platform. Talk to him to try again.")
	if rid != TRAIN_ROOM:
		return
	room.set_cutscene(true)          # set before the room's first autosave check
	if Quests.is_active("train4"):
		_train_run(room, false)
	elif night_run and Quests.state("train4") == "done":
		_train_run(room, true)
	else:
		_train_leave(room)

func _train_leave(room: Node) -> void:
	await get_tree().process_frame
	if _valid(room):
		world.change_room("ul_station", TRAIN_HOME)

func escort_down(room: Node, n: NPC) -> bool:
	if n.npc_id != "otis" or not Quests.is_active("train3"):
		return false
	Quests.fail("train3")
	await _say("train3_fail")
	if _valid(room) and is_instance_valid(n):
		room.remove_npc(n)
	return true

func _train_switch(room: Node) -> void:
	Story.busy = true
	if not await _wait(room, 0.4):
		return
	room.set_cutscene(true)
	await _say("train2_switch")
	if not _valid(room):
		return
	room.set_cutscene(false)
	var t := fight_tier(room, 4)
	var crew := []
	for id in ["yard_brawler", "yard_heavy", "yard_weapon", "yard_flanker", "yard_thrower"]:
		crew.append({"id": id, "tier": t, "name": "Copper Crew"})
	if not await Story._fight(room, crew, "Not with the copper crew in here!", [1, 1, -1, 1, -1]):
		return
	if not await _wait(room, 0.6):
		return
	room.set_cutscene(true)
	await room.walk_to(room.player, Vector2(640.0, room.walk_top + 6.0), 90.0)
	if not _valid(room):
		return
	room.player.facing = 1
	room.shake(4)
	Audio.sfx("metal_clang")
	await _say("train2_breaker")
	if not _valid(room):
		return
	Quests.set_step("train2", 2)
	room.set_cutscene(false)
	Story.busy = false
	world.autosave()

const TRAIN_WALK_LINES := ["", "train3_moles1", "train3_moles2", "train3_moles3"]
func _train_walk(room: Node, n: int) -> void:
	var o: NPC = room.find_npc("otis")
	if o == null or o.dead or not Quests.is_active("train3"):
		return
	Story.busy = true
	while _valid(room) and room.combat_active():
		await get_tree().physics_frame
	if not _valid(room):
		return
	# Otis catches up first, so the stop happens where Nico can see him
	room.set_cutscene(true)
	if is_instance_valid(o) and not o.dead and absf(o.position.x - room.player.position.x) > 90.0:
		await room.walk_to(o, room.clamp_ground(room.player.position + Vector2(-40.0, -4.0)), 120.0)
		if not _valid(room):
			return
	await _say(TRAIN_WALK_LINES[n])
	if not _valid(room):
		return
	room.set_cutscene(false)
	if not is_instance_valid(o) or o.dead:
		Story.busy = false
		return
	var t := fight_tier(room, TRAIN_TIER)
	var foes: Array = []
	var sides: Array = [1]
	match n:
		1:
			for id in ["moles_brawler", "moles_flanker", "moles_thrower"]:
				foes.append({"id": id, "tier": t})
			sides = [1, 1, -1]
		2:
			# he stops to shift a tie off the track, so for this one he can't keep behind Nico
			o.mode = "idle"
			for id in ["moles_weapon", "moles_flanker", "moles_brawler", "moles_heavy"]:
				foes.append({"id": id, "tier": t})
			sides = [-1, 1, -1, 1]
		3:
			for id in ["moles_blocker", "moles_heavy", "moles_flanker", "moles_thrower"]:
				foes.append({"id": id, "tier": t})
			sides = [1, -1, 1, 1]
	var ok: bool = await Story._fight(room, foes, "Not with Otis out here on the track!", sides)
	if not ok or not _valid(room):
		return
	if is_instance_valid(o) and not o.dead:
		o.mode = "follow"
		o.follow_target = room.player
	Story.busy = false

func _train_walk_end(room: Node) -> void:
	var o: NPC = room.find_npc("otis")
	if o == null or o.dead or not Quests.is_active("train3"):
		return
	Story.busy = true
	var guard := 0
	while _valid(room) and (room.combat_active() or (is_instance_valid(o) and absf(o.position.x - room.player.position.x) > 110.0 and guard < 480)):
		guard += 1
		await get_tree().physics_frame
	if not _valid(room) or not is_instance_valid(o) or o.dead or not Quests.is_active("train3"):
		Story.busy = false
		return
	room.set_cutscene(true)
	o.mode = "idle"
	o.facing = 1
	room.player.facing = 1
	await _say("train3_done")
	if not _valid(room):
		return
	Quests.complete("train3")
	room.set_cutscene(false)
	if is_instance_valid(o):
		Story._walk_off(room, o, Vector2(room.cam_left() - 40.0, o.position.y))
	Story.busy = false
	world.autosave()

## A ride on Number 9. The story run ends with Rail Dog Lutz in the last car; a night run is three crews for pay.
func _train_run(room: Node, night: bool) -> void:
	var otis: NPC = room.spawn_npc("otis", "otis", Vector2(TRAIN_CAB_X, 250.0), {"mode": "idle", "talk": false, "facing": 1})
	await get_tree().process_frame
	if not _valid(room):
		return
	Story.busy = true
	await _say("night_depart" if night else "train4_board")
	if not _valid(room):
		return
	room.set_cutscene(false)
	_train_lurch(room)
	var t := fight_tier(room, TRAIN_TIER)
	var crew := "Night Crew" if night else "Scrap Crew"
	var lock := "Number 9's moving. The only way is through them!"
	# car 1: they come up through the rear gangway
	if not await _train_reach(room, TRAIN_CARS[0]):
		return
	var c1: Array = ["grays_brawler", "grays_weapon", "grays_flanker"] if not night else ["moles_brawler", "grays_flanker", "moles_weapon"]
	if not await Story._fight(room, _train_foes(c1, t, crew), lock, [-1, 1, -1]):
		return
	# car 2
	if not await _train_reach(room, TRAIN_CARS[1]):
		return
	if not night:
		await _say("train4_car2")
		if not _valid(room):
			return
	var c2: Array = ["grays_blocker", "grays_thrower", "moles_brawler", "grays_brawler"] if not night else ["grays_blocker", "moles_thrower", "grays_weapon", "moles_flanker"]
	if not await Story._fight(room, _train_foes(c2, t, crew), lock, [1, -1, 1, -1]):
		return
	# car 3
	if not await _train_reach(room, TRAIN_CARS[2]):
		return
	if night:
		var c3: Array = _train_foes(["grays_heavy", "moles_heavy", "grays_thrower", "moles_brawler"], t, crew)
		c3[0]["name"] = "Night Boss"
		c3[0]["hp_mult"] = 1.6
		if not await Story._fight(room, c3, lock, [1, -1, 1, -1]):
			return
	elif not await _train_lutz(room, t):
		return
	if not await _wait(room, 0.8):
		return
	room.set_cutscene(true)
	Audio.sfx("bus_horn")
	room.shake(3)
	if night:
		await _say("night_done")
		if not _valid(room):
			return
		var pay := 40 + 15 * t
		GameState.add_cash(pay)
		GameState.stats["night_runs"] = int(GameState.stats.get("night_runs", 0)) + 1
		_toast("Night run: +$%d" % pay, UIKit.MUSTARD)
		night_run = false
	else:
		await _say("train4_done")
		if not _valid(room):
			return
		Quests.complete("train4")
	Story.busy = false
	world.change_room("ul_station", TRAIN_HOME)

func _train_foes(ids: Array, t: int, crew: String) -> Array:
	var out: Array = []
	for id in ids:
		out.append({"id": id, "tier": t, "name": crew})
	return out

## Waits until Nico has walked up to a car's fight line.
func _train_reach(room: Node, x: float) -> bool:
	while _valid(room) and room.player.position.x < x:
		await get_tree().physics_frame
	return _valid(room)

## Number 9 rides rough: a lurch every few seconds while the ride lasts.
func _train_lurch(room: Node) -> void:
	while _valid(room) and room.room_id == TRAIN_ROOM:
		if not await _wait(room, randf_range(4.5, 8.0)):
			return
		if room.cutscene:
			continue
		room.shake(2)
		Audio.sfx("metal_clang", -14.0)

func _train_lutz(room: Node, t: int) -> bool:
	room.set_cutscene(true)
	var lpos := Vector2(1290.0, 262.0)
	var npc: NPC = room.spawn_npc("lutz", "lutz", lpos, {"mode": "idle", "talk": false, "facing": -1})
	room.focus_camera(1200.0)
	await _say("train4_lutz")
	if not _valid(room):
		return false
	room.release_camera()
	if is_instance_valid(npc):
		room.remove_npc(npc)
	var lutz: Enemy = room.spawn_enemy("lutz", room.clamp_ground(lpos), {"hp_mult": boss_hp_mult(room, TRAIN_TIER)})
	lutz.facing = -1
	lutz.leash = true
	room.set_cutscene(false)
	Audio.play_music("boss", 0.5)
	var helper: Enemy = Story._spawn_from_side(room, "grays_brawler", -1, {"tier": t, "name": "Scrap Crew"})
	room.boss_actors = [lutz]
	room.boss_active = true
	world.boss_bar([lutz])
	room.lock_exits(true, "Rail Dog Lutz is still standing!")
	var list: Array = [lutz, helper]
	var called := false
	while _valid(room):
		var alive := false
		for e in list:
			if is_instance_valid(e) and not e.dead:
				alive = true
		if not alive:
			break
		# half health: he calls the rest of his crew down off the roof, one from each end
		if not called and is_instance_valid(lutz) and not lutz.dead and lutz.hp * 2 <= lutz.max_hp:
			called = true
			room.float_text(lutz.position + Vector2(0, -64), "Boys! Off the roof!", UIKit.CREAM)
			list.append(Story._spawn_from_side(room, "grays_flanker", 1, {"tier": t, "name": "Scrap Crew"}))
			list.append(Story._spawn_from_side(room, "grays_weapon", -1, {"tier": t, "name": "Scrap Crew"}))
		await get_tree().physics_frame
	if not _valid(room):
		return false
	room.boss_active = false
	room.boss_actors.clear()
	world.boss_bar(null)
	room.lock_exits(false)
	Audio.play_music("underline", 1.0)
	return true

# ============================================================================ Cold Cases (Officer Price)
## After the ending Price has a booth at the Lucky Spoon and a copy of Rook's ledger. Three old cases, then the man
## behind them; the last part ends with Nico's choice, kept as a flag (fell_arrested, fell_exposed or fell_paid).
const CASES := ["case1", "case2", "case3", "case4"]
## The fish hall fire's witnesses, as bits in case1's quest data.
const CASE_WITNESS := {"fong": 1, "sal": 2, "hollis": 4}
const CASE_TIER := 6
const FELL_BRIBE := 600

func _price(_room: Node, _npc: NPC) -> bool:
	if Quests.is_active("case1"):
		if Quests.step("case1") >= 1:
			await _say("case1_return")
			Quests.complete("case1")
		else:
			await _say("case1_wait")
		return true
	if Quests.is_active("case2"):
		match Quests.step("case2"):
			0: await _say("case2_wait")
			1: await _say("case2_wait1")
			_:
				await _say("case2_return")
				GameState.take_key("locker_tag")
				GameState.take_key("dukes_letter")
				Quests.complete("case2")
		return true
	if Quests.is_active("case3"):
		if Quests.step("case3") >= 1:
			await _say("case3_return")
			GameState.take_key("chop_logbook")
			Quests.complete("case3")
		else:
			await _say("case3_wait")
		return true
	if Quests.is_active("case4"):
		await _say("case4_wait")
		return true
	for qid in CASES:
		if Quests.available(qid):
			await _say(qid + "_offer")
			Quests.start(qid)
			return true
	return false      # her booth chat (dialogue.json npc.price)

## A quest's own data (saved with it as whole numbers), created on first use.
func _qdata(qid: String) -> Dictionary:
	var q: Dictionary = GameState.quests.get(qid, {})
	if q.is_empty():
		return {}
	if not q.has("data") or typeof(q.data) != TYPE_DICTIONARY:
		q["data"] = {}
	return q.data

func _case_witnesses() -> int:
	var bits := int(_qdata("case1").get("w", 0)) if Quests.is_active("case1") else 0
	return int(bits & 1 != 0) + int(bits & 2 != 0) + int(bits & 4 != 0)

func _case_witness(npc: NPC) -> bool:
	if npc.escort or not Quests.is_active("case1") or Quests.step("case1") != 0:
		return false
	var bit: int = CASE_WITNESS[npc.npc_id]
	var d: Dictionary = _qdata("case1")
	var bits := int(d.get("w", 0))
	if bits & bit:
		return false      # already asked: their usual counter or chat
	await _say("case1_" + npc.npc_id)
	d["w"] = bits | bit
	if _case_witnesses() >= 3:
		Quests.set_step("case1", 1)
	else:
		_toast("Witnesses (%d/3)" % _case_witnesses())
	return true

func _case_chop(room: Node) -> void:
	Story.busy = true
	while _valid(room) and room.combat_active():
		await get_tree().physics_frame
	if not _valid(room) or not Quests.is_active("case3") or GameState.has_key("chop_logbook"):
		Story.busy = false
		return
	room.set_cutscene(true)
	await _say("case3_chop")
	if not _valid(room):
		return
	room.set_cutscene(false)
	var t := fight_tier(room, CASE_TIER)
	var crew: Array = [_foe(room, "saints_heavy", CASE_TIER, {"name": "Chop Boss", "hp_mult": 2.0, "drops": [{"key": "chop_logbook"}]}),
		_foe(room, "saints_weapon", t, {"name": "Chop Crew"}), _foe(room, "saints_weapon", t, {"name": "Chop Crew"}),
		_foe(room, "saints_thrower", t, {"name": "Chop Crew"})]
	if not await Story._fight(room, crew, "The chop crew wants their book back!", [1, 1, -1, 1]):
		return
	Story.busy = false

func _case_fell(room: Node) -> void:
	Story.busy = true
	while _valid(room) and room.combat_active():
		await get_tree().physics_frame
	if not _valid(room) or not Quests.is_active("case4"):
		Story.busy = false
		return
	var t := fight_tier(room, CASE_TIER)
	room.set_cutscene(true)
	var fpos := Vector2(minf(room.player.position.x + 300.0, room.width - 60.0), 262.0)
	var fell_npc: NPC = room.spawn_npc("fell", "fell", room.clamp_ground(fpos), {"mode": "idle", "talk": false, "facing": -1})
	room.focus_camera(fpos.x - 120.0)
	await _say("case4_arrive")
	if not _valid(room):
		return
	room.release_camera()
	room.set_cutscene(false)
	var crew: Array = [_foe(room, "grays_brawler", CASE_TIER, {"name": "Fell's Driver", "hp_mult": 1.5}),
		_foe(room, "grays_blocker", t, {"name": "Gray Jacket"}), _foe(room, "grays_weapon", t, {"name": "Gray Jacket"})]
	if not await Story._fight(room, crew, "Fell's men are between you and the gate!", [1, -1, 1]):
		return
	room.set_cutscene(true)
	# Fell walks over to Nico, wherever the fight ended up, so his speech isn't given from off-screen
	if is_instance_valid(fell_npc):
		var side := 1.0 if fell_npc.position.x >= room.player.position.x else -1.0
		if absf(fell_npc.position.x - room.player.position.x) > 320.0:
			fell_npc.position.x = room.player.position.x + side * 320.0
		var tx := clampf(room.player.position.x + side * 150.0, 40.0, room.width - 40.0)
		await room.walk_to(fell_npc, room.clamp_ground(Vector2(tx, fell_npc.position.y)), 80.0)
		if not _valid(room):
			return
		if is_instance_valid(fell_npc):
			fell_npc.facing = -int(side)
			room.focus_camera((room.player.position.x + fell_npc.position.x) * 0.5)
	await _say("case4_fell")
	if not _valid(room):
		return
	room.release_camera()
	if is_instance_valid(fell_npc):
		fpos = fell_npc.position
		room.remove_npc(fell_npc)
	var fell: Enemy = room.spawn_enemy("fell", room.clamp_ground(fpos), {"hp_mult": boss_hp_mult(room, CASE_TIER)})
	fell.facing = -1
	fell.leash = true
	room.set_cutscene(false)
	Audio.play_music("boss", 0.5)
	room.boss_actors = [fell]
	room.boss_active = true
	world.boss_bar([fell])
	room.lock_exits(true, "Ambrose Fell is still standing!")
	var list: Array = [fell]
	var called := false
	while _valid(room):
		var alive := false
		for e in list:
			if is_instance_valid(e) and not e.dead:
				alive = true
		if not alive:
			break
		if not called and is_instance_valid(fell) and not fell.dead and fell.hp * 2 <= fell.max_hp:
			called = true
			room.float_text(fell.position + Vector2(0, -64), "Gentlemen!", UIKit.CREAM)
			list.append(Story._spawn_from_side(room, "grays_flanker", 1, {"tier": t, "name": "Gray Jacket"}))
			list.append(Story._spawn_from_side(room, "grays_thrower", -1, {"tier": t, "name": "Gray Jacket"}))
		await get_tree().physics_frame
	if not _valid(room):
		return
	room.boss_active = false
	room.boss_actors.clear()
	world.boss_bar(null)
	if not await _wait(room, 0.8):
		return
	world.play_room_music(1.0)
	room.set_cutscene(true)
	# he gets up on his knees to bargain
	if is_instance_valid(fell):
		fpos = fell.position
		room.remove_actor(fell)
	# a last hit can knock him past the camera edge; he begs where Nico can see him
	fpos.x = clampf(fpos.x, room.cam_left() + 70.0, room.cam_right() - 70.0)
	var face := -1 if fpos.x >= room.player.position.x else 1
	fell_npc = room.spawn_npc("fell", "fell", room.clamp_ground(fpos), {"mode": "cower", "talk": false, "facing": face})
	await _say("case4_beaten")
	if not _valid(room):
		return
	var c: int = await world.ask(["fell", "neutral", "Well? What will it be?"], ["Call Price", "Give Tess the files", "Take the money"])
	if not _valid(room):
		return
	match c:
		0:
			var pr: NPC = room.spawn_npc("price", "price", Vector2(room.cam_left() - 30.0, fpos.y + 6.0), {"mode": "idle", "talk": false})
			await room.walk_to(pr, room.clamp_ground(Vector2(fpos.x - 46.0, pr.position.y)), 70.0)
			if not _valid(room):
				return
			fell_npc.mode = "idle"
			await _say("case4_arrest")
			if not _valid(room):
				return
			GameState.set_flag("fell_arrested")
			GameState.give_gear("price_coat")
			Quests.complete("case4")
			Story._walk_off(room, pr, Vector2(room.cam_left() - 40.0, pr.position.y))
			Story._walk_off(room, fell_npc, Vector2(room.cam_left() - 40.0, fell_npc.position.y))
		1:
			await _say("case4_tess")
			if not _valid(room):
				return
			GameState.set_flag("fell_exposed")
			GameState.give_gear("price_coat")
			Quests.complete("case4")
			fell_npc.mode = "idle"
			Story._walk_off(room, fell_npc, Vector2(room.cam_right() + 40.0, fell_npc.position.y))
		_:
			await _say("case4_money")
			if not _valid(room):
				return
			GameState.set_flag("fell_paid")
			GameState.add_cash(FELL_BRIBE)
			_toast("+$%d from Ambrose Fell" % FELL_BRIBE, UIKit.MUSTARD)
			Quests.complete("case4")
			fell_npc.mode = "idle"
			Story._walk_off(room, fell_npc, Vector2(room.cam_right() + 40.0, fell_npc.position.y))
	room.lock_exits(false)
	room.set_cutscene(false)
	Story.busy = false
	world.autosave()
