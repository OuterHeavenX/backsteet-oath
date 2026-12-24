extends PartsHost
## AFTER HOURS (docs/AFTER_HOURS.md): what Bellwether does in the evening when a story is over. Night Calls, the Big Top, Line 4 to
## the sea, the hundred lamps they light, and what goes on between Nico and Tess meanwhile. One file per piece; core/parts_host.gd
## says which function gets which call, part.gd what all of them can use. Data and words: game/data/after/<piece>.json.
##
## What the player has done lies in GameState.after (it survives New Game+), see part.gd, book().

## A piece may lie in several files: hats.gd and odds.gd belong to the calls, guards.gd and arthur.gd to the line, opening.gd to the story
## (AfterPart.root()). A name whose file does not exist yet does no harm.
const PARTS := ["lamps", "prizes", "calls", "hats", "odds", "words", "bigtop", "line", "landing", "guards", "arthur", "story", "callers", "opening"]

var lamps: Node:                      # After.lamps.count(), see lamps.gd
	get: return parts.get("lamps")
var prizes: Node:                     # After.prizes.has("cone"), see prizes.gd
	get: return parts.get("prizes")
var home := {}                        # where he stood when the job began: {room, x}
var paying := false                   # the sheet with the results is open: the card of a new level waits
var began: Array = [1, 0, 0]          # level, XP and night stripes when the job began: the sheet fills its bar from there
var waiting: Array = []               # lamps lit before it began that still wait for their plate in the street: they do not belong on its sheet

## The piece whose call, bout or ride runs at this moment. Meanwhile the streets keep out of it: no patrols, no ambushes, no parcels.
var job: AfterPart = null:
	set(v):
		job = v
		GameState.busy_evening = v != null

func part_names() -> Array:
	return PARTS

func folder() -> String:
	return "res://scripts/after/%s.gd"

func _init() -> void:
	rank = 1                          # Harold's machine: these evenings are asked before Act IV

## The telephone rings for the first time when the Underline is reached (calls_told); in a first telling nothing of all this happens before.
func needed() -> int:
	return super() if world == null or GameState.ng_cycle > 0 or GameState.check("stage>=neon | calls_told") else 0

## The rooms that belong to these evenings alone.
func owns(room: Node) -> bool:
	return room != null and Content.room(room.room_id).has("after")

## Somebody is spoken to while a call, a bout or a ride runs: that comes before every story. And so does what a part has under
## first_<npc>: Ticket No. 1 does not wait behind the errands of the week.
func talk_first(room: Node, npc: NPC) -> bool:
	var f := "talk_" + npc.npc_id
	if job != null:
		return job.has_method(f) and await job.call(f, room, npc)
	if parts.has("opening") and parts.opening.comes_first(room, npc):      # mail in his bag for them, or the question whether it is Saturday
		return await parts.opening.call(f, room, npc)
	for p in parts.values():
		if p.has_method("first_" + npc.npc_id) and await p.call("first_" + npc.npc_id, room, npc):
			return true
	return false

## Nico goes down in the middle of a call, a bout or a ride: it has an end of its own, without the usual menu. True = it has seen to
## him; he stands in a room again when it returns.
func knocked_out(room: Node) -> bool:
	return job != null and await job.knocked_out(room)

## Whatever runs is let go of (a new game, another save, the title screen).
func drop() -> void:
	if job != null:
		job.run += 1
		job.dropped()
	job = null
	Ahead.turn_to([])
	paying = false
	if _made.has("lamps"):
		_made.lamps.forget()
	GameState.night = false
	RoomVisuals.asked.clear()
	if world != null and is_instance_valid(world) and world.hud != null:
		world.hud.job.clear()

## A new room, and a job runs: its rules hold here too (World, before anybody else sees the room).
func dress(room: Node) -> void:
	if job != null:
		job.dress(room)

