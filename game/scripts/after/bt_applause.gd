extends BtShow
## The real house of the Big Top (docs/after_hours/2_bigtop.md 5): it remembers his last two tricks, warms up when he does something new,
## throws things when it is full, warns him, and Tess talks about it all from her desk. bigtop.gd makes one for every evening; whoever
## plays in the ring talks to it through the functions of BtShow. More, for whoever puts the evening together:
##
##   show.lay("peanuts", Vector2(640, 281))     a gift lies there already (from the second try on)
##   show.say("bt_lost_air", "1")               a row of own.air at once, whatever was said before
##   BtRule.worth(what), BtRule.trick(what, n)  how a rule has its say when points are counted
##
## A trick is counted once, however many men it hits: what lands within TOGETHER ticks (or belongs to the same swing, or the same flight
## of a man) is one trick with n men. Only then the sign turns, so knows() never knows the blow that is just arriving.

const TOGETHER := 12
const FLIGHT := 90                   # so long a man may be in the air and still belong to the throw that sent him there
const ROLLS := 40                    # .. and a thing that rolls on through the next one
const TOSSES := ["thrown_body", "reversal_throw", "giant_spin", "back_breaker"]
const RANK := {"low": 9, "trick": 8, "answer": 8, "win": 8, "bravo": 7, "floored": 6, "lap": 6, "down": 5, "combo": 5, "throw": 4,
	"again": 4, "half": 4, "open": 3, "pose": 3}
const KEYS := ["punch", "kick", "jump", "guard", "interact"]
const TIERS := {-1: Vector2(300, 176), 1: Vector2(980, 176)}
const ON_AIR := Vector2(756, 133)
const STALE := 420                   # what waited longer than this is no news any more

var t := 1000                        # ticks of fight this evening
var row := 0                         # how often the last trick has come again without another one between
var streak := 0                      # his blows since something landed on him
var idle := 0
var now := {}                        # the trick that is still being counted: {what, word, at, start, men, floor, judged, mult}
var last := {}                       # the one before
var flight := {}                     # the throw whose man is still in the air
var hers := 0                        # so many ticks more whatever he does is new: Tess was first
var star_free := false
var offered := false
var posing := 0
var shout := 0
var gifts: Array = []
var gift_no := 0
var ovation := false                 # the house stands up for him once an evening
var first := {}                      # what the house says only once
var bells := 0
var halved := false
var said := {}
var waiting := {}
var gap := 0
var talking := 0
var act := ""
var stand := 0                       # ticks the tiers stay on their feet
var falling := 0.0                   # the bulbs run down from here after a BRAVO
var lit := -1.0
var was := ""
var beat := 0
var repeat := false
var star: CombatMarks.Zone
var red: Sprite2D
var murmur: AudioStreamPlayer
var claps: AudioStreamPlayer
var _hears: Node                     # the room whose signals it listens to

func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS          # it clears the screen when the sheet comes, and that one stops the game

func begin(kept: Dictionary = {}) -> void:
	super.begin(kept)
	_attach()
	_pose_over()
	_star_off()
	_sweep()
	points = _n("start")
	for x in [now, last, flight]:
		x.clear()
	row = 0
	streak = 0
	idle = 0
	hers = 0
	falling = 0.0
	stand = 0
	halved = false
	waiting = {}
	lit = -1.0
	was = "curtain"
	_sign()

func _n(k: String, fallback: float = 0.0) -> float:
	return tent.num("applause", k, fallback)

## The loops run from the curtain on, unheard at first: a browser that unpacks a sound in the middle of a fight stops for a moment.
func _attach() -> void:
	if room == null or _hears == room:
		return
	_hears = room
	room.trick.connect(_on_trick)
	room.nico_hit.connect(_on_hit)
	repeat = GameState.has_flag("bt_%da" % tent.no)
	murmur = _loop("crowd_murmur_loop", -16.0)
	claps = _loop("crowd_clap_loop", -60.0)
	if room.vis != null:
		red = room.vis.new_glow(15.0)
		red.position = ON_AIR
		room.vis.paint_glow(red, Color(1.0, 0.25, 0.18), 0.9)
		red.visible = false
		room.add_child(red)

