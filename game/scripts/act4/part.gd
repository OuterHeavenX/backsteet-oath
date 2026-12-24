class_name Act4Part
extends Node
## What the scenes of Act IV are made of. Every function that waits returns false when the room has gone away meanwhile
## (the player left, went down or quit): a scene then ends with `return`.
##
## Rules for scenes (docs/ACT_FOUR.md, 11): set the flags and give the things BEFORE the first text box, so that skipping
## or closing the game loses nothing; put everybody where they belong at the end, because boxes can be skipped.

var world: Node:
	get: return Story.world

# ---------------------------------------------------------------- to be overridden
func enter(_room: Node) -> void:
	pass

func leave(_room: Node) -> void:
	pass

func defeat(_room: Node, _retrying: bool) -> void:
	pass

# ---------------------------------------------------------------- time
func valid(room) -> bool:
	return Story._valid(room)

func wait(room, sec: float) -> bool:
	return await Story._wait(room, sec)

## Waits until `cond` holds; false when the room went away or `limit` seconds passed (0 = no limit). A menu holds it.
func until(room, cond: Callable, limit: float = 0.0) -> bool:
	var t := 0
	while valid(room):
		if get_tree().paused:
			await get_tree().physics_frame
			continue
		if not cond.is_valid():          # whoever asked is gone (the tent's company, when somebody leaves for the title)
			return false
		if cond.call():
			return true
		t += 1
		if limit > 0.0 and t > limit * 60.0:
			return false
		await get_tree().physics_frame
	return false

# ---------------------------------------------------------------- words
## Text boxes. True while the room is still there.
func say(room, id: String) -> bool:
	if valid(room):
		await Story._say(id)
	return valid(room)

## Words over heads while the game goes on: BUBBLES[id] = [[speaker, text], ..], each as long as it takes to read.
## `who` maps a speaker to the figure that talks (default: the NPC or fighter of that id, "nico" is the player).
func bubbles(room, id: String, who: Dictionary = {}) -> bool:
	for row in Content.bubbles.get(id, []):
		if not await bubble(room, who.get(str(row[0]), str(row[0])), str(row[1])):
			return false
	return valid(room)

func bubble(room, who, text: String, secs: float = 0.0) -> bool:
	if not valid(room):
		return false
	var a: Actor = who if who is Actor else figure(room, str(who))
	var t := secs if secs > 0.0 else reading(text)
	if a != null and is_instance_valid(a):
		make_room(room, a)
		room.call_out(a, Story.format_text(text), t)
	return await wait(room, t + 0.15)

## The screen takes three bubbles at once and drops the fourth. A line of the script is always heard: the speaker's last one
## goes, and then the oldest shouts.
func make_room(room, who: Actor) -> void:
	var up := []
	for b in room.bubbles:
		if is_instance_valid(b) and not b.is_queued_for_deletion():
			if b.who == who:
				b.queue_free()
			else:
				up.append(b)
	while up.size() > 2:
		up.pop_front().queue_free()

## A voice from a window or a door: `at` is the point the bubble comes from.
func voice(room, at: Vector2, text: String, secs: float = 0.0) -> bool:
	if not valid(room):
		return false
	var t := secs if secs > 0.0 else reading(text)
	room.call_from(at, Story.format_text(text), t)
	return await wait(room, t + 0.15)

## One line of the tables TOASTS, HUD and LOCKS of the script; {n} becomes `n`.
static func short(id: String, n = "") -> String:
	return Story.format_text(str(Content.short.get(id, id)).replace("{n}", str(n)))

static func reading(text: String) -> float:
	return clampf(0.9 + text.length() * 0.052, 1.4, 5.5)

## Lines that turn by themselves (a radio, a loudspeaker, a song): CAPTIONS[id] = [[speaker, text, seconds], ..].
func captions(room, id: String) -> bool:
	for row in Content.captions.get(id, []):
		if not valid(room):
			return false
		var who := str(row[0])
		world.hud.caption(Content.character_name(who) if who != "" and who != "narrator" else "", Story.format_text(str(row[1])), float(row[2]))
		if not await wait(room, float(row[2])):
			return false
	return valid(room)

