extends Node
## Side jobs: start / step / complete / fail with rewards, journal text and persistence in GameState.quests.

signal quest_changed(qid: String)

var world: Node

func state(qid: String) -> String:
	return str(GameState.quests.get(qid, {}).get("state", "inactive"))

func step(qid: String) -> int:
	return int(GameState.quests.get(qid, {}).get("step", 0))

func is_active(qid: String) -> bool:
	return state(qid) == "active"

func available(qid: String) -> bool:
	var q: Dictionary = Content.quests.get(qid, {})
	if q.is_empty():
		return false
	var st := state(qid)
	if st == "active":
		return false
	if st == "done" and not q.get("repeatable", false):
		return false
	return GameState.check(q.get("requires", ""))

func step_text(qid: String) -> String:
	if qid == "courier":
		return Courier.step_text()
	var q: Dictionary = Content.quests.get(qid, {})
	var st := state(qid)
	if st == "done":
		return "Completed." + (" Can be replayed." if q.get("repeatable", false) else "")
	if st == "failed":
		return "Talk to %s to try again." % Content.character_name(q.get("giver", ""))
	var steps: Array = q.get("steps", [])
	var s := step(qid)
	var t: String = steps[clampi(s, 0, steps.size() - 1)] if not steps.is_empty() else ""
	if qid == "parcels" and s == 0:
		t += " (%d/3)" % int(GameState.key_items.get("parcel", 0))
	return t + Chains.step_suffix(qid, s) + (" It can wait until morning." if GameState.quiet_streets() else "")

func start(qid: String) -> void:
	GameState.quests[qid] = {"state": "active", "step": 0, "data": {}}
	var q: Dictionary = Content.quests.get(qid, {})
	_toast("New side job: %s" % q.get("name", qid), UIKit.MUSTARD)
	Audio.sfx("quest_update")
	quest_changed.emit(qid)
	if world and world.hud:
		world.hud.refresh_objective()

func set_step(qid: String, n: int) -> void:
	if not GameState.quests.has(qid):
		return
	GameState.quests[qid]["step"] = n
	Audio.sfx("quest_update")
	_toast("Side job updated: " + step_text(qid), UIKit.CREAM)
	quest_changed.emit(qid)

func fail(qid: String) -> void:
	if not GameState.quests.has(qid):
		return
	GameState.quests[qid]["state"] = "failed"
	quest_changed.emit(qid)

## Grants the quest's reward (or an override for rematches / alternate outcomes).
func complete(qid: String, reward_override: Dictionary = {}) -> void:
	var q: Dictionary = Content.quests.get(qid, {})
	var r: Dictionary = reward_override if not reward_override.is_empty() else q.get("reward", {})
	if not GameState.quests.has(qid):
		GameState.quests[qid] = {"state": "active", "step": 0, "data": {}}
	var first_time := int(GameState.quests[qid].get("times", 0)) == 0
	GameState.quests[qid]["state"] = "done"
	GameState.quests[qid]["times"] = int(GameState.quests[qid].get("times", 0)) + 1
	var parts: Array = []
	if r.has("cash"):
		GameState.add_cash(int(r.cash))
		parts.append("$%d" % int(r.cash))
	for b in _bag_list(r):
		if GameState.add_to_bag(b):
			parts.append(Content.item(b).get("name", b))
		else:
			GameState.add_cash(8)
			parts.append("$8 (bag full)")
	if r.has("gear") and (first_time or not str(r.gear) in GameState.gear):
		GameState.give_gear(r.gear)
		parts.append(Content.item(r.gear).get("name", r.gear))
	if r.has("skill"):
		GameState.learn(r.skill)
		parts.append(Content.skill(r.skill).get("name", r.skill) + " technique")
	if r.has("upgrade"):
		GameState.upgrades[r.upgrade] = maxi(1, GameState.upgrade_tier(r.upgrade))
		parts.append(Content.upgrades[r.upgrade].name)
	if r.has("xp"):
		GameState.add_xp(int(r.xp))
		parts.append("%d XP" % int(r.xp))
	Audio.sfx("quest_complete")
	_toast("Side job complete: %s!  %s" % [q.get("name", qid), ", ".join(parts)], UIKit.CASHC)
	quest_changed.emit(qid)
	if world and world.room and world.room.player:
		world.room.player.refresh_stats()
	SaveService.save_game()

