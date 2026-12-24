class_name PartsHost
extends Node
## Passes the game's questions and events on to scene files, one file per piece of the story. Act IV and the evenings after it
## each have one (scripts/act4/act4.gd, scripts/after/after.gd). Whichever part has a function of the right name gets the call:
##
##   an event `a4_view` in encounters.json     func a4_view(room)
##   a cleared wave `s1`                       func clear_s1(room)              only in rooms the host owns (see owns())
##   a boss fight `birdie` begins              func intro_birdie(room, bosses)   every time, a second try too; optional
##   a beaten boss `birdie`                    func beaten_birdie(room)        the bosses' brains are act4/boss_<script>.gd
##   a person spoken to                        func talk_tuck(room, npc) -> bool     (true = done, no other talk)
##   a prop with "talk": "harold"              func use_harold(room, prop)
##   an enemy's errand of kind `nail`          func errand_nail(room, enemy, event, spot)
##   entering or leaving any room              func enter(room), func leave(room)
##   Nico goes down                            func defeat(room, retrying)
##   where he gets up again                    func retry_<room id>() -> String      ("" = where he came in)
##   how far a job is, in the journal          func count_<quest id>(step) -> String     such as " (2/5)"

## All of them, by name. Their code takes a tablet some seconds to read, so nobody waits for it before the title: they are made one by
## one while the title stands and behind the curtain between two rooms (warm_up). As soon as the story needs them, whoever asks gets
## those that are still missing at once; before that he gets those that are there.
var parts: Dictionary:
	get:
		if not _waiting.is_empty() and not _making:
			var n := needed()
			while _made.size() < n and warm_up():
				pass
		return _made
var _made: Dictionary = {}      # name -> Act4Part
var _waiting: Array = []        # names of those nobody has made yet
var _making := false            # a part that looks for others in its _ready() finds those before it
var world: Node:
	get: return Story.world

## The parts in the order they are asked, and where their files lie ("%s" = the name).
func part_names() -> Array:
	return []

func folder() -> String:
	return ""

func _ready() -> void:
	process_mode = Node.PROCESS_MODE_PAUSABLE
	for n in part_names():
		if ResourceLoader.exists(folder() % n):
			_waiting.append(n)

## How many of them, from the first on, have something to do as far as the story has come. A new game does not wait for the others.
func needed() -> int:
	return _made.size() + _waiting.size()

## Makes the next one. False = all of them were there already.
func warm_up() -> bool:
	if _waiting.is_empty():
		return false
	var n: String = _waiting.pop_front()
	_making = true
	var p: Act4Part = load(folder() % n).new()
	p.name = n
	add_child(p)
	_making = false
	_made[n] = p
	for m in p.get_method_list():
		var f := str(m.name)
		if f.begins_with("use_"):
			_offer(Story.prop_uses, f.substr(4), Callable(p, f))
		elif f.begins_with("errand_"):
			_offer(Story.errand_calls, f.substr(7), Callable(p, f))
	return true

## Which of the two hosts is asked when both know a thing (Harold's machine): the one with the higher rank, whichever was made first.
var rank := 0

func _offer(table: Dictionary, id: String, what: Callable) -> void:
	var had: Object = table[id].get_object() if table.has(id) else null
	if had is Act4Part and had.get_parent() is PartsHost and had.get_parent().rank > rank:
		return
	table[id] = what

func _part(f: String) -> Act4Part:
	for p in parts.values():
		if p.has_method(f):
			return p
	return null

func wants(f: String) -> bool:
	return _part(f) != null

## Waves have short names ("s1", "st1"), and the first three acts have waves of the same names: whoever is beaten in the Bonded
## Storage is none of a host's business. It says here which rooms are its own.
func owns(_room: Node) -> bool:
	return false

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