## The last box of a conversation as a question. Returns the number of the answer.
func ask(room, id: String, options: Array) -> int:
	if not valid(room):
		return 0
	var lines: Array = Content.lines(id)
	if lines.size() > 1:
		await world.say_lines(lines.slice(0, lines.size() - 1))
	return await world.ask(lines[-1], options) if valid(room) and not lines.is_empty() else 0

## A short message at the top: an id from the script's TOASTS, or the words themselves.
func toast(id: String, col: Color = UIKit.CREAM, n = "") -> void:
	if world:
		world.toast(short(id, n), col)

func hint(id: String, secs: float = 7.0) -> void:
	if world:
		world.hint(short(id), secs)

# ---------------------------------------------------------------- people
## People without a sheet of their own wear somebody else's.
const SPRITES := {"strand_barker": "strands_brawler", "strand_juggler": "strands_thrower", "strand_tumbler": "strands_flanker",
	"strand_ed": "strands_heavy", "harrow": "twins", "stone": "twins", "desk": "desk_brawler", "osei": "towna", "lind": "townd", "baptiste": "townc",
	"hollis_sister": "townd", "abel": "townb"}

func figure(room, id: String) -> Actor:
	if id == "nico":
		return room.player
	var n: NPC = room.find_npc(id)
	if n:
		return n
	for a in room.actors:
		if is_instance_valid(a) and a is Enemy and not a.dead and (a.enemy_id == id or str(a.enemy_id).begins_with(id + "_") or str(a.get("boss_id")) == id):
			return a
	return null

## Somebody stands at `at`: the one who is in the room already, or a new one.
func person(room, id: String, at: Vector2, opts: Dictionary = {}) -> NPC:
	var n: NPC = room.find_npc(id)
	if n == null:
		var o := {"mode": "idle", "talk": false}
		o.merge(opts, true)
		return room.spawn_npc(id, str(opts.get("sprite", SPRITES.get(id, id))), at, o)
	n.position = at
	if opts.has("facing"):
		n.facing = int(opts.facing)
	return n

func gone(room, id: String) -> void:
	var n: NPC = room.find_npc(id) if valid(room) else null
	if n:
		room.remove_npc(n)

## Walks somebody to a place while the scene waits. In a cutscene nobody bumps into anything.
func walk(room, who, to: Vector2, speed: float = 70.0, anim: String = "walk") -> bool:
	if not valid(room) or typeof(who) == TYPE_OBJECT and not is_instance_valid(who):      # the street is gone, and he with it
		return valid(room)
	var a: Actor = who if who is Actor else (figure(room, str(who)) if valid(room) else null)
	if a == null:
		return valid(room)
	var was := a.scripted_anim if a.scripted_anim != anim else ""      # he was walking already: he does not go on walking on the spot
	a.scripted_anim = anim
	var guard := 0
	while valid(room) and is_instance_valid(a) and a.position.distance_to(to) > speed / 60.0 and guard < 1200:
		if get_tree().paused:
			await get_tree().physics_frame
			continue
		var d := (to - a.position).normalized()
		if absf(d.x) > 0.1:
			a.facing = int(signf(d.x))
		a.position += d * speed / 60.0
		guard += 1
		await get_tree().physics_frame
	if is_instance_valid(a):
		if guard < 1200:
			a.position = to
		a.scripted_anim = was
	return valid(room)

## Tess fights along: her bat turns every throw of his that passes her into a Double Play. on = false: she only stands there.
func bat(room, on: bool = true, at: Vector2 = Vector2.INF) -> NPC:
	var t: NPC = room.find_npc("tess")
	if on:
		if t == null:
			t = person(room, "tess", at if at != Vector2.INF else room.clamp_ground(room.player.position - Vector2(room.player.facing * 40.0, 0)))
		t.mode = "batter"
		t.walk_speed = 128.0      # an idle neighbour's 40 would leave her behind him
		if t.held == "":
			t.equip_weapon("bat")
		room.batter = t
	elif t:
		t.mode = "idle"
		t.walk_speed = 40.0
		t.held = ""
		t.weapon_spr.visible = false
		if room.batter == t:
			room.batter = null
	return t

