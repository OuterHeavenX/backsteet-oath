class_name LineManners
extends RefCounted
## How the staff of Line 4 are kind while they fight (docs/after_hours/3_line.md 7.3). It comes with the watch (core/punctual.gd), in every
## stop and on every platform; a stop has nothing to do for it.
##
##   Nico lies on the floor        the nearest take their caps off until he is up
##   he is nearly beaten           once in a stop: "Sit down a minute. It's allowed.", and for 150 ticks nobody begins anything
##   somebody is dizzy             the barrier man stands before him with his barrier
##   a colleague is beaten         the next one lays a cap over his face; a ticket inspector sits up against the wall and says thank you
##   something lies about          whoever has time picks it up and puts it in his pocket
##   a hatbox has hit somebody     he wears what was in it, friend or foe
##   the porter                    his two trunks take the blows from behind, until they burst
##
##   watch.manners.pose(e, "watch", 60)          he stops and does that for so long, unless a blow comes; also with a place to walk to
##   LineManners.Rest.put(room, e, "sit_wall")    a beaten man does not vanish: he walks to the wall and sits there while one can see him

const HATS := ["bowler", "bonnet", "fez", "rain", "tophat", "boater", "nightcap", "lampshade"]
const FRAME := 60.0                  # what a porter's two trunks can take
const FREE := "insp_heavy_free"        # the porter without his luggage: tools/art2/chars/wear_line.py porter_free()
const LOW := 0.2

var room: Node
var busy: Dictionary = {}            # man -> [ticks, pose, what happens then]
var scraps: Array = []
var _known: Dictionary = {}          # instance id -> what his trunks can still take
var _kept: Dictionary = {}           # a beaten man who still lies there -> ticks
var _caps := false
var _low := false                    # that has been said in this stop
var _greeted := false
var _idle := 0
var _guarding: Dictionary = {}       # barrier man -> whom he stands before
var _said: Dictionary = {}

func begin(r: Node) -> void:
	room = r
	busy = {}
	scraps = []
	_known = {}
	_kept = {}
	_caps = false
	_low = false
	_greeted = false
	_idle = 200
	_guarding = {}
	room.trick.connect(_on_trick)
	room.nico_hit.connect(_on_nico_hit)

func end() -> void:
	if room == null or not is_instance_valid(room):
		return
	for e in busy.keys():
		_free(e)
	busy = {}
	for s in scraps:
		if is_instance_valid(s):
			room.remove_thing(s)
	scraps = []
	if room.trick.is_connected(_on_trick):
		room.trick.disconnect(_on_trick)
		room.nico_hit.disconnect(_on_nico_hit)
	var sitting: Array = Rest.here(room).filter(func(x): return x.there and room.on_screen(x.e, -20.0))
	if not sitting.is_empty() and randf() < 0.6:
		_from(sitting[0].e, words("cleared"))
	room = null

func tick(watch: Punctual, men: Array) -> void:
	for e in men:
		if not _known.has(e.get_instance_id()):
			_meet(e)
	_hold_poses()
	_keep_lying()
	_hatboxes(men)
	_fallen(watch, men)
	_nearly_beaten(watch, men)
	_dizzy(watch, men)
	if not watch.rest and watch.quiet == 0:
		_litter(watch, men)

# ---------------------------------------------------------------- words
func words(key: String, i: int = -1) -> String:
	var all: Array = Content.after.get("line", {}).get("says_more", {}).get(key, [])
	if all.is_empty():
		return ""
	if i < 0:                                # never the one he has just heard
		i = (int(_said.get(key, randi() % all.size())) + 1 + randi() % maxi(1, all.size() - 1)) % all.size()
	_said[key] = i % all.size()
	return str(all[i % all.size()])

func speak(e: Enemy, key: String, i: int = -1) -> void:
	if is_instance_valid(e) and room != null:
		room.call_out(e, words(key, i), 1.7)

func _from(e: Enemy, text: String) -> void:
	if text != "":
		room.call_from(e.position + Vector2(0, -34), text, 1.9)

## After Opening Day they practice on their new colleague: these are the first words of every fight with them. True = said.
func first_words(watch: Punctual) -> bool:
	var line: Node = After.parts.get("line")
	if _greeted or line == null or not line.day() or watch.keeper == null:
		return false
	greeted(watch.keeper)
	return true