func _loop(id: String, db: float) -> AudioStreamPlayer:
	var p := AudioStreamPlayer.new()
	p.bus = "SFX"
	p.process_mode = Node.PROCESS_MODE_PAUSABLE
	p.volume_db = db
	p.stream = Audio._stream(Audio.SFX_DIR + id + ".ogg")
	if p.stream is AudioStreamOggVorbis:
		p.stream.loop = true
	add_child(p)
	if p.stream != null:
		p.play()
	return p

# ---------------------------------------------------------------- what he does
func _on_trick(what: String, target: Node, res: String, floored: bool) -> void:
	if not tent.fighting() or what == "return":
		return
	if what == "perfect":
		add(_n("perfect"))
		return
	if not res in ["hit", "armor"]:
		return
	idle = 0
	streak += 1
	if streak == 10:
		air("combo")
	if floored:
		air("down")
	if what == "thrown" and target is Actor:
		_pie(target)
	var w := word(what)
	if w == "":
		return
	if what == "thrown_body" and not flight.is_empty() and t - int(flight.at) <= FLIGHT:
		_more(flight, target, floored)
		flight.at = t
		if target.state == "thrown":          # he has landed himself
			flight = {}
		return
	var p: Player = room.player
	var start: int = t - p.atk_t if p.state == "attack" and p.atk_id == what else -1
	for x in [now, last]:
		if not x.is_empty() and x.what == what and (t - int(x.at) <= (ROLLS if what == "thrown" else TOGETHER) or (start > 0 and absi(start - int(x.start)) <= 1)):
			_more(x, target, floored)
			return
	_judge()
	now = {"what": what, "word": w, "at": t, "start": start, "men": [], "floor": [], "judged": false, "mult": 1.0}
	for r in tent.rules:
		now.mult *= r.worth(what)
	_more(now, target, floored)
	if what in TOSSES:
		flight = now if what != "thrown_body" or target.state != "thrown" else {}

## One more man of the same trick. When it has been counted already only he is counted.
func _more(x: Dictionary, target: Node, floored: bool) -> void:
	var id := target.get_instance_id()
	if not id in x.men:
		x.men.append(id)
	if floored and not id in x.floor:
		x.floor.append(id)
		if x.judged:
			add((_n("down") if x.floor.size() == 1 else _n("down_more")) * float(x.mult))

func _judge() -> void:
	if now.is_empty():
		return
	var x := now
	now = {}
	last = x
	x.judged = true
	var w: String = x.word
	var got := _n("same")
	var again := false
	if hers > 0 or not knows(w):
		got = _n("fresh")
		row = 0
	elif w != sign[1]:
		got = _n("other")
		row = 0
	else:
		again = true
		row += 1
		got = _n("same") if row == 1 else _n("again")
		if row == 2:
			air("again")
	if w != sign[1]:
		sign = [sign[1], w]
	hers = 0
	if not x.floor.is_empty():
		got += _n("down") + _n("down_more") * (x.floor.size() - 1)
	told.append(["trick", w, got])
	_sign(again)
	if w == "THROW":
		air("throw")
	for r in tent.rules:
		r.trick(x.what, x.men.size())
	add(got * (float(x.mult) if got > 0.0 else minf(float(x.mult), 1.0)))

func _on_hit(_from: Actor, res: String, floored: bool, _blow: Dictionary) -> void:
	if not tent.fighting() or not res in ["hit", "armor"]:
		return
	idle = 0
	streak = 0
	told.append(["hurt", "floored" if floored else "hit"])
	add(_n("floored") if floored else _n("hit"))
	if floored:
		air("floored")
		if _once("floored") and room.player.hp > 0:
			_house_says(2, -1 if room.player.position.x < 640.0 else 1)

