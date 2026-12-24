extends LaneKind
## THE LIGHTS ARE OUT: three breakers hang somewhere along a black street and hum. A blow or ACTION throws one, and its part of the street
## is there again. Two men stand at each; in the dark they see only who stands in a light: their flashlight, or right before them.
## Whoever is left walks over now and then and puts one out again. Somebody else hums there too, and knows where the next box is.
##
## Row: names = what each breaker brings back, in order; hum_at, hums = who hums in the dark, where, and what he says when he is found.

const CHATS := ["Who's that?|Me.|Which me?", "Is that your hand?|No.|...Is it YOURS?", "I found the wall!|That's me.|You're very flat.",
	"Marco.|What?|You're supposed to say Polo.", "Did we do this?|We did this.|Why did we do this?"]
const LEVELS := [0.24, 0.52, 0.76, 1.0]      # how much of the night's light is there with so many breakers on

var boxes: Array = []                # {at, thing, name, on, glows, light, lamp}
var lit := 0
var _best := 0                       # so many have been on at once
var _full := 1.0
var _out := false                    # one went out again: the bell is gone
var _every := 0
var _alone := 0                      # ticks with nobody left and a breaker still off
var _t := 0
var _chats: Array = []
var _torches: Array = []             # [man, his light]
var _hum := {}                       # who hums: {at, found, bad}
var _hint := false                   # he has said where the next one is
var _lantern: Dictionary = {}
var _hidden: Array = []
var _due: Array = []                 # whoever wants to know who has switched that on: letters, one after the other
var _asked := 0                      # for so many boxes they have come already

func also() -> String:
	return "BF"

func dress(_r: Node) -> void:
	_full = room.vis._dark_target
	room.vis.set_darkness(LEVELS[0] * _full, 0.01)
	var candle: bool = calls.gift("candle") > 0
	if candle:
		calls.gift("candle", -1)
		later(100, nico, short("call candle"))
	_lantern = lamp(nico, n("candle") if candle else n("light"), 0.62, Vector2(0, -6))
	for p in room.props:
		if p.type == "breaker_box" and p.visible:
			p.visible = false
			_hidden.append(p)
	for x in _places():
		_box(float(x))
	for g in room.vis.glows:
		if not g.has("follow") and not g.has("ours"):
			var b: Dictionary = _nearest_box(float(g.x), func(_b): return true)
			b.glows.append([g, g.energy])
			g.energy = float(g.energy) * 0.05
	_strings()
	_chats = CHATS.duplicate()
	_chats.shuffle()
	for i in boxes.size():
		_guards(i, 2 + (1 if heat >= 3 else 0))
	if row.has("hum_at"):
		_hum = {"at": Vector2(float(row.hum_at[0]), float(row.hum_at[1])), "found": false, "bad": form() == "B" and randf() < 0.5}

## Three of the street's places, at least `apart` from each other.
func _places() -> Array:
	var all: Array = street().get("breakers", []).filter(func(x): return absf(float(x) - float(row.at)) > 130.0)      # not where he gets off
	if all.size() < 3:
		all = street().get("breakers", []).duplicate()
	for i in 60:
		all.shuffle()
		var res: Array = all.slice(0, 3)
		res.sort()
		if res.size() < 3 or (res[1] - res[0] >= n("apart") and res[2] - res[1] >= n("apart")):
			return res
	return all.slice(0, 3)

func _box(x: float) -> void:
	var at := Vector2(x, 224)
	var t := AfterThing.put(room, "", at, {"size": Vector2(22, 37), "deep": 46.0})
	var p := SpriteLib.prop_info("breaker_box")
	t.spr.texture = p.texture
	t.spr.scale = Vector2.ONE * float(p.scale)
	t.spr.centered = false
	t.spr.offset = -Vector2(p.anchor[0], p.anchor[1]) / float(p.scale)
	t.spr.visible = true
	var led := Led.new()
	led.position = Vector2(0, -24)
	t.add_child(led)
	var b := {"at": at, "thing": t, "on": false, "glows": [], "led": led, "lamp": lamp(at + Vector2(0, 50), 250.0, 0.0), "ring": mark(at + Vector2(0, 14), 30.0, 11.0, 0.0)}
	b.ring.visible = false
	t.on_hit = func(_who): throw(b)
	boxes.append(b)
	_offer(b)