func greeted(by: Enemy) -> void:
	_greeted = true
	var line: Node = After.parts.get("line")
	room.call_out(by, str(line.own().get("stops", {}).get("drill", {}).get("say", "")), 2.4)

func no_time(watch: Punctual) -> void:
	var near := _free_ones(watch, watch.staff())
	if near.is_empty():
		return
	speak(near[0], "no_time", 0 if watch.minutes < 2 else -1)
	for e in near.slice(0, 2):
		pose(e, "watch", 70)

## The next one has it, and the two nearest cannot agree about what it says.
func argue(watch: Punctual, men: Array) -> void:
	var by := men.filter(func(e): return e != watch.keeper and watch.ready(e) and e.position.distance_to(watch.keeper.position) < 260.0)
	var all: Array = Content.after.get("line", {}).get("says_more", {}).get("argue", [])
	if by.is_empty() or all.is_empty():
		return
	by.sort_custom(func(a, b): return a.position.distance_squared_to(watch.keeper.position) < b.position.distance_squared_to(watch.keeper.position))
	var pair: Array = all[randi() % all.size()]
	var a: Enemy = watch.keeper
	var b: Enemy = by[0]
	pose(a, "watch", 80)
	pose(b, "watch", 90)
	room.call_out(a, str(pair[0]), 1.5)
	var r := room
	r.get_tree().create_timer(1.0, false, true).timeout.connect(func():
		if is_instance_valid(r) and is_instance_valid(b) and not b.dead:
			r.call_out(b, str(pair[1]), 1.6))

# ---------------------------------------------------------------- poses
## Somebody or something solid stands between a guardian and Nico, in the same lane: he walks round it, or he would stand behind it for
## ever. True = he is on his way, and thinks of nothing else (for DETOUR ticks at most, then he walks as everybody does for a while).
const DETOUR := 240

static func round_it(b: Enemy, p: Player) -> bool:
	var was: Vector2 = b.get_meta("detour", Vector2.ZERO)      # x: on which side of Nico he stood last, y: how long he has been on his way
	var dx := b.position.x - p.position.x
	# right above or below Nico he would change his mind with every step: there he stays with the side he came from
	var at := was.x if absf(dx) < 16.0 and was.x != 0.0 else 1.0 if dx >= 0.0 else -1.0
	var on := was.y >= 0.0 and _on_his_way(b, p, at)
	var ticks := was.y + 1.0 if on or was.y < 0.0 else 0.0
	b.set_meta("detour", Vector2(at, -DETOUR if ticks > DETOUR else ticks))
	return on

## On the tick after which he does not look for a way any more.
static func gave_up(b: Enemy) -> bool:
	return b.get_meta("detour", Vector2.ZERO).y == -DETOUR

static func _on_his_way(b: Enemy, p: Player, at: float) -> bool:
	var dx := b.position.x - p.position.x
	if absf(dx) > 150.0 or absf(b.position.y - p.position.y) > 40.0:
		return false
	if absf(dx) < 36.0 and absf(b.position.y - p.position.y) <= 8.0:
		return false                                 # they stand face to face, close enough for a blow over whatever lies there
	b.target = p
	var goal := p.position + Vector2(at * 24.0, 0)
	var way := goal
	if b._foot_at(goal).has_area():                  # it stands right beside Nico: from the other side, then
		goal.x = p.position.x - at * 24.0
		if b._foot_at(goal).has_area() or goal.x < b.room.edge_west() + 8.0 or goal.x > b.room.edge_east() - 8.0:      # or there is a wall
			return false
		way = b._around(goal)
	else:
		way = b._past(goal)
		if way == goal and (absf(dx) >= 16.0 or absf(b.position.y - p.position.y) <= 8.0):
			return false                             # the way is free (right above or below Nico he would change his mind for ever: out to one side)
	b._move_toward(way, b.ai_speed * 1.3)
	return true

func has(e: Enemy) -> bool:
	return busy.has(e)

func pose(e: Enemy, anim: String, ticks: int, at: Vector2 = Vector2.INF, then: Callable = Callable()) -> void:
	e.pending_attack = ""
	e.seek_spot = room.clamp_ground(at) if at != Vector2.INF else e.position
	busy[e] = [ticks, anim, then]

func _free(e) -> void:
	if is_instance_valid(e) and not e.dead and busy.has(e):
		e.seek_spot = Vector2.INF
		e.scripted_anim = ""
	busy.erase(e)