func add(n: float) -> void:
	super.add(n)
	_full()

func warm(to: float) -> void:
	super.warm(to)
	_full()

func turn() -> void:
	super.turn()
	hers = int(tent.num("company", "turn", 180.0))
	idle = 0
	air("turn")
	_sign()

func answer(who: String) -> void:
	super.answer(who)
	_stand_up(90)

func count(star_name: String, n: int = 1) -> void:
	super.count(star_name, n)
	_progress(star_name)

## PANCAKES 2/3, and when it is earned it is his, whatever becomes of the evening.
func _progress(what: String) -> void:
	var e: Dictionary = tent.evening(tent.no)
	for k in ["b", "c"]:
		var goal: Array = e.get(k, ["", 0])
		var id := "bt_%d%s" % [tent.no, k]
		if str(goal[0]) != what or GameState.has_flag(id):
			continue
		var have := int(stars[what])
		if have >= int(goal[1]):
			GameState.set_flag(id)
			Audio.sfx("quest_complete")
			tent.world.hud.toast(str(tent.own().stars.get(id, "")), UIKit.MUSTARD, 4.0)
			tent._write()                    # (and the guest's hat with it, if this was the last of the three)
		elif tent.own().progress.has(id):
			_one_toast(str(tent.own().progress[id]), " %d/%d" % [have, int(goal[1])])

## The new count takes the place of the one that still hangs there.
func _one_toast(head: String, tail: String) -> void:
	var box: Node = tent.world.hud.toast_box
	for c in box.get_children():
		if str(c.get_meta("said", [""])[0]).begins_with(head):
			box.remove_child(c)
			c.queue_free()
	tent.world.hud.toast(head + tail, UIKit.CREAM, 1.8)

# ---------------------------------------------------------------- BRAVO
func _full() -> void:
	if points < _n("full", 100.0) or not tent.state in ["bout", "guest", "pause"]:
		return
	points = _n("after")
	falling = _n("full", 100.0)
	sign = ["", ""]
	row = 0
	count("bravo")
	air("bravo")
	_sign()
	_stand_up(240)
	Audio.sfx("applause")
	Audio.sfx("crowd_cheer", -2.0)
	if tent.company != null:
		tent.company.ours()
		return
	room.big_word("BRAVO!", Vector2(640, 118), 1.0)
	gift()

## Something useful out of the front row, beside him. Whoever is hurt gets peanuts.
func gift() -> void:
	var p: Player = room.player
	var g := "peanuts"
	if p.hp >= p.max_hp * tent.num("gift", "peanuts_under", 0.5):
		var order: Array = tent.own().lists.gift_order
		g = str(order[gift_no % order.size()])
		gift_no += 1
		if g == "mallet" and p.held != "":
			g = "coins"
	for i in (int(tent.num("gift", "pies", 2.0)) if g == "pies" else 1):
		_throw_in(g, _spot(), int(tent.num("gift", "fly", 40.0)) + i * 8)
	if _once("gift"):
		room.call_from(Vector2(gifts.back().position.x, 362), _house_word(3), 1.0)          # from below, or it would hide what flies

## A gift that lies there already.
func lay(g: String, at: Vector2) -> void:
	_throw_in(g, at, 0)

func _throw_in(g: String, at: Vector2, fly: int) -> void:
	var x := Gift.new()
	x.show = self
	x.kind = g
	x.fly = fly
	x.lie = int(tent.num("gift", "lie", 720.0))
	x.blink = int(tent.num("gift", "blink", 180.0))
	x.position = at
	gifts.append(x)
	room.add_thing(x)