func _offer(b: Dictionary) -> void:
	room.offer("box:%d" % int(b.at.x), short("call act dark"), short("call act dark"), b.thing, func(): throw(b), Vector2(34, 46))

## How much of the string over the street burns: as much of what his lamps give as there are breakers on.
func _strings() -> void:
	var s := Night.strings(room)
	if s != null:
		s.share(Night.share(room) * lit / 3.0 if lit < 3 else -1.0, 0.8 if lit > 0 else 0.0)

func _nearest_box(x: float, which: Callable) -> Dictionary:
	var best := {}
	for b in boxes:
		if which.call(b) and (best.is_empty() or absf(b.at.x - x) < absf(best.at.x - x)):
			best = b
	return best

## Is it light at `x`? Every breaker lights the part of the street that is nearest to it.
func bright(x: float) -> bool:
	var b := _nearest_box(x, func(_b): return true)
	return lit >= 3 or (not b.is_empty() and b.on)

# ---------------------------------------------------------------- on and off
func throw(b: Dictionary, who: Node2D = null) -> void:
	if b.on or not alive():
		return
	b.on = true
	lit += 1
	_alone = 0
	_every = int(n("every", 540.0))
	_hint = false
	room.withdraw("box:%d" % int(b.at.x))
	_show(b)
	Audio.sfx("breaker")
	room.do_hitstop(4)
	room.shake(3)
	var names: Array = row.get("names", ["", "", ""])
	if who == null:
		room.big_word(str(names[mini(lit - 1, names.size() - 1)]), b.at + Vector2(0, -74), 1.2, Color(1.0, 0.86, 0.32), 22)
	if lit > _best:
		_best = lit
		if lit < 3:
			tess("one" if lit == 1 else "two")
		else:
			Audio.sfx("windows_on", -4.0)
	if lit >= 3:
		for e in standing():
			_see(e)
	if lit > _asked and lit < 3:         # light in the street: that is seen from afar
		_asked = lit
		for i in int(n("come")) + (1 if heat >= 3 else 0):
			_due.append("BF"[i % 2])

func _come() -> void:
	if _due.is_empty() or _t % 50 != 0 or awake().filter(func(m): return not m.get_meta("blind", false)).size() >= most():
		return
	var e := send(one(_due.pop_front()), 1 if _t % 100 == 0 else -1, {"group": 5 + _asked})
	if not boxes[0].has("come%d" % _asked):
		boxes[0]["come%d" % _asked] = true
		later(50, e, short("call dark who %d" % _asked))

func _off(b: Dictionary) -> void:
	if not b.on:
		return
	b.on = false
	lit -= 1
	_out = true
	_every = int(n("every", 540.0))
	_show(b)
	_offer(b)
	Audio.sfx("breaker_off")
	tess("out")

func _show(b: Dictionary) -> void:
	b.led.on = b.on
	b.led.queue_redraw()
	b.lamp["energy"] = 0.5 if b.on else 0.0
	for g in b.glows:
		g[0]["energy"] = g[1] if b.on else g[1] * 0.05
	room.vis.set_darkness(LEVELS[lit] * _full, 0.35)
	_strings()

# ---------------------------------------------------------------- the men
func _guards(i: int, count: int) -> void:
	var ids := crew(count)
	for k in ids.size():
		var side: float = [-1.0, 1.0, 0.3][k % 3]
		var e := put(ids[k], boxes[i].at + Vector2(side * 46.0, 44.0 + 16.0 * k), {"group": i, "hold": true, "loud": k == ids.size() - 1})
		e.facing = int(signf(side))
		e.set_meta("blind", true)
		if k == 0:
			e.set_meta("way", side)
			_torches.append([e, lamp(e, 58.0, 0.5, Vector2(40, 0), Color(0.85, 0.92, 1.0))])

## He knows where Nico is now, and says so.
func _see(e: Enemy) -> void:
	if not e.get_meta("blind", false):
		return
	e.set_meta("blind", false)
	e.hold = false
	e.seek_spot = Vector2.INF

