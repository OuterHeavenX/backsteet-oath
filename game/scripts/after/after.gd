extends PartsHost
## AFTER HOURS (docs/AFTER_HOURS.md): what Bellwether does in the evening when a story is over. Night Calls, the Big Top, Line 4 to
## the sea, the hundred lamps they light, and what goes on between Nico and Tess meanwhile. One file per piece; core/parts_host.gd
## says which function gets which call, part.gd what all of them can use. Data and words: game/data/after/<piece>.json.
##
## What the player has done lies in GameState.after (it survives New Game+), see part.gd, book().

const PARTS := ["lamps", "prizes", "calls", "bigtop", "line", "story"]

var lamps: Node:                      # After.lamps.count(), see lamps.gd
	get: return parts.get("lamps")
var prizes: Node:                     # After.prizes.has("cone"), see prizes.gd
	get: return parts.get("prizes")
var home := {}                        # where he stood when the job began: {room, x}
var paying := false                   # the sheet with the results is open: the card of a new level waits
var began: Array = [1, 0]             # level and XP when the job began: the sheet fills its bar from there

## The piece whose call, bout or ride runs at this moment. Meanwhile the streets keep out of it: no patrols, no ambushes, no parcels.
var job: AfterPart = null:
	set(v):
		job = v
		GameState.busy_evening = v != null

func part_names() -> Array:
	return PARTS

func folder() -> String:
	return "res://scripts/after/%s.gd"

## The rooms that belong to these evenings alone.
func owns(room: Node) -> bool:
	return room != null and Content.room(room.room_id).has("after")

## Somebody is spoken to while a call, a bout or a ride runs: that comes before every story.
func talk_first(room: Node, npc: NPC) -> bool:
	var f := "talk_" + npc.npc_id
	return job != null and job.has_method(f) and await job.call(f, room, npc)

## Nico goes down in the middle of a call, a bout or a ride: it has an end of its own, without the usual menu. True = it has seen to
## him; he stands in a room again when it returns.
func knocked_out(room: Node) -> bool:
	return job != null and await job.knocked_out(room)

## Whatever runs is let go of (a new game, another save, the title screen).
func drop() -> void:
	if job != null:
		job.dropped()
	job = null
	paying = false
	if world != null and is_instance_valid(world) and world.hud != null:
		world.hud.job.clear()

func tick(room: Node) -> void:
	if job != null:
		job.tick(room)

## The line under the picture that says what to do next: the running job first, then the parts in their order. Before the ending of a
## New Game+ nobody but a running job says anything.
func objective() -> String:
	var res := job.objective() if job != null else ""
	if res == "" and GameState.has_flag("act4_done"):
		for p in parts.values():
			if p is AfterPart and p != job and res == "":
				res = p.objective()
	return res

func fill(text: String) -> String:
	for p in parts.values():
		if p is AfterPart and "{" in text:
			text = p.fill(text)
	return text

## What the pause menu offers besides its own cards, in the order of the parts. Nothing while a job runs.
func pause_cards() -> Array:
	if job != null:
		return []
	var res: Array = []
	for n in PARTS:
		var p = parts.get(n)
		if p is AfterPart:
			var c: Dictionary = p.pause_card()
			if not c.is_empty():
				res.append(c)
	return res

# ---------------------------------------------------------------- a job from the first to the last tick
## Why nothing can begin at this moment, in words; "" = it can.
func why_not() -> String:
	if Courier.active():
		return Act4Part.short("lamp no parcel")
	if world == null or world.room == null or world.room.player == null:
		return Act4Part.short("lamp no now")
	if job != null or world.room.combat_active() or world.room.exits_locked:
		return Act4Part.short("lamp no fight")
	if world.room.cutscene or world.transitioning or GameState.quiet_streets() or Story.ladder_active or Story.sparring:
		return Act4Part.short("lamp no now")
	if Quests.is_active("escort"):       # Mr. Hollis would go home at the first street outside the market
		return Act4Part.short("lamp no escort")
	return ""

## A call, a bout or a ride begins. The part does what it does until it says finish(); meanwhile it alone saves (saves_here).
func start(part: AfterPart) -> bool:
	began = [GameState.level, GameState.xp]
	if job == part:
		return true                      # the next one, straight from the sheet of the last
	if why_not() != "":
		return false
	home = {"room": world.room.room_id, "x": int(world.room.player.position.x)}
	world.autosave()
	job = part
	return true

## It is over: pay, lamps, save, and only then the sheet with the results (ui/result_sheet.gd says what `res` may hold; its "xp" is
## what the job itself brings, what the fighters brought on the way is added here). Returns the
## answer: the word that came with the button, "next" or "stay" as a rule. `on` = the part goes straight on with another one: the
## streets stay quiet. A part that has not gone on is out of it when this returns.
func finish(part: AfterPart, res: Dictionary, on: Array = ["next"]) -> String:
	world.hud.job.clear()
	world.hud.set_timer("")
	res = res.duplicate()
	res["from"] = began
	res["xp"] = [int(res.get("xp", 0)), Pay.grown(began)]
	paying = true
	Pay.give(res)
	var fresh: Array = lamps.look() if lamps else []
	res["lamps"] = fresh
	SaveService.save_game()
	var answer: String = await ResultSheet.ask(world, res)
	if lamps:
		lamps.told(fresh)
	paying = false
	began = [GameState.level, GameState.xp]
	if not answer in on:
		over(part)
	return answer

## The part has nothing left to do in this room; the street belongs to itself again.
func over(part: AfterPart) -> void:
	if job == part:
		job = null
	if world != null and is_instance_valid(world) and world.hud != null:
		world.hud.job.clear()
		world.hud.set_timer("")
		world.hud.refresh_objective()