## 46 units beside him, on the side with fewer men, where nobody stands and nothing lies.
func _spot() -> Vector2:
	var p: Player = room.player
	var near: Array = tent.own().lists.gift_x
	var away: float = tent.num("gift", "away", 46.0)
	var west := 0
	var east := 0
	for a in room.actors:
		if a is Enemy and not a.dead and a.team == Actor.TEAM_ENEMY:
			if a.position.x < p.position.x:
				west += 1
			else:
				east += 1
	var side := -1.0 if west < east else 1.0
	for more in [0.0, 14.0, 28.0, 46.0]:
		for s in [side, -side]:
			for dy in [0.0, 14.0, -14.0, 28.0, -28.0]:
				var at := Vector2(p.position.x + s * (away + more), p.position.y + dy)
				if at.x >= float(near[0]) and at.x <= float(near[1]) and at.y >= room.walk_top + 14.0 and at.y <= room.walk_bot - 8.0 and _free(at):
					return at
	return Vector2(clampf(p.position.x + side * away, float(near[0]), float(near[1])), clampf(p.position.y, room.walk_top + 14.0, room.walk_bot - 8.0))

func _free(at: Vector2) -> bool:
	for g in gifts:
		if is_instance_valid(g) and absf(g.position.x - at.x) < 24.0 and absf(g.position.y - at.y) < 12.0:
			return false
	for a in room.actors:
		if a.team != Actor.TEAM_NEUTRAL and absf(a.position.x - at.x) < 20.0 and absf(a.position.y - at.y) < 11.0:
			return false
	return room.pickups.all(func(q): return absf(q.position.x - at.x) >= 22.0 or absf(q.position.y - at.y) >= 11.0) and not room.point_blocked(at, 6.0)

## Gifts and whatever else lies about: fish and bottles that hit nobody, a mallet he has let go of. (Money stays, it is his.)
func _sweep() -> void:
	for g in gifts.duplicate():          # (each of them takes itself off the list)
		if is_instance_valid(g):
			g.gone()
	gifts.clear()
	if room != null:
		for q in room.pickups.duplicate():
			if q.kind == "weapon":
				room.remove_pickup(q)

## A pie in the face. An ordinary man sees stars (the weapon does that), a guest wipes his eyes and is wide open meanwhile.
func _pie(who: Actor) -> void:
	for pr in room.projectiles:
		if pr.weapon_id == "cream_pie" and pr.hit.has(who.get_instance_id()):
			var s := Splash.new()
			s.who = who
			s.life = int(tent.num("gift", "pie_wipe", 75.0))
			room.add_thing(s)
			Audio.sfx("tuna_slap", -3.0)
			if who.is_boss and who.hp > 0 and who.state in ["idle", "walk", "hurt", "attack", "dizzy"] and not (who.brain is BtGuest and who.brain.trick_on):
				who.set_state("hurt")
				who.hitstun = s.life
			return

# ---------------------------------------------------------------- the star in the middle
## Free once a bout, as long as nobody is near it: he stands on it, presses ACTION and holds a pose. If nobody spoils it the house likes it.
func _star() -> void:
	var at := _v("star")
	var p: Player = room.player
	if posing > 0:
		posing -= 1
		var spoilt: bool = not p.state in ["idle", "walk"] or not p.calm.has("bt")
		var pressed: bool = posing < 60 and (KEYS.any(func(k): return p.peek(k)) or p.move_input.length() > 0.5)
		if posing <= 0 or spoilt or pressed:
			var done := posing <= 0 and not spoilt
			_pose_over()
			if done:
				add(_n("pose"))
				air("pose")
				_stand_up(90)
				Audio.sfx("applause", -5.0)
		return
	var alone: float = tent.num("star", "alone", 60.0)
	var free: bool = star_free and room.actors.all(func(a): return a == p or a.dead or a.team != Actor.TEAM_ENEMY or a.position.distance_to(at) >= alone)
	if free != offered:
		offered = free
		if free:
			room.offer("bt_star", "SHOW OFF", "Show off", at, _pose, _v("star_r"))
			star = CombatMarks.Zone.new()
			star.position = at
			star.look(CombatMarks.USE_COL, 30.0, 12.5, 0.35)
			star.z_index = -14
			room.add_child(star)
		else:
			_star_off()
	var r := _v("star_r")
	if offered and absf(p.position.x - at.x) <= r.x and absf(p.position.y - at.y) <= r.y:
		star.look(CombatMarks.USE_COL, 30.0, 12.5, 1.0)
		tent.hint_once("bt_hint_star")
	elif offered:
		star.look(CombatMarks.USE_COL, 30.0, 12.5, 0.35)

