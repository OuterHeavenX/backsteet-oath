extends Node
## Act IV, "WEST": everything the story does between Rook's defeat and the last card. docs/ACT_FOUR.md is the plan,
## tools/content/act4/ holds its data and its words. This node only passes things on. The scenes are in the parts below,
## one file per evening; whichever part has a function of the right name gets the call:
##
##   an event `a4_view` in encounters.json     func a4_view(room)
##   a cleared wave `s1`                       func clear_s1(room)              only in rooms of the boardwalk and of uptown
##   a boss fight `birdie` begins              func intro_birdie(room, bosses)   every time, a second try too; optional
##   a beaten boss `birdie`                    func beaten_birdie(room)        the bosses' brains are boss_<script>.gd
##   a person spoken to                        func talk_tuck(room, npc) -> bool     (true = done, no other talk)
##   a prop with "talk": "harold"              func use_harold(room, prop)
##   an enemy's errand of kind `nail`          func errand_nail(room, enemy, event, spot)
##   entering or leaving any room              func enter(room), func leave(room)
##   Nico goes down                            func defeat(room, retrying)
##   where he gets up again                    func retry_<room id>() -> String      ("" = where he came in)
##   how far a job is, in the journal          func count_<quest id>(step) -> String     such as " (2/5)"

const PARTS := ["west", "steps", "birdie", "velvet", "lobby", "records", "tell", "crew", "date", "stalls", "crane", "dawn",
	"jobs_pier", "jobs_town"]
const FOLDER := "res://scripts/act4/%s.gd"

var parts: Dictionary = {}      # name -> Act4Part
var world: Node:
	get: return Story.world

func _ready() -> void:
	process_mode = Node.PROCESS_MODE_PAUSABLE
	for n in PARTS:
		if not ResourceLoader.exists(FOLDER % n):
			continue
		var p: Act4Part = load(FOLDER % n).new()
		p.name = n
		add_child(p)
		parts[n] = p
		for m in p.get_method_list():
			var f := str(m.name)
			if f.begins_with("use_"):
				Story.prop_uses[f.substr(4)] = Callable(p, f)
			elif f.begins_with("errand_"):
				Story.errand_calls[f.substr(7)] = Callable(p, f)

## Act IV is being played: from the hammering on Kettle Street to the last step west.
func on() -> bool:
	return GameState.stage.begins_with("a4_")

func _part(f: String) -> Act4Part:
	for p in parts.values():
		if p.has_method(f):
			return p
	return null

func wants(f: String) -> bool:
	return _part(f) != null

## The places of this act. Waves have short names ("s1", "st1"), and the first three acts have waves of the same names:
## whoever is beaten in the Bonded Storage is none of the act's business.
func owns(room: Node) -> bool:
	return room != null and str(room.district) in ["boardwalk", "uptown"]

func _call(f: String, args: Array) -> bool:
	var p := _part(f)
	if p == null:
		return false
	await p.callv(f, args)
	return true

# ---------------------------------------------------------------- calls from story.gd
func on_event(room: Node, id: String) -> bool:
	return await _call(id, [room])

func on_wave_clear(room: Node, wid: String) -> void:
	if owns(room):
		await _call("clear_" + wid, [room])

## The scene before a boss fight: she stands there already, the exits are locked, the fight begins when it returns.
func boss_intro(room: Node, id: String, bosses: Array) -> void:
	await _call("intro_" + id, [room, bosses])

func boss_defeated(room: Node, id: String) -> bool:
	return await _call("beaten_" + id, [room])

## Several parts may know the same person (Tess): the first that has something for this moment answers.
func talk(room: Node, npc: NPC) -> bool:
	var f := "talk_" + npc.npc_id
	for p in parts.values():
		if p.has_method(f) and await p.call(f, room, npc):
			return true
	return false

func on_room_enter(room: Node) -> void:
	for p in parts.values():
		p.enter(room)

func on_room_exit(room: Node) -> void:
	for p in parts.values():
		p.leave(room)

func on_defeat(room: Node, retrying: bool) -> void:
	for p in parts.values():
		p.defeat(room, retrying)

## A place belongs to more than one evening: every part that knows it is asked, the first answer counts.
func retry_spawn(room: Node) -> String:
	for p in parts.values():
		if room and p.has_method("retry_" + str(room.room_id)):
			var at := str(p.call("retry_" + str(room.room_id)))
			if at != "":
				return at
	return ""

## What stands behind the line of a job's step: how many of them he has.
func count(qid: String, step: int) -> String:
	var p := _part("count_" + qid)
	return str(p.call("count_" + qid, step)) if p else ""

## What looking at a prop says: dialogue.json "looks": name -> [[condition, text or the name of a conversation], ..].
func look(room: Node, id: String) -> bool:
	for row in Content.looks.get(id, []):
		if GameState.check(str(row[0])):
			if Content.dialogue.has(str(row[1])):
				await Story._say(str(row[1]))
			elif Story.world and room:
				Story.world.toast(str(row[1]), UIKit.CREAM)
			return true
	return false

# ---------------------------------------------------------------- from one act to the next
## The first frame of the act: how strong this save is decides once how hard the act is (tuning.json act4.band).
func begin() -> void:
	if GameState.has_flag("a4_west_seen"):
		return
	GameState.set_flag("a4_west_seen")
	var lv: Array = Content.tuning.get("act4", {}).get("band", {}).get("level", [18, 23])
	if GameState.level >= int(lv[1]):
		GameState.set_flag("a4_band2")
	elif GameState.level >= int(lv[0]):
		GameState.set_flag("a4_band1")
