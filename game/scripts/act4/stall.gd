class_name Act4Stall
extends RefCounted
## A stall at the fair, played standing still: a place to stand, a clock or a number of balls, hits and misses with
## somebody's remarks, and a way out at any moment. stalls.gd makes its three stalls with it; anything else in which Nico
## stands and presses (the photo booth, a side job) can be made the same way:
##
##	var s := Act4Stall.new(self, room, {"id": "ducks", "spot": Vector2(1242, 256), "balls": 5, "hud": "a4_ducks",
##		"who": {"strand_juggler": oops, "tess_fair": tess}})
##	if await s.begin():                      # he walks to his place, his own weapon is put away, the screen shows the count
##		s.hold("baseball")                   # something of the stall's in his hand ("" = nothing)
##	while await s.tick():                    # one tick of play; false = over, and s.why says how
##		if s.pressed() != "":                # the button of "keys" he has pressed, each press once
##			s.balls -= 1
##			s.hit("a4_ducks_hit")            # or s.miss("a4_ducks_miss"): one row of that pool, somebody says it
##	if await s.finish():                     # hands, weapon, people and screen as they were; false = the room has gone
##		...                                  # the prize: give it BEFORE the first box
##
## Nothing here is a cutscene. A cutscene switches off the touch buttons and the pause menu; this uses Player.set_calm(), so
## the buttons work, the menu opens, and the clock stands whenever the room does. Never call it inside open() .. close(), or
## rather: begin() ends a cutscene. While it is played Story.busy is on: no event, no other talk and no stroller comes in.
##
## The options, all of them optional:
##   id        what it is called                              spot, facing  where he stands and looks (else: where he is)
##   cast      [[npc, place], ..] who walks to a place with him while he walks to his
##   keys      the buttons that count (punch, kick, interact) pose          what he does while he waits ("" = stands)
##   secs      the clock; grace: how long it waits for his first press (4 s)
##   goal      so many hits win at once                       balls         how many he has; `flying` ones are waited for
##   lanes     [y, ..]: up and down take him from one to the next; `lane` is the one he starts in, `standing` = he is there
##   hud       a line of the script's HUD table; "timer" false hides the clock, "lamps" shows the balls as a row of lamps
##   who       {speaker of the remarks: figure}; a remark of somebody who is not here (null) is never picked
##   cam, zoom where the camera looks meanwhile
##   free      he walks and fights as always (the high striker); more than `leash` (170) from the spot is "left"
##
## How it ends, s.why: "won" (goal), "time", "balls", "left" (left or right held for a second: he turns away from the counter;
## let go in time, and he is back. "free": he walks off), "fight" (somebody came for trouble), "gone" (another room, or the player quit); a scene may set it to a word of its own, too. After every round each
## part of the act that has a `stall_over(room, stall)` is told.

const TURNS := 14             # ticks of holding left or right until he turns away from the counter ..
const AWAY := 56              # .. and until he has left it
const SIDE := 3.3             # how far he sidesteps in a tick when he changes lanes
const AGAIN := 26             # held up or down, he goes on to the next lane after so many ticks

static var now: Act4Stall     # the one that is being played

var part: Act4Part
var room: Node
var nico: Player
var o := {}
var id := ""
var why := ""                 # "" while it is played
var t := 0                    # ticks of play
var left := 0                 # ticks on the clock
var running := false          # the clock runs
var goal := 0
var hits := 0
var misses := 0
var balls := 0
var flying := 0               # balls in the air: neither the clock nor the last ball ends it before they are down
var lanes: Array = []
var lane := 0
var standing := true
var spot := Vector2.ZERO
var _seen := -1
var _was_busy := false
var _own: Array = ["", 0]     # his own weapon
var _given := ""
var _rest := ""               # what he does when he only stands (the walrus in his arms): not while he plays
var _look := 1
var _people: Array = []
var _free_stick := false      # he has let go of the stick since he stands here: only then holding it means "away"
var _aside := 0
var _push := 0
var _mouth := 0               # ticks until somebody may speak again
var _voice: Actor
var _lines: Array = []
var _last := ""
var _shown := ""

## Is something played in this room? Who walks with Nico stays where the stall wants her, and keeps her remarks for later.
static func playing(r) -> bool:
	return now != null and r != null and is_instance_valid(r) and now.room == r

func _init(p: Act4Part, r: Node, opts: Dictionary) -> void:
	part = p
	room = r
	nico = r.player
	o = opts
	id = str(o.get("id", ""))
	goal = int(o.get("goal", 0))
	balls = int(o.get("balls", 0))
	left = int(float(o.get("secs", 0.0)) * 60.0)
	lanes = o.get("lanes", [])
	lane = int(o.get("lane", 0))
	spot = o.get("spot", nico.position)