func _v(list: String) -> Vector2:
	var v: Array = tent.own().lists[list]
	return Vector2(float(v[0]), float(v[1]))

func _pose() -> void:
	star_free = false
	_star_off()
	posing = int(tent.num("star", "ticks", 70.0))
	room.player.set_calm({"speed": 0.0, "pose": "cheer", "keys": KEYS, "act": false, "drop": false, "bt": true})
	Audio.sfx("crowd_ooh", -6.0)

func _pose_over() -> void:
	posing = 0
	if room != null and is_instance_valid(room.player) and room.player.calm.has("bt"):
		var pressed: Dictionary = room.player.buf.duplicate()      # the button that ends it does at once what it always does
		room.player.set_calm({})
		room.player.buf = pressed

func _star_off() -> void:
	offered = false
	if is_instance_valid(star):
		star.queue_free()
	star = null
	if room != null:
		room.withdraw("bt_star")

# ---------------------------------------------------------------- every tick of the fight
func tick() -> void:
	t += 1
	idle += 1
	shout -= 1
	if not now.is_empty() and t - int(now.at) >= TOGETHER:
		_judge()
	if hers > 0:
		hers -= 1
		if hers == 0:
			_sign()
	if idle > int(_n("idle_from", 300.0)) and idle % int(_n("idle_every", 15.0)) == 0 and points > _n("idle_floor", 20.0):
		points -= 1.0
	var p: Player = room.player
	if p.hp > 0 and p.hp < p.max_hp * _n("ovation_at", 0.25):
		air("low")
		if not ovation:
			ovation = true
			warm(_n("ovation_to", 80.0))
			_stand_up(180)
			Audio.sfx("crowd_cheer")
	if not halved and tent.state == "guest" and tent.guests.any(func(g): return is_instance_valid(g.b) and g.b.hp < g.b.max_hp * 0.5):
		halved = true
		air("half")
	if tent.no == 1 and t == 1060:
		tent.hint_once("bt_hint_1")
	_warn()
	_star()

## A warm house is a pair of eyes in the back of his head.
func _warn() -> void:
	if points < _n("warm_from", 40.0) or shout > 0:
		return
	var p: Player = room.player
	for a in room.actors:
		if not a is Enemy or a.dead or a.team != Actor.TEAM_ENEMY or a.state != "attack" or a.atk_t > 2 or int(a.atk.get("startup", 0)) < int(tent.num("behind", "startup", 14.0)):
			continue
		var dx: float = a.position.x - p.position.x
		if absf(dx) <= tent.num("behind", "near", 90.0) and signf(dx) == -float(p.facing) and absf(a.position.y - p.position.y) < 40.0:
			shout = int(tent.num("behind", "every", 300.0))
			told.append(["behind", a.position.x])
			_house_says(0, int(signf(dx)))
			return

func _house_word(i: int) -> String:
	return str(Content.bubbles.bt_house[i][1])

func _house_says(i: int, side: int) -> void:
	room.call_from(TIERS[side], _house_word(i), 1.0)

func _once(what: String) -> bool:
	if first.has(what):
		return false
	first[what] = true
	return true

