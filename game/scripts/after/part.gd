class_name AfterPart
extends Act4Part
## What the evenings after the story are made of: the scene helpers of act4/part.gd and what calls, bouts and rides have in common.

## Counts the tries. Whatever waits in a scene of a try that is over must stop: `run += 1; var r := run` where it begins, and behind every
## await `if not mine(r): return`.
var run := 0

func mine(r: int) -> bool:
	return r == run and After.job == self

## One word on the ACTION button, and nothing goes on until a thumb does it, `times` times: ZIPPER, CLAP, SIT DOWN. Any of the five buttons
## will do, pressed anew; the tap that closed a box does not count. He stands still meanwhile. `each` is called after every press with its
## number (from 0), `rest` ticks before the next one counts; `at` = where a gold ring lies on the ground (INF = none).
## False = the room is gone, or this try is over.
##   if not await gesture(room, short("act clap"), Vector2.INF, 5, func(i): Audio.sfx("clack")): return
func gesture(room: Node, word: String, at: Vector2 = Vector2.INF, times: int = 1, each: Callable = Callable(), rest: int = 14) -> bool:
	if not valid(room):
		return false
	var r := run
	var on_job := After.job == self
	var p: Player = room.player
	var was: Dictionary = p.calm
	var pressed := [false]             # a lambda keeps a copy of a number, but shares a list
	p.set_calm({"speed": 0.0, "pose": str(was.get("pose", "")), "keys": ["punch", "kick", "jump", "guard"], "drop": false})
	var ring: CombatMarks.Zone = null
	if at != Vector2.INF:
		ring = CombatMarks.Zone.new()
		ring.position = at
		ring.look(CombatMarks.USE_COL, 26.0, 10.0, 0.5)
		ring.z_index = -14
		room.add_child(ring)
	var done := 0
	var t := 12
	var ok := true
	while done < times and ok:
		if not get_tree().paused:
			t -= 1
			if t > 0:
				p.buf.clear()
			elif room.offers.is_empty():
				room.offer("gesture", word, word, p, func(): pressed[0] = true, Vector2(9999, 9999))
			for a in ["punch", "kick", "jump", "guard"]:
				if t <= 0 and p.consume(a):
					pressed[0] = true
			if pressed[0]:
				pressed[0] = false
				room.withdraw("gesture")
				if each.is_valid():
					each.call(done)
				done += 1
				t = rest
		if done < times:
			await get_tree().physics_frame
			ok = valid(room) and is_instance_valid(p) and r == run and (not on_job or After.job == self)
	if is_instance_valid(ring):
		ring.queue_free()
	if valid(room) and is_instance_valid(p):
		room.withdraw("gesture")
		p.set_calm(was)
	return ok

# ---------------------------------------------------------------- to be overridden
## Nico has gone down while this piece's job runs. True = it has dealt with it. It asks what now (ResultSheet, a bench), gets him up
## (get_up) and says what comes next (run += 1), but it does not play the next try itself: until it returns the next knock-out goes
## unheard and the pause menu stays shut. False is the ordinary defeat with its loss of cash: never for a job.
func knocked_out(_room: Node) -> bool:
	return false

## The rules of the job for this room: closed streets, who may attack, whether he always runs, the night. Called when the job begins and
## in every room he enters while it runs, because room and player are new there.
func dress(_room: Node) -> void:
	pass

## The sheets that go along into the next room of the job: the same people wait there, and unpacking them again costs a moment each.
func cast() -> Array:
	return []

## A saved game is loaded in this room: does the job of this piece go on there? (It then has it at once, before the room is built.)
func resumes(_room_id: String) -> bool:
	return false

## He gets up again after a knock-out, with this share of his health.
func get_up(room: Node, share: float = 1.0) -> void:
	if valid(room) and is_instance_valid(room.player):
		room.player.get_up(roundi(GameState.max_hp() * share))

## What plays in every room this piece's job goes through: "" = the room's own music, "none" = nothing.
func plays() -> String:
	return ""

## Every tick of the fight while this piece's job runs: not in a pause, not in the moment of a hard blow.
func tick(_room: Node) -> void:
	pass

## What he is to do next, as long as this piece has something to say about it; "" = the next one is asked.
func objective() -> String:
	return ""

## Puts words of its own into a text: "{lamps}" and the like. Only asked for texts that still have a bracket.
func fill(text: String) -> String:
	return text

## The job ends without a result: the player has left for the title screen or loaded another save.
func dropped() -> void:
	pass

## The world wants to save while this piece's job runs. Only where he can go on from (a stop of the line, the start of a call).
func saves_here() -> bool:
	return false

## What the pause menu calls giving up ("Hang up"), what stands below it, what it asks before, and what it does; "" = there is
## nothing to give up.
func quit_word() -> String:
	return ""

