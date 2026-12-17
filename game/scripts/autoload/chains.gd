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

func _say(id: String) -> void:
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
			return await _diner_supply(npc, "coffee_sack", "diner1_fong")
		"alvarez":
			return await _diner_supply(npc, "egg_basket", "diner1_alvarez")
		"pell":
			await _pell(room, npc)
			return true
	return false

func on_event(room: Node, id: String) -> bool:
	match id:
		"dn_backdoor": await _diner_backdoor(room)
		"dn_brawl": await _diner_brawl(room)
		_: return false
	return true

func on_wave_clear(_room: Node, _wid: String) -> void:
	pass

func on_room_enter(_room: Node) -> void:
	pass

## Ground pickups that count toward a chain step. Returns true when the key was one of ours.
func on_key_item(id: String) -> bool:
	match id:
		"coffee_sack", "egg_basket":
			_diner_supply_progress()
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
	return ""

## Safe rooms normally send a knocked-out Nico back to the last street; a chain fight inside one retries in place.
func retry_ok(room: Node) -> bool:
	return room.room_id == "int_diner" and Quests.is_active("diner4")

func on_defeat_reset(retrying: bool = false) -> void:
	if world and world.hud:
		world.hud.set_timer("")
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