# ---------------------------------------------------------------- every moment of the evening, fight or not
func _physics_process(_d: float) -> void:
	if room == null or tent.show != self:
		return
	var out: bool = room.room_id != "bw_bigtop"          # a scene after the evening goes out on the pier: no meter there, and no house to be heard
	for a in [murmur, claps]:
		if a != null and a.stream_paused != out:
			a.stream_paused = out
	if tent.state in ["", "curtain"] or After.paying or murmur == null or out:      # null: he left while the curtain was still black
		_dark_screen()
		return
	if get_tree().paused:
		return
	if tent.state != was:
		_turned(was, tent.state)
		was = tent.state
	_bulbs()
	_crowd()
	_talk()

func _turned(from: String, to: String) -> void:
	if to in ["bout", "guest"]:
		star_free = true
		bells += 1
		if bells == 1:
			air("open")
	else:
		_pose_over()
		_star_off()
	if from == "bout" and to != "over":
		_judge()
	if to == "over" and room.player.hp <= 0:
		say("bt_lost_air", "8" if tent.no == 8 else str(1 + int(tent.tries) % 3))

func _bulbs() -> void:
	falling = maxf(falling - (_n("full", 100.0) - _n("after")) / 60.0, 0.0)
	var want := maxf(points, falling) / 10.0
	if want != lit:
		tent.world.hud.set_bulbs(want, 10, -1, falling > points)
		lit = want
	if not tent.world.hud.trick_sign.visible:
		_sign()

func _sign(shake: bool = false) -> void:
	if tent.world == null or tent.state == "":
		return
	var two: Array = sign if hers <= 0 else [sign[1], "TESS"]
	tent.world.hud.set_sign(two[0], two[1], shake, int(stars.get("bravo", 0)))

func _dark_screen() -> void:
	if tent.world != null and is_instance_valid(tent.world) and tent.world.hud != null and tent.world.hud.trick_sign.visible:
		tent.world.hud.set_bulbs(0, 0)
		tent.world.hud.no_sign()
	lit = -1.0

func _stand_up(ticks: int) -> void:
	stand = maxi(stand, ticks)

## The tiers: they sit, they clap in time, they stamp until the sawdust jumps off the curb, they are on their feet.
func _crowd() -> void:
	stand -= 1
	var warm_now := points >= _n("warm_from", 40.0)
	var stamp := points >= 80.0
	var want := "up" if stand > 0 else ("stamp" if stamp else ("clap" if warm_now else "sit"))
	if want != act:
		act = want
		var life = room.vis.life if room.vis != null else null
		for id in ["crowd_w", "crowd_e", "front_heads"]:
			if life != null and life.play(id, "clap" if want == "stamp" else want):
				for r in life.reels:
					if r.name == id and r.acts[r.act].size() > 2:
						r.fps = float(r.acts[r.act][2]) * (1.6 if want == "stamp" else 1.0)
	murmur.volume_db = move_toward(murmur.volume_db, -16.0 if want == "sit" else -24.0, 0.4)
	claps.volume_db = move_toward(claps.volume_db, {"sit": -60.0, "clap": -15.0}.get(want, -9.0), 1.2)
	claps.pitch_scale = move_toward(claps.pitch_scale, 1.18 if stamp else 1.0, 0.01)
	if want == "stamp" and tent.fighting():
		beat += 1
		if beat % 30 == 0:
			Audio.sfx("ball_thud", -14.0)
			for y in [214.0, 350.0]:
				room.spawn_fx("dust", Vector2(randf_range(360.0, 920.0), y), 0.0)

# ---------------------------------------------------------------- Tess at the microphone
func air(trigger: String) -> void:
	super.air(trigger)
	if said.has(trigger):
		return
	var rank := int(RANK.get(trigger, 8 if trigger.begins_with("round_") else 7))
	if not waiting.is_empty() and int(waiting.rank) >= rank:
		return
	var line := _line(trigger)
	if not line.is_empty():
		waiting = {"id": trigger, "line": line, "rank": rank, "age": 0}