## The food of a reward, one by one: written as a list, or as {item: how many}.
func _bag_list(r: Dictionary) -> Array:
	var bag = r.get("bag", [])
	if not bag is Dictionary:
		return bag
	var out: Array = []
	for b in bag:
		for i in int(bag[b]):
			out.append(b)
	return out

## What the journal promises: the job's own words, or else what its reward adds up to.
func reward_text(qid: String) -> String:
	var q: Dictionary = Content.quests.get(qid, {})
	if q.has("reward_text"):
		return str(q.reward_text)
	var r: Dictionary = q.get("reward", {})
	var parts: Array = []
	if r.has("cash"):
		parts.append("$%d" % int(r.cash))
	if r.has("gear"):
		parts.append(str(Content.item(r.gear).get("name", r.gear)))
	var food := _bag_list(r)
	for b in food:
		var line := str(Content.item(b).get("name", b))
		if food.count(b) > 1:
			line = "%d %s" % [food.count(b), line]
		if not line in parts:
			parts.append(line)
	if r.has("xp"):
		parts.append("%d XP" % int(r.xp))
	return ", ".join(parts)

func on_key_item(id: String) -> void:
	if Chains.on_key_item(id):
		return
	match id:
		"parcel":
			if is_active("parcels") and int(GameState.key_items.get("parcel", 0)) >= 3 and step("parcels") == 0:
				set_step("parcels", 1)
			elif is_active("parcels"):
				_toast("Parcel found! (%d/3)" % int(GameState.key_items.get("parcel", 0)), UIKit.CREAM)
		"toolbox":
			if is_active("tools") and step("tools") == 0:
				set_step("tools", 1)
		"radio":
			if is_active("radio") and step("radio") == 0:
				set_step("radio", 1)
		"conductor_punch":
			if is_active("punch") and step("punch") == 0:
				set_step("punch", 1)
		"weight_pier", "weight_iron", "weight_neon":
			if is_active("weights"):
				var n := 0
				for k in ["weight_pier", "weight_iron", "weight_neon"]:
					if GameState.has_key(k):
						n += 1
				if n >= 3 and step("weights") == 0:
					set_step("weights", 1)
				else:
					_toast("Rigged weights recovered (%d/3)" % n, UIKit.CREAM)
		_:
			if Content.item(id).get("kind", "") in ["food", "medicine"]:
				_gift(id)

## A `key` pickup whose id is something Nico can eat or use is a gift left for him: the pickup stays put until it
## is taken and is remembered once taken (like any key pickup), and what he gets is the item in his bag, or its
## effect straight away when the bag is full. encounters.json may add a "note" saying who it is from.
func _gift(id: String) -> void:
	GameState.take_key(id)
	var item_name := str(Content.item(id).get("name", id))
	var from := ""
	if world and world.get("room") != null and is_instance_valid(world.room):
		for p in Content.encounters.get(world.room.room_id, {}).get("pickups", []):
			if str(p.get("key", "")) == id and p.has("note"):
				from = str(p.note) + ": "
	if GameState.add_to_bag(id):
		_toast("%s%s, in your bag." % [from, item_name], UIKit.CASHC)
		return
	var res: Dictionary = GameState.consume(id)
	if world and world.get("room") != null and is_instance_valid(world.room) and world.room.player:
		world.room.player.refresh_stats()
	_toast("%s%s. Bag full, so Nico used it right away (+%d HP)." % [from, item_name, int(res.heal)], UIKit.CASHC)

func _toast(msg: String, col: Color) -> void:
	if world and world.has_method("toast"):
		world.toast(msg, col)