# ---------------------------------------------------------------- beginning, playing, ending
func begin() -> bool:
	if not part.valid(room) or playing(room) or nico.dead:
		why = "gone"
		return false
	now = self
	_was_busy = Story.busy
	Story.busy = true
	room.release_camera()
	if room.cutscene:
		room.set_cutscene(false)
	if o.has("cam"):
		room.focus_camera(float(o.cam), float(o.get("zoom", 0.0)))
	_own = [nico.held, nico.held_dur]
	hold("")
	_rest = nico.rest_pose
	nico.rest_pose = ""
	if nico.state == "carry":
		nico.set_state("idle")
	if o.get("free", false):
		return true
	nico.set_calm({"speed": 0.0, "act": false, "drop": false, "pose": "walk", "keys": o.get("keys", ["punch", "kick", "interact"])})
	var cast: Array = [[nico, spot]] + o.get("cast", [])
	for i in 300:
		var there := true
		for c in cast:
			there = go(c[0], c[1], 105.0) and there
		if there:
			break
		if not await beat():
			why = "gone"
			return false
	for c in cast:
		if is_instance_valid(c[0]):
			c[0].position = c[1]
	nico.calm["pose"] = str(o.get("pose", ""))
	_look = int(o.get("facing", nico.facing))
	nico.facing = _look
	nico.buf.clear()
	return true

## One tick in which the room really ran: the menu, a text box and the short stop of a hit hold the stall as they hold the room.
func beat() -> bool:
	await part.get_tree().physics_frame
	while part.valid(room) and (room.ticks == _seen or room.cutscene or part.world.dialogue_active()):
		await part.get_tree().physics_frame
	if not part.valid(room):
		return false
	_seen = room.ticks
	return true

func tick() -> bool:
	if why != "":
		return false
	if not await beat() or not is_instance_valid(nico):
		why = "gone"
		return false
	t += 1
	running = running or t > float(o.get("grace", 4.0)) * 60.0
	if running and left > 0:
		left -= 1
		if o.get("timer", true) and left < 300 and left % 60 == 0:
			Audio.sfx("countdown_tick", -8.0)
	_feet()
	_speech()
	if nico.dead or room.combat_active():
		why = "fight"
	elif _walks_off():
		why = "left"
	elif goal > 0 and hits >= goal:
		why = "won"
	elif flying <= 0 and o.has("secs") and left <= 0:
		why = "time"
	elif flying <= 0 and o.has("balls") and balls <= 0:
		why = "balls"
	_count()
	return why == ""

func finish() -> bool:
	if now == self:
		now = null
	if part.world and is_instance_valid(part.world):
		part.world.hud.set_timer("")
		if o.get("lamps", false):
			part.world.hud.set_bulbs(0, 0)
	if not part.valid(room) or not is_instance_valid(nico):
		return false                         # whoever enters a room finds his hands free anyway
	room.release_camera()
	if not o.get("free", false):
		nico.set_calm({})
	if nico.rest_pose == "":
		nico.rest_pose = _rest
	if nico.held == _given:
		hold("")
	if _own[0] != "":
		if nico.held == "":
			nico.equip_weapon(_own[0], _own[1])
		else:                                # he has picked something up meanwhile: his own lies beside him
			room.spawn_weapon_pickup(_own[0], room.clamp_ground(nico.position + Vector2(14, 2)), _own[1], 2.0)
	for p in _people:
		give_back(p)
	Story.busy = _was_busy
	for q in Act4.parts.values():
		if q.has_method("stall_over"):
			q.stall_over(room, self)
	return true

func _walks_off() -> bool:
	if o.get("free", false):
		return absf(nico.position.x - spot.x) > float(o.get("leash", 170.0))
	return _aside > AWAY

# ---------------------------------------------------------------- his hands and feet
## The button he has just pressed ("" = none). His first press starts the clock.
func pressed() -> String:
	for k in o.get("keys", ["punch", "kick", "interact"]):
		if nico.consume(k):
			running = true
			return k
	return ""

func hold(w: String) -> void:
	_given = w
	if w != "":
		nico.equip_weapon(w, 99)
	else:
		nico.held = ""
		nico.weapon_spr.visible = false

## Up and down take him to another lane, left or right held turns him away from the counter.
func _feet() -> void:
	if o.get("free", false):
		return
	var to := spot
	if not lanes.is_empty():
		var y := nico.move_input.y
		if absf(y) < 0.35:
			_push = 0
		elif absf(y) > 0.55:
			if _push % AGAIN == 0:
				lane = clampi(lane + (1 if y > 0.0 else -1), 0, lanes.size() - 1)
			_push += 1
		to.y = float(lanes[lane])
	var x := nico.move_input.x
	_free_stick = _free_stick or absf(x) < 0.3
	_aside = _aside + 1 if _free_stick and absf(x) > 0.7 and absf(nico.move_input.y) < 0.4 else 0
	if _aside > TURNS:
		to.x = nico.position.x + signf(x)
	standing = nico.position.distance_to(to) < 0.5
	nico.position = Vector2(move_toward(nico.position.x, to.x, SIDE), move_toward(nico.position.y, to.y, SIDE))
	nico.facing = int(signf(x)) if _aside > TURNS else _look
	nico.calm["pose"] = str(o.get("pose", "")) if standing else "walk"