## Her own line the first time an evening is played, afterwards that or one of the pool. Harold has only his own.
func _line(trigger: String) -> Array:
	var mine: Array = tent.own().air.get("bt_e%d" % tent.no, {}).get(trigger, [])
	var pool: Array = tent.own().air_pool.get(trigger, []) if tent.no != 8 else []
	if pool.is_empty() or (not mine.is_empty() and (not repeat or randf() < 0.5)):
		return mine
	return pool.pick_random()

func _talk() -> void:
	gap -= 1
	talking -= 1
	if talking == 0:
		_desk("listen")
		if is_instance_valid(red):
			red.visible = false
	if waiting.is_empty():
		return
	waiting.age += 1
	if int(waiting.age) > STALE and int(waiting.rank) < 8:
		waiting = {}
		return
	# the last word of the evening does not wait until the sheet is up
	if (gap > 0 and not (waiting.id == "win" and talking <= 0)) or room.cutscene or tent.world.dialogue_active():
		return
	said[waiting.id] = true
	if str(waiting.id).begins_with("round_"):        # the open ring is long: with every fifth round she may say it all again
		said = {waiting.id: true}
	var l: Array = waiting.line
	waiting = {}
	_speak(l)

func say(table: String, id: String) -> void:
	super.say(table, id)
	var l: Array = tent.own().air.get(table, {}).get(id, [])
	if not l.is_empty():
		waiting = {}
		_speak(l)

func _speak(l: Array) -> void:
	var text := Story.format_text(str(l[2]))
	var secs: float = tent.num("air", "secs", 1.4) + tent.num("air", "per_letter", 0.045) * text.length()
	room.call_from(_v("desk"), text, secs)
	told.append(["said", text])
	gap = int(tent.num("air", "gap", 360.0))
	talking = int(secs * 60.0)
	if is_instance_valid(red):
		red.visible = true
	if str(l[0]) == "tess":
		_desk("laugh" if str(l[1]) == "happy" else "talk")

func _desk(what: String) -> void:
	if room.vis != null and room.vis.life != null:
		if what == "laugh":
			room.vis.life.play("an_tess", "laugh", "talk")
		else:
			room.vis.life.play("an_tess", what)

# ---------------------------------------------------------------- the house goes home
func leave() -> void:
	_go()

func _exit_tree() -> void:
	_go()

func _go() -> void:
	if is_instance_valid(red):
		red.queue_free()
	red = null
	waiting = {}
	if room == null:
		return
	_pose_over()
	_star_off()
	_sweep()
	if _hears == room:
		room.trick.disconnect(_on_trick)
		room.nico_hit.disconnect(_on_hit)
	_hears = null
	if tent.show == self or tent.show == null:       # the next evening has its own house already
		_dark_screen()
		if room.vis != null and room.vis.life != null:
			for id in ["crowd_w", "crowd_e", "front_heads"]:
				room.vis.life.play(id, "sit")
			_desk("listen")