func _blind(e: Enemy) -> void:
	if not e.hold and e.seek_spot == Vector2.INF:        # somebody has hit him
		e.set_meta("blind", false)
		return
	var d := e.position.distance_to(nico.position)
	var sees := d < (210.0 if bright(e.position.x) and bright(nico.position.x) else n("sees"))
	if e.has_meta("way"):
		sees = sees or (e.position + Vector2(e.facing * 40.0, 0)).distance_to(nico.position) < 44.0
		_stroll(e)
	if sees and awake().filter(func(m): return not m.get_meta("blind", false)).size() < most():
		_see(e)

## The one with the flashlight walks up and down before his box.
func _stroll(e: Enemy) -> void:
	var b: Dictionary = boxes[int(e.get_meta("group"))]
	var t := int(e.get_meta("rest", 0)) - 1
	e.set_meta("rest", t)
	if t > 0:
		return
	var spot := Vector2(b.at.x + float(e.get_meta("way")) * 74.0, 278.0)
	if e.position.distance_to(spot) < 9.0 or t < -300:
		e.set_meta("way", -float(e.get_meta("way")))
		e.set_meta("rest", 70)
		e.hold = true
	else:
		e.hold = false
		e.seek_spot = spot

func _chat(i: int) -> void:
	var two := standing(i).filter(func(e): return e.get_meta("blind", false))
	if boxes[i].has("chat") or two.size() < 2 or absf(boxes[i].at.x - nico.position.x) > 250.0 or _chats.is_empty():
		return
	boxes[i]["chat"] = true
	var parts: PackedStringArray = str(_chats.pop_back()).split("|")
	for k in parts.size():
		later(1 + 62 * k, two[k % 2], parts[k])

## Somebody who has nothing to do goes and puts one out.
func _switch() -> void:
	_every -= 1
	if _every > 0 or lit == 0:
		return
	_every = int(n("every", 540.0))
	var free := standing().filter(func(e): return e.errand.is_empty() and not e.token and e.state in ["idle", "walk"] and e.position.distance_to(nico.position) > 90.0)
	if free.is_empty() or standing().any(func(e): return not e.errand.is_empty()):
		return
	var b := _nearest_box(free[0].position.x, func(q): return q.on)
	var e := nearest(free, b.at)
	_see(e)
	for i in 3:
		room.errand_done.erase("call:%d" % i)
	e.errand = {"kind": "call", "spots": [[b.at.x, 238.0]], "ticks": int(n("off")), "anim": "hammer", "facing": 1}
	e.set_meta("box", b)
	room.call_out(e, short("call dark bright"), 1.6)

func errand(e: Enemy, event: String, _i: int) -> void:
	if event == "done" and e.has_meta("box"):
		_off(e.get_meta("box"))
		room.call_out(e, short("call dark better"), 1.4)

func stirred() -> void:
	super.stirred()
	var e := nearest(standing().filter(func(m): return m.get_meta("blind", false)), nico.position)
	if e != null and awake().all(func(m): return m.get_meta("blind", false)):
		_see(e)
		room.call_out(e, "Who's that?", 1.4)

# ---------------------------------------------------------------- who hums
func _hummer() -> void:
	if _hum.is_empty() or _hum.found:
		return
	var at: Vector2 = _hum.at
	var d := absf(at.x - nico.position.x)
	if d < 280.0 and _t % 190 == 30 and not awake().any(func(e): return absf(e.position.x - at.x) < 50.0):      # or a guard before the bench would seem to hum
		room.call_from(at + Vector2(0, -40), "Hmm-hm-hmm...", 1.6, Color(0.75, 0.85, 1.0))
	if d > 40.0:
		return
	_hum.found = true
	room.call_from(at + Vector2(0, -40), says("hums"), 2.4)
	if _hum.bad:
		for side in [-1, 1]:
			if awake().size() < most() + 1:
				var e := send(one("B" if side < 0 else "F"), side, {"group": 9})
				room.call_out(e, short("call dark boo"), 1.2)
		return
	var b := _nearest_box(at.x, func(q): return not q.on)
	if not b.is_empty():
		_hint = true
		later(150, at + Vector2(0, -40), short("call dark tip east" if b.at.x > at.x else "call dark tip west"))