func _hold_poses() -> void:
	for e in busy.keys():
		if not is_instance_valid(e) or e.dead or e.seek_spot == Vector2.INF or e.hold:        # a blow, or a scene, has something else in mind
			busy.erase(e)
			continue
		var b: Array = busy[e]
		b[0] = int(b[0]) - 1
		var there: bool = e.position.distance_to(e.seek_spot) < 7.0
		e.scripted_anim = str(b[1]) if there and e.has_pose(str(b[1])) else ""
		if b[0] <= 0:
			var then: Callable = b[2]
			_free(e)
			if then.is_valid() and there:
				then.call()

## Who has nothing to do at the moment, the nearest to Nico first.
func _free_ones(watch: Punctual, men: Array) -> Array:
	var res := men.filter(func(e): return watch.ready(e) and not e.token and e.seek_spot == Vector2.INF and not busy.has(e) and not e in watch.turn and e.protect == null)
	var p: Vector2 = room.player.position
	res.sort_custom(func(a, b): return a.position.distance_squared_to(p) < b.position.distance_squared_to(p))
	return res

# ---------------------------------------------------------------- Nico lies there, Nico is nearly beaten, somebody sees stars
func _fallen(watch: Punctual, men: Array) -> void:
	var p: Player = room.player
	var down := p.dead or p.state == "knockdown" and p.lying
	if down and not _caps:
		_caps = true
		var near := _free_ones(watch, men).filter(func(e): return e.position.distance_to(p.position) < 230.0).slice(0, 3)
		for i in near.size():
			near[i]._face_target()
			pose(near[i], "cap_off", 400)
		if not near.is_empty() and randf() < 0.55:
			speak(near[0], "down", 1 if watch.minutes < 3 and not _said.has("down") else -1)
	elif not down and _caps and not watch.fallen():
		_caps = false
		for e in busy.keys():
			if str(busy[e][1]) == "cap_off":
				_free(e)

func _nearly_beaten(watch: Punctual, men: Array) -> void:
	var p: Player = room.player
	if _low or p.hp <= 0 or p.hp > p.max_hp * LOW or watch.fallen() or men.is_empty():
		return
	_low = true
	watch._let_go()
	watch.quiet = maxi(watch.quiet, 150)
	var near := _free_ones(watch, men)
	if not near.is_empty():
		speak(near[0], "low", 0)
		for e in near.slice(0, 3):
			e._face_target()
			pose(e, "stand", 140)

func _dizzy(watch: Punctual, men: Array) -> void:
	for k in _guarding.keys():
		var whom = _guarding[k]
		if not is_instance_valid(k) or not is_instance_valid(whom) or whom.dead or whom.state != "dizzy":
			if is_instance_valid(k) and k.protect == whom:
				k.protect = null
			_guarding.erase(k)
	var p: Player = room.player
	if p.state == "dizzy":
		watch.quiet = maxi(watch.quiet, 3)
	var whom: Actor = p if p.state == "dizzy" else null
	if whom == null:
		for e in men:
			if e.state == "dizzy":
				whom = e
	if whom == null or whom in _guarding.values():
		return
	for k in men:
		if k.arche_id == "blocker" and k != whom and watch.ready(k) and not _guarding.has(k) and k.position.distance_to(whom.position) < 200.0:
			_guarding[k] = whom
			if whom is Enemy:
				_free(k)
				k.protect = whom
			else:
				pose(k, "guard", 100, whom.position + Vector2(26.0 * (1 if k.position.x > whom.position.x else -1), 2))
			if not _said.has("dizzy"):
				_said["dizzy"] = 1
				room.call_out(k, "One at a time, gentlemen.", 1.7)
			return

# ---------------------------------------------------------------- a colleague has gone down
func _meet(e: Enemy) -> void:
	var its := self
	_known[e.get_instance_id()] = FRAME if e.arche_id == "heavy" else 0.0
	e.defeated.connect(func(who): if its.room != null and is_instance_valid(its.room): its._beaten(who), CONNECT_ONE_SHOT)
	if e.arche_id == "heavy":
		if SpriteLib.has_sheet(FREE):
			SpriteLib.character(FREE)                 # unpacked with his own sheet, not in the middle of a blow
		e.damaged.connect(func(who, amount): if its.room != null and is_instance_valid(its.room): its._on_porter(who, amount))

