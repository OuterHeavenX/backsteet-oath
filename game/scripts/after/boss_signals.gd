extends Act4Boss
## Miss Reed, Signals (docs/after_hours/3_line.md 8.2; words: BUBBLES reed_* in inspectors.json; numbers: own.num.reed in line.json).
## She was on duty the night the line was shut, and nobody has relieved her. The lamp belongs to the room (platform_sx_canal.gd):
##
##   green    everybody fights. She strikes with the pole; now and then she swings the lamp: a ring runs after Nico and stands still, and
##            whoever is still in it when it goes off sees stars
##   amber    the bell
##   red      nobody moves, she least of all. She sees every foot
##   clear    he has stood still: she lowers the pole and salutes. No guard, and every blow counts a quarter more
##
## Two inspectors stand with her, six in all come. Nobody loses anything by standing next to her when the lamp turns: it is the good place.

const G := "reed"

var mode := "green"                  # green, still (amber and red), clear
var clock := 0
var flash := 240                     # ticks until she swings the lamp again
var ring: LaneHazard = null
var glow: CombatMarks.Zone = null
var sent := 0
var due := 60                        # ticks until the next helper
var said: Dictionary = {}

func tip() -> String:
	return Act4Part.short("sx_tip_reed")

static func n(key: String, fallback: float = 0.0) -> float:
	return After.parts.line.num(G, key, fallback)

var deck: Node:                      # the platform with its lamp; null = another room, then it is always green
	get:
		var s = After.parts.line.stop
		return s if s != null and is_instance_valid(s) and s.has_signal("judged") else null

# ---------------------------------------------------------------- what the body asks
func setup() -> void:
	b.guard_chance = 0.22
	b.kb_scale = 0.7
	b.keep = 74.0
	b.combo_limit = 4                   # nobody holds on to her for long: four blows, and she is down and up again
	b.held_dur = 9999
	b.held_max = 9999

func begin() -> void:
	for x in room.get_tree().get_nodes_in_group(LineManners.Rest.GROUP):
		if x.e != b and x.e is Boss:
			room.remove_actor(x.e)
	if deck != null:
		deck.turned.connect(_on_turned)
		deck.judged.connect(_on_judged)
		if deck.kind == "guard":
			line("reed_again", 0)

func moves() -> Array:
	return [["reed_pole", 3.0, 0, 62], ["e_kick", 1.0, 0, 40]]

func hurt(_attacker: Actor, _d: Dictionary, raw: float) -> float:
	return raw * (n("open", 1.4) if mode == "clear" else n("plain", 0.85))

func soften(d: Dictionary) -> Dictionary:
	if mode != "clear":
		return d
	var s := d.duplicate()              # she salutes: nothing knocks that over
	s.erase("knockdown")
	s["kb"] = 0
	s["launch"] = 0
	return s

func beaten() -> void:
	_clear()
	b.scripted_anim = ""
	if mode != "down":
		mode = "down"
		var x := LineManners.Rest.put(room, b, "sit_wall", "", room.clamp_ground(b.position))
		x.stays = true

func _clear() -> void:
	if ring != null and is_instance_valid(ring):
		ring.cancel()
	ring = null
	if glow != null and is_instance_valid(glow):
		glow.queue_free()
	glow = null

# ---------------------------------------------------------------- the lamp
func _on_turned(to: String) -> void:
	if mode == "down" or b.dead:
		return
	match to:
		"amber":
			_clear()
			if mode == "clear":
				_go("green")
			line("reed_amber")
		"red":
			_clear()
			_go("still")
			line("reed_red")

func _on_judged(still: bool) -> void:
	if mode == "down" or b.dead:
		return
	if not still:
		_go("green")
		line("reed_foot")
		return
	_go("clear")
	line("reed_clear", 0)
	Audio.sfx("lamp_on", -6.0, 0.0)
	glow = CombatMarks.Zone.new()
	glow.look(CombatMarks.USE_COL, 30.0, 11.0, 0.6)
	glow.z_index = -4
	room.add_child(glow)

func _go(m: String) -> void:
	mode = m
	clock = 0
	b.pending_attack = ""
	b.scripted_anim = ""
	b.vel = Vector2.ZERO

func tick() -> bool:
	clock += 1
	var p := nico()
	if p == null or p.dead or b.hp <= 0:
		return true
	if deck != null:
		deck.half = frac() <= 0.5
	_helpers()
	if p.state == "dizzy" and p.state_t >= int(n("dizzy", 60.0)):
		p.set_state("idle")
	match mode:
		"still":
			if b.is_airborne() or b.state in ["knockdown", "getup"]:
				return false
			b.vel = Vector2.ZERO
			if b.state != "idle":
				b.set_state("idle")
			b.scripted_anim = "attention"
			b.facing = 1 if p.position.x > b.position.x else -1
			return false
		"clear":
			if glow != null and is_instance_valid(glow):
				glow.position = b.position
			b.combo_hits = 0
			b.vel = Vector2.ZERO
			b.facing = 1 if p.position.x > b.position.x else -1
			b.scripted_anim = "salute" if b.state in ["idle", "walk", "run"] else ""
			if clock >= int(n("clear", 150.0)):
				_clear()
				_go("green")
			return false
	return _green() and (not b.state in ["idle", "walk", "run"] or not LineManners.round_it(b, p))

func _green() -> bool:
	flash -= 1
	if ring != null:
		return _swing_lamp()
	if flash > 0 or not b.state in ["idle", "walk", "run"]:
		return true
	if deck != null and (deck.color != "green" or deck.length("green") - deck.t < 130) or line_quiet():
		return true                     # it would go off when the lamp turns
	flash = int(n("flash", 400.0))
	ring = LaneHazard.ring(room, nico().position, Vector2(40, 16), {"warn": [88, 118], "lock": 48, "follow": nico(), "speed": 130.0, "act": "mark", "warn_sfx": "tell_unblock"})
	line("reed_flash")
	b.vel = Vector2.ZERO
	b.set_state("idle")
	return false

func line_quiet() -> bool:
	return After.parts.line.watch.quiet > 0

func _swing_lamp() -> bool:
	if not is_instance_valid(ring):
		ring = null
		b.scripted_anim = ""
		return true
	if not b.state in ["idle", "walk", "run"]:      # a blow has put the lamp out
		ring.cancel()
		ring = null
		b.scripted_anim = ""
		return true
	b.vel = Vector2.ZERO
	b.scripted_anim = "lamp_flash"
	b.facing = 1 if ring.position.x > b.position.x else -1
	if ring.t < ring.warn:
		return false
	var p := nico()
	Audio.sfx("lamp_on", 0.0, 0.0)
	room.spawn_fx("perfect_flash", ring.position + Vector2(0, -20), 0.0)
	if ring.holds(p) and p.is_hittable() and p.state in ["idle", "walk", "run", "guard", "attack", "carry"]:
		p.start_dizzy()
	ring.cancel()
	ring = null
	b.scripted_anim = ""
	return true

# ---------------------------------------------------------------- her people
func _helpers() -> void:
	var s = After.parts.line.stop
	if s == null or not is_instance_valid(s) or sent >= int(n("helpers", 6.0)):
		return
	due -= 1
	if due > 0 or s.standing().size() >= 2 or deck != null and deck.color != "green":
		return
	due = 50 if sent < 2 else 420
	s.send(["insp_brawler", "insp_flanker"][sent % 2], 1 if sent % 2 == 0 else -1, {"hp_mult": n("helper_hp", 0.7)})
	sent += 1