func quit_note() -> String:
	return "This one counts as lost"

func quit_ask() -> String:
	return "%s? This one counts as lost." % quit_word()

func give_up() -> void:
	pass

## A card for the pause menu while nothing runs: {text, sub, do (a Callable), off (gray)}; {} = none.
func pause_card() -> Dictionary:
	return {}

# ---------------------------------------------------------------- its data and its book
## Whose data and whose book it uses: its own name. A second file of the same piece (opening.gd of the story) says the first one's.
func root() -> String:
	return str(name)

## The table "own" of data/after/<root>.json.
func own() -> Dictionary:
	return Content.after.get(root(), {})

## What the player has done here: a table in the save that New Game+ keeps.
func book(key: String = "") -> Dictionary:
	var k := key if key != "" else root()
	if not GameState.after.get(k) is Dictionary:
		GameState.after[k] = {}
	return GameState.after[k]

## A number of this piece: own.num.<group>.<key>; a pair is [normal, relaxed], as in Act IV.
func num(group: String, key: String, fallback: float = 0.0) -> float:
	var v = own().get("num", {}).get(group, {}).get(key, fallback)
	return LaneHazard.warning(v) if v is Array and v.size() == 2 else float(v)

# ---------------------------------------------------------------- fighters
## People come in and are beaten: true when the last one is down, false when the room is gone or `opts.stop` (a Callable) said so.
##   ids     ["rats_brawler", {"id": "rats_heavy", "name": "Big Lou"}, ..]
##   opts    heat, floor (the tier of the place), sides [1, -1], max (on their feet at once), gap (seconds), hat, opts (for all of them),
##           on_spawn(enemy), stop() -> bool
## Nobody can hang up a fight: after 20 seconds without a blow whoever is out of the picture walks in again, after a minute the furthest
## one has gone home and counts as beaten.
func beat(room, ids: Array, opts: Dictionary = {}) -> bool:
	var p := Pay.foes(int(opts.get("floor", 2)), int(opts.get("heat", 0)))
	var most := int(opts.get("max", 4 if GameState.level < 12 else 5))
	var sides: Array = opts.get("sides", [1, -1])
	var stop: Callable = opts.get("stop", Callable())
	var waiting := ids.duplicate()
	var here: Array = []
	var n := 0
	var gap := 0
	var sum := 0                 # as in Room._watch_standstill: nothing has changed for this many ticks
	var since := 0
	while valid(room):
		if get_tree().paused:
			await get_tree().physics_frame
			continue
		if opts.has("stop") and (not stop.is_valid() or stop.call()):      # whoever asked for the fight may be gone himself
			return false
		here = here.filter(func(e): return is_instance_valid(e) and not e.dead and not e.counted and not e.is_queued_for_deletion())
		if waiting.is_empty() and here.is_empty():
			return true
		gap -= 1
		if not waiting.is_empty() and here.size() < most and gap <= 0:
			var row = waiting.pop_front()
			var o: Dictionary = {"tier": p.tier, "hp_mult": p.hp, "power_mult": p.power, "drops": []}
			o.merge(opts.get("opts", {}), true)
			if row is Dictionary:
				for k in row:
					o[k] = float(row[k]) * float(o.get(k, 1.0)) if k in ["hp_mult", "power_mult"] else row[k]
			var e := Story._spawn_from_side(room, str(row.id) if row is Dictionary else str(row), int(o.get("side", sides[n % sides.size()])), o)
			here.append(e)
			if opts.has("on_spawn"):
				opts.on_spawn.call(e)
			n += 1
			gap = int(float(opts.get("gap", 0.5)) * 60.0)
		var now := int(room.player.hp) + waiting.size()
		for e in here:
			now += 100000 + int(e.hp)
		since = 0 if now != sum else since + 1
		sum = now
		if since >= int(Content.tune("after", "gone", 3600.0)):
			since = 0
			here.sort_custom(func(a, b): return absf(a.position.x - room.player.position.x) > absf(b.position.x - room.player.position.x))
			room.remove_actor(here.pop_front())
		elif since > 0 and since % int(Content.tune("after", "still", 1200.0)) == 0:
			for e in here:
				e.start_afresh()
		await get_tree().physics_frame
	return false

## Everybody who came in with beat() leaves the field at once (the call is over before they are).
func clear_foes(room) -> void:
	if not valid(room):
		return
	for a in room.actors.duplicate():
		if is_instance_valid(a) and a is Enemy and not a.ally and not a.dead:
			room.remove_actor(a)
	if room.boss_active and room.boss_cfg.is_empty():      # a boss of ours was among them: no bar without him
		room.boss_active = false
		room.boss_actors.clear()
		world.boss_bar(null)