func _beaten(e: Enemy) -> void:
	if e.arche_id == "brawler" and Rest.here(room).size() < Rest.MOST:
		var line: Node = After.parts.get("line")
		Rest.put(room, e, "sit_wall", words("beaten") if randf() < 0.75 or line == null else "")
		return
	var p: Vector2 = room.player.position
	var near: Array = room.actors.filter(func(a): return a is Enemy and a != e and a.gang == "insp" and not a.dead and a.can_act() and not a.hold and not a.token \
			and a.seek_spot == Vector2.INF and a.errand.is_empty() and not a.entering and a.position.distance_to(e.position) < 150.0)
	if near.is_empty() or not _kept.is_empty() or room.boss_active:
		return
	near.sort_custom(func(a, b): return a.position.distance_squared_to(p) > b.position.distance_squared_to(p))      # whoever is not needed at the front
	var by: Enemy = near[0]
	_kept[e] = 200
	var side := 1.0 if by.position.x > e.position.x else -1.0
	pose(by, "bow", 150, e.position + Vector2(17.0 * side, -2.0), func():
		if is_instance_valid(e) and _kept.has(e):
			e.wear_hat("inspector")
			Audio.sfx("cloth", -14.0, 0.1)
			_kept[e] = 90)

func _keep_lying() -> void:
	for e in _kept.keys():
		if not is_instance_valid(e):
			_kept.erase(e)
			continue
		_kept[e] = int(_kept[e]) - 1
		if e.state == "dead":
			e.state_t = clampi(e.state_t, 2, 60)
		if _kept[e] <= 0:
			_kept.erase(e)

## The porter's frame: a blow from behind meets the trunks and does half, until they burst.
func _on_porter(e: Enemy, amount: int) -> void:
	var left := float(_known.get(e.get_instance_id(), 0.0))
	var by := e.last_attacker
	if left <= 0.0 or by == null or not is_instance_valid(by) or signf(by.position.x - e.position.x) == float(e.facing):
		return
	left -= amount / maxf(e.defense_factor(), 0.1)
	e.hp = mini(e.max_hp, e.hp + amount / 2)
	_known[e.get_instance_id()] = left
	room.spawn_debris("debris_wood", e.position + Vector2(-e.facing * 12.0, -34))
	Audio.sfx("weapon_hit_blunt", -8.0, 0.1)
	if left <= 0.0:
		if SpriteLib.has_sheet(FREE):                  # the frame is gone from his back
			e.apply_sheet(SpriteLib.character(FREE))
			e.char_id = FREE
		Audio.sfx("crate_break", -1.0)
		room.spawn_cash(6, e.position + Vector2(-e.facing * 16.0, 2))
		LooseHat.fly(room, HATS[randi() % HATS.size()], e.position, 40.0, Vector2(-e.facing * 90.0, 8.0))
		e.ai_speed *= 1.33
		e.walk_speed = e.ai_speed
		room.call_out(e, "That's one piece of luggage too many.", 1.6)

# ---------------------------------------------------------------- hats and litter
func _wear(who: Actor) -> void:
	var line: Node = After.parts.get("line")
	var hat: String = HATS[randi() % HATS.size()]
	if hat == who.hat:
		hat = HATS[(HATS.find(hat) + 1) % HATS.size()]
	if line != null:
		line.wear(who, hat)

## A box that hits a colleague on its way does him no harm. It suits him.
func _hatboxes(men: Array) -> void:
	for pr in room.projectiles.duplicate():
		if pr.weapon_id != "hatbox" or pr.team != Actor.TEAM_ENEMY or pr.done:
			continue
		for e in men:
			if e == pr.owner_actor or e.lying or absf(e.position.x - pr.position.x) > 10.0 or absf(e.position.y - pr.position.y) > 6.0 or pr.z > e.z + e.height:
				continue
			_wear(e)
			if is_instance_valid(pr.owner_actor):
				room.call_out(pr.owner_actor, Act4Part.short("sx_hat"), 1.6)
			pr._break()
			break

func _on_nico_hit(attacker: Actor, result: String, _floored: bool, blow: Dictionary) -> void:
	if result in ["miss", "block", "perfect"] or room == null:
		return
	if str(blow.get("weapon", "")) == "hatbox":
		_wear(room.player)
		if attacker != null and is_instance_valid(attacker) and randf() < 0.7:
			room.call_out(attacker, Act4Part.short("sx_hat"), 1.6)
	elif attacker is Enemy and is_instance_valid(attacker) and attacker.atk_id == "insp_punch":      # "Please keep your receipt."
		_drop_scrap(room.player.position + Vector2(randf_range(-30, 30), 6))

