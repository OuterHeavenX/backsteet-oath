extends AfterPart
## MISS CRISP AND ARTHUR, beside their fights (docs/AFTER_HOURS.md, Line 4): the scenes before and after Miss Crisp, Arthur at his board,
## who from Opening Day on would like to practice being late, the hands of the clock, and the inspector with the mop who follows Nico
## through Kettle Street and has seen nothing. The fights are boss_crisp.gd and platform_sx_sea.gd. Same data and book as the line.

const BOARD := Vector2(462, 232)

var stands_at := Vector2.INF     # the drill begins where Nico stands; INF = it is the guard's platform of a service
var _declined := false

func root() -> String:
	return "line"

func enter(room: Node) -> void:
	_declined = false
	if room.room_id == "sx_kettle":
		KettleFloor.of(room)
		if has("sx_kettle_open"):
			var m := Mop.new()
			m.room = room
			room.add_child(m)
	elif room.room_id == "sx_sea" and has("sx_day") and not book("story").has("day"):
		at_board(room)

# ---------------------------------------------------------------- Miss Crisp
## "Feet." She sees his before she sees him.
func intro_crisp(room: Node, bosses: Array) -> void:
	if not valid(room) or bosses.is_empty():
		return
	var b: Boss = bosses[0]
	open(room, b.position.x + 70.0)
	b.facing = 1
	pose(b, "glove")
	room.player.facing = -1
	await room.walk_to(room.player, Vector2(b.position.x + 120.0, 280.0), 95.0)
	pose(b, "stand")
	if not await say(room, "sx_crisp"):
		return
	if is_instance_valid(b):
		pose(b, "")
	close(room)

## She kneels before the last stain, the cloth in her hand, and does not wipe. It is there to this day.
func beaten_crisp(room: Node) -> void:
	await dark(true, 0.35)
	if not valid(room):
		return
	open(room, 800.0)
	var c := person(room, "crisp", Vector2(766, 300), {"facing": 1})
	pose(c, "kneel_still")
	room.vis.show_state("one_stain", true)
	room.player.position = Vector2(828, 303)
	room.player.facing = -1
	await dark(false, 0.35)
	if not await wait(room, 1.0):
		return
	var all: Array = Content.lines("sx_crisp_after")
	await world.say_lines(all.slice(0, 2))
	if not valid(room):
		return
	pose(c, "stand")
	await world.say_lines(all.slice(2, 4))
	if not valid(room):
		return
	pose(c, "cap_off")                     # a hand on her heart; she has no cap
	await world.say_lines(all.slice(4))
	if not valid(room):
		return
	pose(c, "stand")
	close(room)

# ---------------------------------------------------------------- Arthur at his board
func at_board(room: Node) -> NPC:
	return person(room, "arthur", BOARD, {"facing": 1, "talk": true, "pose": "stand"}) if room.find_npc("arthur") == null else room.find_npc("arthur")

## The evening on the platform is over. `stay` = he stands where the story left him, at the telephone.
func back_to_board(room: Node, stay: bool) -> void:
	var a: NPC = room.find_npc("arthur")
	if a == null:
		return
	a.talkable = true
	if stay:
		return
	a.position = BOARD
	a.facing = 1
	a.scripted_anim = ""

## Whoever speaks to him after Opening Day is asked, and may say no; then he has something else to tell the next time.
func talk_arthur(room: Node, npc: NPC) -> bool:
	if room.room_id != "sx_sea" or not has("sx_day") or After.job != null:
		return false
	if _declined and After.parts.callers.has_method("talk_arthur"):
		_declined = false
		return false
	var at := npc.position
	npc.facing = 1 if room.player.position.x > at.x else -1
	var go_on := await ask(room, "sx_drill", [short("sx_drill_go"), short("sx_drill_no")]) == 0
	if not valid(room):
		return true
	_declined = not go_on
	if go_on:
		drill.call_deferred(room)               # not before this conversation is over: nothing begins while somebody speaks
	return true

## The timetable drill outside any service: as often as he likes, from where he stands.
func drill(room: Node) -> void:
	var l: Node = After.parts.line
	var again := true
	while again and valid(room) and After.why_not() == "":
		stands_at = room.player.position
		var was := int(book("line_ever").get("late", 0))
		l.play_platform("sx_sea", "guard", {"sec": 1})
		var worth: Dictionary = await l.stopped
		stands_at = Vector2.INF
		if worth.is_empty() or not valid(room):
			return
		var n := int(worth.late)
		var m := 0.4 * float(worth.coins)                       # a coin is two percent of the bar, a minute of play five
		var words: Array = own().arthur.arthur_drill
		again = await After.finish(l, {"title": "LATE %d" % n, "sub": short("sx_drill_sub"), "mark": short("sx_drill_mark") if n > was else "",
			"xp": Pay.xp(m), "cash": Pay.cash(m), "tickets": Pay.tickets(1.0), "third": [short("sx_ever"), str(maxi(was, n))],
			"quote": ["arthur", str(words[2 if n >= 15 else 3])], "go": [short("call again"), "again"], "stay": [short("call stay"), "stay"]}, []) == "again"
		if again:
			await get_tree().process_frame

# ---------------------------------------------------------------- the mop
## One old inspector follows him a good way behind and wipes his prints. When Nico turns round he looks at the ceiling. Only while nobody
## fights.
class Mop extends Node:
	const FAR := 110.0
	var room: Node
	var him: NPC = null
	func _physics_process(_d: float) -> void:
		if get_tree().paused or room.cutscene or room.player == null:
			return
		var busy: bool = After.job != null or room.combat_active() or Story.busy
		if busy:
			if is_instance_valid(him):
				room.remove_npc(him)
			him = null
			return
		var p: Player = room.player
		if not is_instance_valid(him):
			var x := p.position.x - p.facing * 220.0
			if x < 60.0 or x > room.width - 60.0:
				x = p.position.x + p.facing * 220.0
			him = room.spawn_npc("sx_mop", "insp_brawler", Vector2(x, 262), {"talk": false})
		var d := p.position.x - him.position.x
		var seen: bool = float(p.facing) == -signf(d) and absf(d) < 330.0
		var at: Vector2 = him.position
		if seen:
			him.scripted_anim = "look_up"
			return
		if absf(d) > FAR:
			him.facing = 1 if d > 0.0 else -1
			him.scripted_anim = "walk"
			him.position = Vector2(at.x + him.facing * 1.15, move_toward(at.y, clampf(p.position.y, room.walk_top + 8.0, room.walk_bot - 6.0), 0.5))
		else:
			him.scripted_anim = "wipe"
		var ground := KettleFloor.of(room)
		ground.prints = ground.prints.filter(func(q): return absf(q[0].x - him.position.x) > 9.0)