# ---------------------------------------------------------------- what is said
func hit(pool: String = "", secs: float = 0.0) -> bool:
	hits += 1
	return pool != "" and remark(pool, secs)

func miss(pool: String = "", secs: float = 0.0) -> bool:
	misses += 1
	return pool != "" and remark(pool, secs)

## One row of a pool at random, never the same twice running, by somebody who is here. While somebody speaks, nobody else does.
func remark(pool: String, secs: float = 0.0) -> bool:
	if _mouth > 0 or not _lines.is_empty():
		return false
	var rows: Array = Content.bubbles.get(pool, []).filter(func(r): return speaker(str(r[0])) != null)
	if rows.size() > 1:
		rows = rows.filter(func(r): return str(r[1]) != _last)
	if rows.is_empty():
		return false
	_say(rows[randi() % rows.size()], secs)
	return true

## Every row of BUBBLES[id], one after the other. This is news: a remark that is still in the air gives way.
func tell(what: String) -> void:
	_mouth = 0
	_lines = Content.bubbles.get(what, []).filter(func(r): return speaker(str(r[0])) != null)
	_speech()

func quiet() -> bool:
	return _mouth <= 0 and _lines.is_empty()

## Whoever is speaking stops: the scene goes on with a line of its own.
func hush() -> void:
	_lines = []
	if _mouth > 0 and _voice != null and is_instance_valid(_voice) and part.valid(room):
		room.call_out(_voice, "")
	_mouth = 0

func speaker(who: String) -> Actor:
	if o.get("who", {}).has(who):
		var a = o.who[who]
		return a if a != null and is_instance_valid(a) else null
	return part.figure(room, who)

func _speech() -> void:
	if _mouth > 0:
		_mouth -= 1
	elif not _lines.is_empty():
		_say(_lines.pop_front(), 0.0)

func _say(row: Array, secs: float) -> void:
	var a := speaker(str(row[0]))
	var words := Story.format_text(str(row[1]))
	if secs <= 0.0:
		secs = Act4Part.reading(words)
	if _voice != a and _voice != null and is_instance_valid(_voice):
		room.call_out(_voice, "")            # never two bubbles at once
	room.call_out(a, words, secs)
	_voice = a
	_last = str(row[1])
	_mouth = int(secs * 60.0) + 8

# ---------------------------------------------------------------- the screen
func _count() -> void:
	var sub := ""
	if o.has("secs") and o.get("timer", true):
		var s := int(ceilf(left / 60.0))
		sub = "%d:%02d" % [floori(s / 60.0), s % 60]
	var words := ""
	if o.has("hud"):
		words = Act4Part.short("hud " + str(o.hud), str(hits) if "/" in str(Content.short.get("hud " + str(o.hud), "")) else "%d/%d" % [hits, goal])
	if words + sub + str(balls) == _shown:
		return
	_shown = words + sub + str(balls)
	part.world.hud.set_timer(words, sub)
	if o.get("lamps", false):
		part.world.hud.set_bulbs(balls, int(o.balls))

# ---------------------------------------------------------------- other people
## Somebody does what the stall wants for a while. finish() gives them back; a scene that needs them longer keeps the note
## borrow() returns and calls give_back() itself.
func lend(n: NPC) -> void:
	if n != null:
		_people.append(borrow(n))

static func borrow(n: NPC) -> Dictionary:
	var note := {"who": n, "mode": n.mode, "rest": n.rest_pose, "held": n.held, "dur": n.held_dur}
	n.mode = "stall"                         # no mode of NPC.think: she stands where she is put
	n.vel = Vector2.ZERO
	n.scripted_anim = ""
	return note

static func give_back(note: Dictionary) -> void:
	var n = note.get("who")
	if n == null or not is_instance_valid(n):
		return
	n.mode = note.mode
	n.rest_pose = note.rest
	n.scripted_anim = ""
	if n.held != note.held:
		n.held = ""
		n.weapon_spr.visible = false
		if note.held != "":
			n.equip_weapon(note.held, note.dur)

## One tick of somebody's way to a place while the game goes on. True when they are there.
static func go(a, to: Vector2, speed: float) -> bool:
	if a == null or not is_instance_valid(a):
		return true
	var d: Vector2 = to - a.position
	if d.length() <= speed / 60.0:
		a.position = to
		if a.scripted_anim == "walk":
			a.scripted_anim = ""
		return true
	a.position += d.normalized() * speed / 60.0
	a.scripted_anim = "walk"
	if absf(d.x) > 2.0:
		a.facing = 1 if d.x > 0.0 else -1
	return false