func _on_trick(what: String, target: Node, result: String, _floored: bool) -> void:
	if what != "thrown" or result == "miss" or not target is Enemy or room == null:
		return
	for pr in room.projectiles:
		if pr.weapon_id == "hatbox" and pr.hit.has(target.get_instance_id()):
			_wear(target)

func _drop_scrap(at: Vector2) -> void:
	scraps = scraps.filter(func(s): return is_instance_valid(s) and not s.is_queued_for_deletion())
	if scraps.size() < 3:
		var s := Scrap.new()
		s.position = room.clamp_ground(at)
		room.add_thing(s)
		scraps.append(s)

## Seventeen years without a passenger, and the platform is clean.
func _litter(watch: Punctual, men: Array) -> void:
	_idle -= 1
	if _idle > 0 or men.size() < 2:
		return
	_idle = 150
	scraps = scraps.filter(func(s): return is_instance_valid(s) and not s.is_queued_for_deletion())
	var free := _free_ones(watch, men).filter(func(e): return room.on_screen(e, -20.0))
	if free.size() < 2 or watch.t > 120 or watch.open:
		return
	var by: Enemy = free[-1]                 # the one who is furthest from it all
	if scraps.is_empty():
		_drop_scrap(by.position + Vector2(-by.facing * 34.0, 4))
	var s: Node2D = scraps[0]
	if s.position.distance_to(by.position) > 150.0 or s.position.distance_to(room.player.position) < 60.0:
		pose(by, "cap_fix", 60)
		return
	_idle = 420
	var side := 1.0 if by.position.x > s.position.x else -1.0
	var its := self
	pose(by, "bow", 110, s.position + Vector2(12.0 * side, 0), func():
		if is_instance_valid(s) and its.room != null:
			its.scraps.erase(s)
			its.room.remove_thing(s)
			if is_instance_valid(by) and not by.dead and by.can_act():
				its.pose(by, "cap_fix", 40))

## A scrap of paper on the floor.
class Scrap extends Node2D:
	var n := randi() % 6

	func tick() -> void:
		pass

	func _ready() -> void:
		z_index = -4

	func _draw() -> void:
		if not SpriteLib.draw_thing(self, "paper_scrap", n, Vector2(0, 27)):
			draw_rect(Rect2(-4, -3, 8, 5), Color("efe6d2"))

## Somebody who has been beaten and does not vanish: he gets up, goes to the wall and sits down there. He counts as beaten all the same.
class Rest extends Node:
	const MOST := 3
	const GROUP := "sx_resting"
	var room: Node
	var e: Enemy
	var anim := "sit_wall"
	var text := ""
	var spot := Vector2.ZERO
	var there := false
	var stays := false                   # until somebody takes him away, seen or not (a guardian)
	var t := 0
	var _unseen := 0

	static func here(r: Node) -> Array:
		if not is_instance_valid(r) or not r.is_inside_tree():        # he has left for the title, and somebody was just looking for a place to sit
			return []
		return r.get_tree().get_nodes_in_group(GROUP).filter(func(x): return x.room == r and is_instance_valid(x.e) and not x.is_queued_for_deletion())

	## `at` = where he sits down; INF = the wall behind him, where there is room.
	static func put(r: Node, who: Enemy, pose: String, say: String = "", at: Vector2 = Vector2.INF) -> Rest:
		var x := Rest.new()
		x.room = r
		x.e = who
		x.anim = pose
		x.text = say
		x.spot = at if at != Vector2.INF else x._wall()
		x.add_to_group(GROUP)
		r.add_child(x)
		return x

	func _wall() -> Vector2:
		var y: float = room.walk_top + 3.0
		for d in [0, 26, -26, 52, -52, 78, -78, 104]:
			var x := clampf(e.position.x + d, room.edge_west() + 16.0, room.edge_east() - 16.0)
			if not room.point_blocked(Vector2(x, y), 12.0) and not here(room).any(func(o): return absf(o.spot.x - x) < 30.0):
				return Vector2(x, y)
		return Vector2(e.position.x, y)

	## He sits at once: a scene wants to begin.
	func arrive() -> void:
		t = maxi(t, 73)
		e.position = spot
		_sit()

	func _sit() -> void:
		there = true
		e.position = spot
		e.scripted_anim = anim if e.has_pose(anim) else "sit"
		if text != "":
			room.call_from(spot + Vector2(0, -36), text, 2.2)
			text = ""

	func _physics_process(_d: float) -> void:
		if not is_instance_valid(e) or e.is_queued_for_deletion() or not room.actors.has(e):
			queue_free()
			return
		if room.world != null and room.world.is_sim_paused() or e.state != "dead":
			return
		t += 1
		e.state_t = clampi(e.state_t, 2, 60)
		if t < 54:
			return
		if t < 72:
			e.scripted_anim = "one_knee"
			return
		var way := spot - e.position
		if not there and way.length() > 1.5 and t < 420:
			e.scripted_anim = "walk"
			e.position += way.limit_length(56.0 / 60.0)
			if absf(way.x) > 2.0:
				e.facing = 1 if way.x > 0.0 else -1
			return
		if not there:
			_sit()
		_unseen = 0 if stays or room.on_screen(e, 40.0) else _unseen + 1
		if _unseen > 20:
			room.remove_actor(e)
			queue_free()