## Something out of the front row: a gold ring where it will land, from the first tick. It hits nobody. Pies and mallet are picked up like
## any weapon, a hat with coins and peanuts by walking over them; what nobody wants blinks and is swept up.
class Gift extends Node2D:
	var show: Node
	var kind := "peanuts"
	var fly := 40
	var lie := 720
	var blink := 180
	var t := 0
	var pick: Pickup
	var taken := false
	var _ring: CombatMarks.Zone

	func _ready() -> void:
		_ring = CombatMarks.Zone.new()
		_ring.look(CombatMarks.USE_COL, 13.0, 5.5, 0.6)
		_ring.z_index = -14
		add_child(_ring)

	func tick() -> void:
		t += 1
		if t == fly + 1:
			Audio.sfx("land", -8.0)
			if kind in ["pies", "mallet"]:
				pick = show.room.spawn_weapon_pickup("cream_pie" if kind == "pies" else "mallet", position, int(show.tent.num("gift", "mallet", 8.0)) if kind == "mallet" else 1, 0.0)
		if t > fly:
			if pick != null and not is_instance_valid(pick):
				taken = true
				gone()
				return
			var on: bool = t < fly + lie - blink or (t / 6) % 2 == 0
			visible = on
			if pick != null:
				pick.visible = on
			else:
				_touch()
			if t >= fly + lie:
				gone()
				return
		queue_redraw()

	func _touch() -> void:
		var p: Player = show.room.player
		if taken or p.dead or p.hp <= 0 or p.is_airborne() or absf(p.position.x - position.x) > 15.0 or absf(p.position.y - position.y) > 10.0:
			return
		taken = true
		if kind == "coins":
			var n := int(show.tent.num("gift", "coins", 10.0)) + GameState.level
			GameState.add_cash(n)
			Audio.sfx("cash", -3.0)
			show.room.float_text(position + Vector2(0, -20), "+$%d" % n, Color(0.48, 0.94, 0.29))
		else:
			var h := GameState.heal(int(p.max_hp * show.tent.num("gift", "peanuts", 0.2)))
			p.hp = GameState.hp
			Audio.sfx("eat")
			show.room.float_text(position + Vector2(0, -20), "+%d HP" % h if h > 0 else "FULL", Color(1, 0.6, 0.6))
		gone()

	func gone() -> void:
		if is_instance_valid(pick) and not pick.collected:
			show.room.remove_pickup(pick)
		pick = null
		show.gifts.erase(self)
		if show.room != null:
			show.room.remove_thing(self)

	func _draw() -> void:
		if pick != null:
			return
		var u := clampf(float(t) / maxf(fly, 1.0), 0.0, 1.0)
		var from := Vector2(20.0 if position.x < 640.0 else -20.0, 362.0 - position.y)
		var at := from.lerp(Vector2.ZERO, u) - Vector2(0, 260.0 * u * (1.0 - u))
		if kind in ["pies", "mallet"]:
			var w := SpriteLib.weapon_info("cream_pie" if kind == "pies" else "mallet")
			var s: Vector2 = w.texture.get_size() * float(w.scale)
			draw_texture_rect(w.texture, Rect2(at - Vector2(s.x * 0.5, s.y), s), false)
		elif not SpriteLib.draw_thing(self, "coin_hat" if kind == "coins" else "peanuts", 0, at):
			if kind == "coins":
				draw_rect(Rect2(at + Vector2(-10, -3), Vector2(20, 3)), Color("3a2a24"))
				draw_rect(Rect2(at + Vector2(-6, -12), Vector2(12, 9)), Color("5a4034"))
				draw_circle(at + Vector2(0, -12), 3.0, Color("f2c84a"))
			else:
				draw_rect(Rect2(at + Vector2(-6, -16), Vector2(12, 16)), Color("d8433a"))
				draw_rect(Rect2(at + Vector2(-2, -16), Vector2(4, 16)), Color("f6ead0"))
				draw_circle(at + Vector2(0, -16), 4.0, Color("d9a45a"))

## Cream in a face: hits, spreads, slides, drops.
class Splash extends Node2D:
	var who: Actor
	var life := 75
	var t := 0

	func tick() -> void:
		t += 1
		if t > life or not is_instance_valid(who) or who.dead or not who.is_inside_tree():
			who = null
			queue_free()
			return
		position = who.position + Vector2(0, 0.6)
		queue_redraw()

	func _draw() -> void:
		if not is_instance_valid(who):
			return
		var f := 0 if t < 5 else (1 if t < 24 else (2 if t < 54 else 3))
		var at := Vector2(who.facing * 4.0, -who.z - who.cur_height() * 0.86)
		if not SpriteLib.draw_thing(self, "pie_splash", f, at):
			draw_circle(at + Vector2(0, f * 1.5), 7.0 - f, Color("fff6e0"), true, -1.0, true)
			draw_circle(at + Vector2(3, 3 + f * 2.0), 3.5, Color("f3e2bd"), true, -1.0, true)
