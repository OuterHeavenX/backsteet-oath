extends BtGuest
## Benny, the tenth bout (docs/after_hours/2_bigtop.md 8.9). He has no trick of his own but a memory: what the house has seen a moment ago
## he turns aside. "Seen it." Whatever is new lands with full force, Tess's bat, OURS! and what comes right after one of hers always do,
## and light blows count half, so PUNCH alone gets there. At 15 percent he lowers his hands: nobody knocks Benny down.

const NEW := [3, 4]
const SEEN := [0, 1, 0, 2]

var told := {"what": "", "start": -9, "new": false}      # the last swing: whatever hits twice is judged once
var quiet := 0                       # ticks until he talks again
var turned := 0                      # so often in a row he has turned something aside

func setup() -> void:
	super()
	words = "bt_benny"
	b.guard_chance = 0.12
	b.counter_attacks = true
	b.keep = 60.0

func due() -> int:
	return 1 << 30

func marks() -> Array:
	return []

func _mark() -> int:
	return maxi(1, int(b.max_hp * tn("benny", "ends", 0.15)))

func moves() -> Array:
	return [["e_charge", 3.0, 100, 400], ["pike_sweep", 2.0, 0, 70], ["rook_uppercut", 2.0, 0, 40], ["e_cross", 2.0, 0, 45]]

func tick() -> bool:
	quiet -= 1
	if not out and b.hp <= _mark():
		_enough()
	return super()

# ---------------------------------------------------------------- what he has seen
func hurt(attacker: Actor, d: Dictionary, raw: float) -> float:
	if out:
		return -1.0
	if not b.is_hittable():
		return raw
	var got := raw
	if d.has("ours") or attacker is NPC or (d.get("thrown", false) and d.get("knockdown", false)):      # she had a hand in it
		_says(5)
	else:
		var what := _what(attacker, d)
		if BtShow.word(what) == "":
			got = raw * tn("benny", "light", 0.5)
		elif not _is_new(what, attacker):
			_turns_aside(attacker)
			return -1.0
	firm = b.hp - got * b.defense_factor() * b.incoming_mult() <= _mark() + 1.0      # the last one does not floor him
	return got

func _what(attacker: Actor, d: Dictionary) -> String:
	if d.get("thrown", false):
		return "thrown"
	return attacker.atk_id if attacker is Player and attacker.state == "attack" else "thrown_body"

func _is_new(what: String, attacker: Actor) -> bool:
	var start: int = t - attacker.atk_t if attacker.state == "attack" else t
	if told.what == what and absi(start - int(told.start)) <= 1:
		return told.new
	var hers = show.get("hers")
	var is_new: bool = (hers != null and int(hers) > 0) or not show.knows(BtShow.word(what))
	told = {"what": what, "start": start, "new": is_new}
	if is_new:
		turned = 0
		_says(NEW[randi() % NEW.size()])
	return is_new

## He shows him the open hand: no harm done, no applause either. After the third time in a row somebody reminds Nico that there are two.
func _turns_aside(attacker: Actor) -> void:
	b.facing = 1 if attacker.position.x >= b.position.x else -1
	if b.state in ["idle", "walk", "run"]:
		b.set_state("guard")
	Audio.sfx("block", 0.0)
	room.spawn_fx("block_spark", b.hit_point(), 0.0)
	room.do_hitstop(3)
	attacker.vel.x = b.facing * 60.0
	_says(SEEN[mini(turned, 3)], true)
	turned += 1
	if turned == 3:
		tent.hint("bt_hint_8")

func _says(row: int, at_once: bool = false) -> void:
	if quiet > (100 if at_once else 0):
		return
	quiet = 150
	tell(row, 1.4)

# ---------------------------------------------------------------- the end
func was_hit(_attacker: Actor, _d: Dictionary) -> void:
	if not out and b.hp <= _mark():
		_enough()

func _enough() -> void:
	out = true
	clear()
	b.hold = true
	b.pending_attack = ""
	b.invuln = 100000
	b.combo_hits = 0
	room.do_hitstop(8)
	show.air("win")
	tent._stars()

## His hands are down, and he looks at the two of them.
func _lies() -> void:
	b.invuln = 100000
	if b.state in ["idle", "walk", "run", "guard"]:
		if b.state != "idle":
			b.set_state("idle")
		b.vel = Vector2.ZERO
		if room.cutscene or not tent.fighting():
			return
		b.scripted_anim = "stand"
		b.facing = 1 if nico().position.x >= b.position.x else -1