## A platform on which nobody fights: people at work. A row is {sprite, at, face, pose, hear, greet, with}: `hear` is what is said when Nico
## comes near, [[number of the row, words], ..], one after the other; `greet` the pose with which this one looks up from the work;
## `thing` = [picture, options] instead of a person.
class Crowd extends Node:
	const NEAR := 74.0
	var room: Node
	var rows: Array = []
	var who: Array = []                  # NPC or AfterThing, one for each row
	var _saying: Array = []              # [ticks until then, number, words]
	var _met: Dictionary = {}
	var _back: Dictionary = {}           # number -> ticks until it goes on with the work

	static func put(r: Node, list: Array) -> Crowd:
		var c := Crowd.new()
		c.room = r
		c.rows = list
		for i in list.size():
			var row: Dictionary = list[i]
			var at: Vector2 = row.at
			if row.has("thing"):
				c.who.append(AfterThing.put(r, str(row.thing[0]), at, row.thing[1]))
				continue
			var n: NPC = r.spawn_npc("insp_at_work_%d" % i, str(row.sprite), at, {"talk": false, "facing": int(row.get("face", 1))})
			n.scripted_anim = str(row.pose) if n.has_pose(str(row.pose)) else "stand"
			c.who.append(n)
		r.add_thing(c)
		return c

	func tick() -> void:
		var p: Vector2 = room.player.position
		for i in rows.size():
			if _met.has(i) or not is_instance_valid(who[i]) or absf(who[i].position.x - p.x) > NEAR:
				continue
			_met[i] = true
			if who[i] is NPC and rows[i].has("greet"):
				who[i].facing = 1 if p.x > who[i].position.x else -1
				who[i].scripted_anim = str(rows[i].greet)
				_back[i] = 110
			var wait := 10
			for h in rows[i].get("hear", []):
				_saying.append([wait, int(h[0]), str(h[1])])
				wait += 40 + int(Act4Part.reading(str(h[1])) * 34.0)
		for s in _saying.duplicate():
			s[0] -= 1
			if s[0] <= 0:
				_saying.erase(s)
				var by = who[s[1]]
				if is_instance_valid(by):
					room.call_from(by.position + Vector2(0, -(by.height if by is NPC else by.size.y) - 5.0), s[2], Act4Part.reading(s[2]))
		for i in _back.keys():
			_back[i] -= 1
			if _back[i] <= 0:
				_back.erase(i)
				if is_instance_valid(who[i]):
					who[i].scripted_anim = str(rows[i].pose)
					who[i].facing = int(rows[i].get("face", 1))

	## Whoever can still be seen walks off with his work; the others are gone.
	func away() -> void:
		for a in who:
			if not is_instance_valid(a):
				continue
			if a is AfterThing:
				a.gone()
			elif room.on_screen(a, 30.0):
				a.scripted_anim = ""
				a.mode = "pass"
				a.pass_dir = 1 if a.position.x > room.player.position.x else -1
				a.walk_speed = 70.0
			else:
				room.remove_npc(a)
		if is_instance_valid(room):
			room.remove_thing(self)