# ---------------------------------------------------------------- every tick
func tick() -> void:
	common()
	_t += 1
	room.token_cap = tokens() if heat >= 4 or lit >= 3 else 1      # in the dark only one of them at a time finds him
	room.dark_brawl = 0.0 if bright(nico.position.x) else n("sees")
	for e in standing():
		if e.get_meta("blind", false):
			_blind(e)
	for t in _torches:
		if not is_instance_valid(t[0]) or t[0].dead or t[0].counted:
			t[1]["energy"] = 0.0
	for i in boxes.size():
		_chat(i)
		var b: Dictionary = boxes[i]
		var d := absf(b.at.x - nico.position.x)
		b.thing.spr.modulate = room.light_at(b.at).lerp(Color.WHITE, 0.35)
		b.ring.visible = not b.on and d < 130.0
		b.ring.look(CombatMarks.USE_COL, 30.0, 11.0, 0.35 + 0.25 * sin(_t * 0.12))
		if not b.on and _t % (60 if _hint else int(n("spark"))) == 20 * i and d < (900.0 if _hint else 340.0):
			room.spawn_fx("hit_spark", b.at + Vector2(2, 0), 24.0)
			Audio.sfx("click", -14.0 - d * 0.03)
	_hummer()
	_switch()
	_come()
	if lit < 3 and standing().is_empty() and _due.is_empty():
		_alone += 1
		if _alone > int(n("alone", 2700.0)):          # nobody is left and he does not find it: somebody else falls over it
			var b := _nearest_box(nico.position.x, func(q): return not q.on)
			throw(b, nico)
			room.call_from(b.at + Vector2(0, -44), short("call dark shin"), 2.0)
	if _t % 6 == 0:
		_sound()

func _far() -> float:
	var b := _nearest_box(nico.position.x, func(q): return not q.on)
	var d := absf(b.at.x - nico.position.x) if not b.is_empty() else INF
	if not _hum.is_empty() and not _hum.found and form() == "B":
		d = minf(d, absf(_hum.at.x - nico.position.x))
	return d

func _sound() -> void:
	var k := clampf(1.0 - _far() / n("hum"), 0.0, 1.0)
	Audio.play_ambient("neon_buzz_loop", lerpf(-38.0, -3.0, sqrt(k)) if k > 0.0 else -60.0)

func play() -> String:
	while alive():
		await get_tree().physics_frame
		if alive() and lit >= 3 and standing().is_empty() and _due.is_empty():
			return "won"
	return "lost"

func care() -> Array:
	return [short("call bell dark"), 0 if _out else 1]

func counter() -> Array:
	var head := short("call count dark", lit)
	if lit >= 3:
		return [head, short("call left", standing().size())]
	var k := ceili(5.0 * clampf(1.0 - _far() / n("hum"), 0.0, 1.0))
	return [head, short("call hum") + " " + "●".repeat(k) + "○".repeat(5 - k) if k > 0 else ""]

func share() -> float:
	return 0.5 * _best / 3.0 + 0.5 * super.share()

func after(won: bool) -> void:
	if won:
		var s := Night.strings(room)
		if s != null:
			s.wave()
		await wait(50)

func clear() -> void:
	super.clear()
	Audio.play_ambient("", 0.0, 0.6)
	for b in boxes:
		no_lamp(b.lamp)
		for g in b.glows:
			g[0]["energy"] = g[1]
	for t in _torches:
		no_lamp(t[1])
	no_lamp(_lantern)
	for p in _hidden:
		if is_instance_valid(p):
			p.visible = true

## The little lamp on the lid: red and asleep, or green.
class Led extends Node2D:
	var on := false
	func _draw() -> void:
		var c := Color(0.45, 1.0, 0.55) if on else Color(1.0, 0.30, 0.22)
		draw_circle(Vector2.ZERO, 5.0, Color(c, 0.25))
		draw_circle(Vector2.ZERO, 2.2, c)
