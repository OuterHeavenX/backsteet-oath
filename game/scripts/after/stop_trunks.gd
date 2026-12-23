extends LineKit
## LEFT LUGGAGE: the luggage office has lost its floor. Three lanes; one lights up, and a trunk rolls through it from the west, from the
## third section on in two lanes at once. A blow just before it arrives bursts it: money, now and then a hat. Two clerks stand at the
## end and throw hatboxes, and whoever is hit wears what was in it, friend or foe. After the last trunk they give up. After Opening Day it is
## no different: the luggage does not know that he works here.

const LANES := [[218, 258], [258, 300], [300, 344]]
const PICS := ["trunk_a", "trunk_b", "trunk_c"]

var rolling: Array = []              # {strip, trunk, lane}
var sent := 0
var burst := 0
var _next := 50
var _last: Array = []
var _boxes: Dictionary = {}          # hatboxes in the air that nobody's side owns
var _hit_by := Callable()

func setup() -> void:
	said[str(words("trunks", "end"))] = true
	for i in 2:
		var e := put("insp_thrower", at(70, [250, 312][i]), {"hold": true})
		e.facing = 1
		e.set_meta("clerk", true)
		_wears(e)
	thing("trunk_cart", at(36, 232), {"size": Vector2(60, 44)})
	_hit_by = func(_who, res, _floored, blow):
		if str(blow.get("weapon", "")) == "hatbox" and not res in ["miss", "perfect"]:
			dress_up(nico)
	room.nico_hit.connect(_hit_by)

func play() -> Dictionary:
	if not await until(func(): return sent >= int(n("count", 14.0)) and rolling.is_empty()):
		return {}
	var rest := standing()
	if rest.is_empty():
		return {"coins": 2} if await ending() else {}
	for e in rest:
		var f := stand_in(e)
		if not f.get_meta("down"):
			f.facing = 1 if nico.position.x > f.position.x else -1
			pose(f, "cap_off")
	room.call_out(figures[-1], str(words("trunks", "end")), 2.0)
	if not await wait(70):
		return {}
	for f in figures:
		pose(f, "salute")
	return {"coins": 2} if await wait(24) else {}

func tick() -> void:
	super()
	_next -= 1
	if _next <= 0 and sent < int(n("count", 14.0)):
		_next = int(n("every", 110.0))
		_send()
	if t == 90:
		notice()
		if not standing().is_empty():
			shout(standing()[0])
	for row in rolling.duplicate():
		_roll(row)
	_hatboxes()

# ---------------------------------------------------------------- the trunks
## The next lane is often the one he stands in, and never twice the same two: one is always free.
func _send() -> void:
	var his := 0 if nico.position.y < 258.0 else 1 if nico.position.y < 300.0 else 2
	var lanes: Array = [0, 1, 2]
	lanes.shuffle()
	if randf() < 0.6 or sent == 0:
		lanes.erase(his)
		lanes.push_front(his)
	lanes = lanes.slice(0, 2 if sec >= 3 and sent < int(n("count", 14.0)) - 1 else 1)
	lanes.sort()
	if lanes.size() > 1 and lanes == _last:
		lanes = [[0, 1], [1, 2], [0, 2]].filter(func(l): return l != _last).pick_random()
	_last = lanes
	for i in lanes:
		sent += 1
		var y: Array = LANES[i]
		var h := LaneHazard.strip(room, Rect2(ox + 84.0, y[0] + 2.0, LENGTH - 84.0, y[1] - y[0] - 4.0), {"warn": int(n("warn", 70.0)), "front": n("front", 230.0),
			"share": n("share", 0.08), "jump": 12.0, "arrow": Vector2(1, 0), "lock": 14})
		rolling.append({"strip": h, "trunk": null, "lane": i, "pic": PICS.pick_random()})
	Audio.sfx("wood_knock", -4.0)