func face(a, dir: int) -> void:
	if a != null and is_instance_valid(a):
		a.facing = dir

func face_each_other(a, b) -> void:
	if a != null and b != null and is_instance_valid(a) and is_instance_valid(b):
		a.facing = 1 if b.position.x > a.position.x else -1
		b.facing = -a.facing

## A pose for as long as it is wanted ("" = back to normal). Falls back to standing when the sheet lacks it.
func pose(a, name: String) -> void:
	if a != null and is_instance_valid(a):
		a.scripted_anim = name if name == "" or a.has_pose(name) else "idle"

# ---------------------------------------------------------------- the room
## A scene begins: the player's hands are off, no event and no wave starts, the camera looks at `x`.
func open(room, x: float = -1.0, zoom: float = 0.0) -> void:
	Story.busy = true
	room.set_cutscene(true)
	if x >= 0.0:
		room.focus_camera(x, zoom)

func close(room) -> void:
	Story.busy = false
	if valid(room):
		room.release_camera()
		room.set_cutscene(false)

## Locks every way out; `id` is a key of LOCKS or the words themselves.
func lock(room, id: String) -> void:
	room.lock_exits(true, short("lock " + id if Content.short.has("lock " + id) else id))

func unlock(room) -> void:
	if valid(room):
		room.lock_exits(false)

## Starts a "manual" wave and waits until everybody is down.
func fight(room, wid: String) -> bool:
	if not valid(room):
		return false
	room.start_wave(wid)
	await room.wave_over(wid)
	return valid(room)

func dark(on: bool, secs: float = 0.6) -> void:
	if on:
		await SceneFlow.fade_out(secs)
	else:
		await SceneFlow.fade_in(secs)

## To another room in the middle of a scene: the screen goes black, the room is loaded, the new one is returned. The scene then
## puts everybody in place and calls dark(false). Null when the player has quit meanwhile.
func go(id: String, spawn: String, secs: float = 0.5) -> Node:
	var here := world
	await SceneFlow.fade_out(secs)
	await Packs.need(id)
	if not is_instance_valid(here) or world != here:      # (or has another game open by now: the scene has no business in it)
		return null
	if world.room and is_instance_valid(world.room):
		world.room.set_cutscene(false)
	world._load_room(id, spawn)
	await get_tree().process_frame
	return world.room if world and is_instance_valid(world.room) else null

## A piece of music for a scene; "" = back to what the room plays.
func music(id: String = "", fade: float = 0.8) -> void:
	if id != "":
		Audio.play_music(id, fade)
	elif world:
		world.play_room_music(fade)

## The card with the four stamps of the plan. `fresh` = the one that comes down now, with a thump ("" = just show it).
func stamps(fresh: String = "", secs: float = 3.0) -> void:
	var red := []
	for row in [["LICENSED", "boss_quill"], ["OPEN", "a4_crew_done"], ["LIT", "a4_lights_done & !a4_dark"], ["PATRONS", "a4_arch_done"]]:
		if GameState.check(row[1]) and row[0] != fresh:
			red.append(row[0])
	if world:
		world.hud.show_stamps(red, fresh, secs)

func card(title: String, sub: String = "") -> void:
	if world:
		world.hud.show_card(title, sub, UIKit.MUSTARD)

func stage(s: String) -> void:
	Story._set_stage(s)
	save()

func flag(f: String, on: bool = true) -> void:
	GameState.set_flag(f, on)

func has(f: String) -> bool:
	return GameState.has_flag(f)

func save() -> void:
	if world and world.room and is_instance_valid(world.room) and world.room.player and not world.room.player.dead:
		world.autosave()

## The numbers in tuning.json act4.<group>.<key>; a pair is [normal, relaxed].
func num(group: String, key: String, fallback: float = 0.0) -> float:
	var v = Content.tuning.get("act4", {}).get(group, {}).get(key, fallback)
	return LaneHazard.warning(v) if v is Array and v.size() == 2 else float(v)