## A saved game begins in this room. If it was closed in the middle of a job that goes on from there, the job runs again before the room
## is built: no quiet evening, no dog, no patrols.
func resume(room_id: String) -> void:
	for p in parts.values():
		if job == null and p is AfterPart and p.resumes(room_id):
			began = [GameState.level, GameState.xp, GameState.stripes()]
			waiting = []
			home = {"room": room_id, "x": 0}
			p.run += 1
			job = p

## Whoever walks with him because a story wants it (not the dog): nobody takes a call with Mr. Hollis on his arm. null = he is alone.
func company(room: Node) -> NPC:
	for n in room.npcs:
		if is_instance_valid(n) and not n.dead and n.npc_id != "biscuit" and (n.escort or n.mode in ["follow", "beside"]):
			return n
	return null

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
	if world.room.cutscene or world.transitioning or GameState.quiet_streets() or Story.ladder_active or Story.sparring or Story.busy or Chains.paint_running != "":
		return Act4Part.short("lamp no now")
	var with := company(world.room)
	if with != null and with.npc_id == "trolley":
		return Act4Part.short("lamp no soup")
	if with != null:
		return Act4Part.short("lamp no escort").replace("{name}", Content.character_name(with.npc_id))
	return ""

## A call, a bout or a ride begins. The part does what it does until it says finish(); meanwhile it alone saves (saves_here).
func start(part: AfterPart) -> bool:
	if job != part and why_not() != "":
		return false                     # (what runs keeps its beginning)
	began = [GameState.level, GameState.xp, GameState.stripes()]
	if job == part:
		return true                      # the next one, straight from the sheet of the last
	if lamps:                            # what he has earned by now belongs to the time before
		lamps.look()
		waiting = lamps.untold()
	home = {"room": world.room.room_id, "x": int(world.room.player.position.x)}
	world.autosave()
	part.run += 1
	job = part
	world.hud.job.plate_t = minf(world.hud.job.plate_t, 0.3)      # a lamp lit just before would hang over the counter of the job
	part.dress(world.room)
	return true

## It is over: pay, lamps, save, and only then the sheet with the results (ui/result_sheet.gd says what `res` may hold; its "xp" is
## what the job itself brings, what the fighters brought on the way is added here; its "paid" {xp, cash, tickets} was paid on the way,
## the sheet names it and the purse has it already). Returns the
## answer: the word that came with the button, "next" or "stay" as a rule. `on` = the part goes straight on with another one: the
## streets stay quiet. A part that has not gone on is out of it when this returns.
func finish(part: AfterPart, res: Dictionary, on: Array = ["next"]) -> String:
	world.hud.job.clear()
	world.hud.set_timer("")
	res = res.duplicate()
	res["from"] = began
	var sent: Dictionary = res.get("paid", {})
	res["xp"] = [int(res.get("xp", 0)), maxi(0, Pay.grown(began) - int(sent.get("xp", 0)))]
	paying = true
	Pay.give(res)
	res.xp[0] += int(sent.get("xp", 0))
	for k in ["cash", "tickets"]:
		if sent.has(k):
			res[k] = int(res.get(k, 0)) + int(sent[k])
	var fresh: Array = lamps.look() if lamps else []
	if lamps:                            # .. and those that went on along the way: a ride goes from room to room, and every one looks for them
		fresh.append_array(lamps.untold().filter(func(id): return not id in waiting and not id in fresh))
	res["lamps"] = fresh
	SaveService.save_game()
	var answer: String = await ResultSheet.ask(world, res)
	if lamps:
		lamps.told(fresh)
	paying = false
	began = [GameState.level, GameState.xp, GameState.stripes()]
	if not answer in on:
		over(part)
	return answer

## The part has nothing left to do: this room has its own rules again (Room.at_rest), and the street belongs to itself.
func over(part: AfterPart) -> void:
	if job == part:
		part.run += 1
		RoomVisuals.asked.clear()
		Ahead.turn_to([])
		if world != null and is_instance_valid(world) and is_instance_valid(world.room):
			world.room.at_rest()
		job = null
	if world != null and is_instance_valid(world) and world.hud != null:
		world.hud.job.clear()
		world.hud.set_timer("")
		world.hud.refresh_objective()