func _roll(row: Dictionary) -> void:
	var h = row.strip
	if not is_instance_valid(h) or h.over_now:
		_end_of_the_line(row)
		return
	if h.t <= h.warn:
		return
	var b: AfterThing = row.trunk
	if b == null:
		b = thing(row.pic, Vector2(h.front_x(), h.position.y + 6.0), {"size": Vector2(26, 22), "deep": 16.0, "hit": func(who): _strike(row, who)})
		row.trunk = b
		Audio.sfx("barrel_roll", -5.0)
	b.position.x = clampf(h.front_x() + 9.0, ox + 90.0, ox + LENGTH)
	b.rotation = sin(h.t * 0.35) * 0.09
	b.lift = absf(sin(h.t * 0.35)) * 3.0
	# a blow that was a little early counts as well, as long as it was meant for this trunk
	var p := nico
	var d: float = p.position.x - b.position.x
	if absf(p.position.y - h.position.y) < h.half.y + 4.0 and d * -p.facing > 0.0 and absf(d) < 50.0 and p.state == "attack" and p.tickc - maxi(int(p.last_press.punch), int(p.last_press.kick)) < 12:
		_strike(row, p)

## It has met the end of its lane: the iron rib, or the wall of the pump house.
func _end_of_the_line(row: Dictionary) -> void:
	rolling.erase(row)
	if row.trunk != null and is_instance_valid(row.trunk):
		_things.erase(row.trunk)
		var b: AfterThing = row.trunk
		Audio.sfx("metal_clang", -12.0)
		b.broken = true
		var tw := b.create_tween()
		tw.tween_property(b, "modulate:a", 0.0, 0.35)
		tw.tween_callback(b.gone)

func _strike(row: Dictionary, who) -> void:
	if not row in rolling or not who is Player:
		return
	rolling.erase(row)
	burst += 1
	row.strip.cancel()
	var b: AfterThing = row.trunk
	var where := b.position
	_things.erase(b)
	b.gone()
	Audio.sfx("crate_break")
	room.spawn_debris("debris_wood", where + Vector2(0, -12))
	room.do_hitstop(5)
	room.shake(3)
	room.impulse(Vector2(-1, 0), 1.4)
	room.spawn_cash(int(n("cash", 4.0)), where)
	if burst % int(n("hat_every", 6.0)) == 2:        # the first one soon, then every sixth
		dress_up(nico)
	else:
		LooseHat.fly(room, HATS.pick_random(), where, 20.0, Vector2(randf_range(-70, 70), randf_range(-12, 12)), 190.0, 240)

# ---------------------------------------------------------------- the hats
## A hatbox belongs to nobody once it is in the air: it opens on the first head it meets.
func _hatboxes() -> void:
	for p in room.projectiles:
		if p.weapon_id == "hatbox" and p.team == Actor.TEAM_ENEMY and not _boxes.has(p.get_instance_id()):
			_boxes[p.get_instance_id()] = true
			p.team = -1
			if p.owner_actor != null and is_instance_valid(p.owner_actor):
				p.hit[p.owner_actor.get_instance_id()] = true

func _wears(e: Enemy) -> void:
	e.damaged.connect(func(_a, _dmg):
		var by = e.last_attacker
		if is_instance_valid(by) and by is Enemy and by != e and by.enemy_id == "insp_thrower":
			dress_up(e)
			later(26, by, str(words("trunks", "suits"))))

func dress_up(who: Actor) -> void:
	var hats := HATS.filter(func(h): return h != who.hat)
	line.wear(who, hats.pick_random())
	Audio.sfx("cloth", -4.0)
	var box := thing("hatbox_open", who.position + Vector2(-who.facing * 16.0, 2.0), {"size": Vector2(24, 18)})
	box.fps = 6.0
	var tw := box.create_tween()
	tw.tween_interval(0.32)
	tw.tween_callback(func(): box.fps = 0.0; box.frame = 2)
	tw.tween_interval(1.4)
	tw.tween_property(box, "modulate:a", 0.0, 0.3)
	tw.tween_callback(box.gone)
	if who == nico:
		room.float_text(who.position + Vector2(0, -74), short("sx_hat"), UIKit.MUSTARD)

func clear() -> void:
	if room.nico_hit.is_connected(_hit_by):
		room.nico_hit.disconnect(_hit_by)
	for row in rolling:
		if is_instance_valid(row.strip):
			row.strip.cancel()
	rolling.clear()
	super()
