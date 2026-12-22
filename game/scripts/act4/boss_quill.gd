extends Act4Boss
## Everett Quill, Attorney for the House, with Harrow and Stone (docs/ACT_FOUR.md, 6.2). He keeps his distance and lectures;
## the twins (desk_heavy in one bottle-green sheet) take the blows meant for him: OBJECTION! A twin who is out lies there
## until Quill has bent over him with a white envelope. The shelves of the room file the twins and shake Quill.
##
## The three stand in the room as neighbours (encounters.json, npcs) until the fight begins: they are swapped here, and at
## the end the twins become neighbours again, so that the clean-up after a boss finds nobody to knock down.

const TWINS := ["harrow", "stone"]
const PLACES := {"quill": Vector2(760, 270), "harrow": Vector2(720, 250), "stone": Vector2(800, 290)}
const ARENA := Vector2(120, 1080)
const RED := Color(1.0, 0.30, 0.24)

class Twin:
	var id := ""
	var e: Enemy
	var state := "up"             # "up", "filed" (in a shelf), "out" (at 1 health, waiting for an envelope)
	var clock := 0
	var object_cd := 0
	var lie := 40
	var shelf: RollingShelf
	var dx := 0.0

var twins: Array = []             # [Twin, Twin]
var envelopes := 3
var stagger := 0                  # ticks he reels and nobody objects
var pay: Dictionary = {}          # on the way with an envelope: {twin, t, bent, hand}
var cane_cd := 40
var papers_cd := 100
var lecture := 150                # ticks to the next lecture
var said := -1                    # the last one, never twice running
var half := false
var crank_told := false
var envelope_told := false
var pulls := 0
var cornered := 0
var cross := 0                    # ticks he hurries past Nico out of a corner
var cross_to := 1.0
var cross_y := 0.0
var words: Array = []             # [tick, who, text, "shout" or ""]
var sheets: Array = []
var over := false
var log := {"objections": 0, "filed": 0, "paid": 0, "burst": 0, "out": 0, "papers": 0, "cane": 0}

func setup() -> void:
	b.keep = 120.0
	b.guard_chance = 0.0
	envelopes = int(num("ng", "quill_envelopes", 4.0) if ng() else num("quill", "envelopes", 3.0))
	var n: NPC = room.find_npc("quill") if room else null
	if n:
		b.set_deferred("position", n.position)          # he fights from where he stood
		room.remove_npc(n)

## Stun times and the time to reach him: longer on Relaxed, never shorter for a strong save.
static func longer(key: String, fallback: float) -> int:
	return int(num("quill", key, fallback) * (Content.tune("act4", "relaxed_timer", 1.35) if Settings.difficulty == "relaxed" else 1.0))

func begin() -> void:
	room.set_arena(ARENA.x, ARENA.y)
	for id in TWINS:
		var at: Vector2 = PLACES[id]
		var n: NPC = room.find_npc(id)
		if n:
			at = n.position
			room.remove_npc(n)
		var tw := Twin.new()
		tw.id = id
		# as strong as the plan says in every band: the band only makes Quill himself tougher
		tw.e = room.spawn_enemy("desk_heavy", room.clamp_ground(at), {"sprite": "twins", "name": Content.character_name(id),
			"hp_mult": 0.9, "min_hp": 1, "queue": false, "tier": 7 - int(GameState.band_value("tier", 0.0))})
		tw.e.set_meta("twin", id)
		tw.e.protect = b
		tw.e.leash = true
		tw.lie = tw.e.lie_time
		twins.append(tw)
	for s in room.get_meta("shelves", []):
		s.live = true
		s.touched = _shelf_touch
		pulls -= s.pulls

# ---------------------------------------------------------------- every tick
func tick() -> bool:
	if b.hp <= 0:
		end()
		return true
	_words()
	for tw in twins:
		_mind(tw)
	if t == 720 and not crank_told and _pulls() == 0:
		crank_told = true
		world.toast(Act4Part.short("quill_crank"), UIKit.CREAM)
	if stagger > 0:
		stagger -= 1
	if not b.can_act():
		return true
	b.target = nico()
	if stagger > 0:
		b.scripted_anim = "dizzy"
		b.vel = b.vel.move_toward(Vector2.ZERO, 600 * Actor.DT)
	elif not pay.is_empty() or _wants_to_pay():
		_retainer()
	else:
		_talk()
	return false

func _pulls() -> int:
	var n := pulls
	for s in room.get_meta("shelves", []):
		n += s.pulls
	return n

# ---------------------------------------------------------------- words
## Rows of BUBBLES, one after the other. The second answers half a second later.
func _speak(id: String, pick: int = -1) -> void:
	var rows: Array = Content.bubbles.get(id, [])
	if pick >= 0:
		rows = [rows[pick % rows.size()]]
	words = words.filter(func(w): return w[0] <= t)
	for i in rows.size():
		words.append([t + i * 34, str(rows[i][0]), str(rows[i][1]), "shout" if id.begins_with("quill_objection") and i == 0 else ""])
	_words()

func _words() -> void:
	for w in words.duplicate():
		if w[0] > t:
			continue
		words.erase(w)
		var who: Actor = b
		var secs := clampf(0.7 + str(w[2]).length() * 0.045, 1.2, 3.4)
		for tw in twins:
			if tw.id == w[1]:
				who = tw.e
				if tw.state == "filed":
					room.call_from(tw.shelf.position + Vector2(0, -RollingShelf.H + 6.0), str(w[2]), secs)
					who = null
		if who == null:
			continue
		_room_for(who)
		if w[3] == "shout":
			room.big_word(str(w[2]), who.position + Vector2(0, -72), 0.8, RED, 24)
		else:
			room.call_out(who, Story.format_text(str(w[2])), secs)

## The screen takes three bubbles and drops the fourth: his lines are heard, the oldest of the others goes.
func _room_for(who: Actor) -> void:
	var up: Array = room.bubbles.filter(func(c): return is_instance_valid(c) and not c.is_queued_for_deletion() and c.who != who)
	while up.size() > 2:
		up.pop_front().queue_free()

func _lecture() -> void:
	lecture = randi_range(360, 480)
	var n: int = Content.bubbles.get("quill_talk", []).size()
	if n < 2:
		return
	var i := randi() % n
	said = (i + 1) % n if i == said else i
	_speak("quill_talk", said)

# ---------------------------------------------------------------- talk: keeps away, lectures, strikes, serves
func _talk() -> void:
	var p := nico()
	var d := p.position - b.position
	var dist := absf(d.x)
	b.facing = 1 if d.x > 0.0 else -1
	b.intent = "wait"                          # walking backwards he still looks at him
	b.scripted_anim = ""
	cane_cd = maxi(0, cane_cd - 1)
	papers_cd = maxi(0, papers_cd - 1)
	lecture -= 1
	if lecture <= 0 and dist > 60.0:
		_lecture()
	if cross > 0:
		_slip_past(p)
	elif dist <= 46.0 and absf(d.y) <= 12.0 and cane_cd == 0 and not p.lying:
		cane_cd = longer("cane_cd", 100.0)
		log.cane += 1
		b._launch_attack("quill_cane")
		_speak("quill_cane", randi() % 2)
	elif dist >= 110.0 and dist <= 300.0 and papers_cd == 0:
		if absf(d.y) > 8.0:
			_go(Vector2(b.position.x, p.position.y), b.ai_speed)
		else:
			papers_cd = longer("papers_cd", 200.0)
			log.papers += 1
			b._launch_attack("quill_papers")
			_speak("quill_papers", randi() % 2)
	elif dist > 230.0:
		_go(Vector2(p.position.x - signf(d.x) * 180.0, _lane(p)), b.ai_speed)
	elif dist < 120.0:
		_back_off(p, d)
	else:
		_stand()

## A lane in the open: behind the cranks and the desk at the wall nobody would get at him.
func _open(y: float) -> float:
	return clampf(y, room.walk_top + 32.0, room.walk_bot - 12.0)

func _stand() -> void:
	if absf(_open(b.position.y) - b.position.y) > 4.0:
		_go(Vector2(b.position.x, _open(b.position.y)), b.ai_speed * 0.7)
		return
	b.vel = b.vel.move_toward(Vector2.ZERO, 600 * Actor.DT)
	if b.vel.length() < 4.0:
		b.scripted_anim = "talk"

func _go(goal: Vector2, speed: float) -> void:
	b._move_toward(goal, speed)

## He likes to stand where a twin is between him and trouble.
func _lane(p: Player) -> float:
	for tw in twins:
		if tw.state == "up":
			return _open(tw.e.position.y)
	return _open(p.position.y)

func _back_off(p: Player, d: Vector2) -> void:
	var away := -signf(d.x) if d.x != 0.0 else 1.0
	var wall: float = room.edge_west() + 30.0 if away < 0.0 else room.edge_east() - 30.0
	if (b.position.x - wall) * away >= -4.0:
		cornered += 1
		if cornered > 70:
			cornered = 0
			cross = 150
			cross_to = -away
			var deep: float = room.walk_bot - 14.0
			var near: float = room.walk_top + 32.0
			cross_y = deep if deep - p.position.y > p.position.y - near else near
			return
		_stand()
		return
	cornered = maxi(0, cornered - 1)
	_go(Vector2(b.position.x + away * 60.0, lerpf(b.position.y, _lane(p), 0.6)), b.ai_speed * num("quill", "retreat", 0.55))

## Out of a corner, along the furniture or the kerb.
func _slip_past(p: Player) -> void:
	cross -= 1
	if (b.position.x - p.position.x) * cross_to > 110.0:
		cross = 0
	var first := absf(b.position.y - cross_y) > 10.0 and (b.position.x - p.position.x) * cross_to < 0.0
	_go(Vector2(b.position.x + cross_to * (20.0 if first else 90.0), cross_y), b.ai_speed * 1.3)

func throw(id: String) -> bool:
	if id != "quill_papers":
		return false
	Audio.sfx("paper" if Audio.has_sfx("paper") else "throw", -2.0)
	for i in 3:
		var y := b.position.y + (i - 1) * 22.0
		if y < room.walk_top or y > room.walk_bot:
			continue
		var s := RecordsThings.Sheet.new()
		s.room = room
		s.by = b
		s.dir = b.facing
		s.raw = float(Content.attack(id).get("power", 6)) * b.power_mult
		s.position = Vector2(b.position.x + b.facing * 14.0, y)
		room.world_node.add_child(s)
		sheets.append(s)
	sheets = sheets.filter(func(s): return is_instance_valid(s))
	return true

# ---------------------------------------------------------------- the twins
func _mind(tw: Twin) -> void:
	tw.object_cd = maxi(0, tw.object_cd - 1)
	tw.clock += 1
	match tw.state:
		"up":
			if tw.e.hp <= 1:
				_out(tw)
		"filed":
			tw.e.position = Vector2(tw.shelf.position.x + tw.dx, tw.shelf.position.y + 4.0)
			if tw.clock >= longer("filed", 480.0) and not tw.shelf.rolling() and tw.shelf.t < tw.shelf.rest - RollingShelf.HOME_TICKS:
				_unfile(tw)

func _out(tw: Twin) -> void:
	tw.state = "out"
	tw.clock = 0
	log.out += 1
	tw.e._release_token()
	tw.e.lie_time = 1 << 30              # he stays down
	tw.e.team = Actor.TEAM_NEUTRAL       # and nobody bothers him there
	if tw.e.state != "knockdown":
		tw.e.set_state("knockdown")
		tw.e.lying = false
		tw.e.z = maxf(tw.e.z, 0.5)
		tw.e.vz = 110.0
	_speak("quill_out_" + tw.id)

func _wake(tw: Twin) -> void:
	tw.state = "up"
	tw.clock = 0
	tw.e.hp = maxi(2, int(tw.e.max_hp * num("quill", "revive", 0.5)))
	tw.e.lie_time = tw.lie
	tw.e.team = Actor.TEAM_ENEMY
	tw.e.lying = false
	tw.e.set_state("getup")
	tw.object_cd = longer("object_cd", 90.0)
	room.spawn_fx("dust", tw.e.position, 0.0)

func _file(tw: Twin, shelf: RollingShelf) -> void:
	tw.state = "filed"
	tw.clock = 0
	tw.shelf = shelf
	tw.dx = clampf(tw.e.position.x - shelf.position.x, -14.0, 14.0)
	log.filed += 1
	tw.e._release_token()
	tw.e.set_state("idle")
	tw.e.vel = Vector2.ZERO
	tw.e.z = 0.0
	tw.e.vz = 0.0
	tw.e.team = Actor.TEAM_NEUTRAL
	tw.e.visible = false
	tw.e.frozen = true
	tw.e.set_meta("scripted_freeze", true)
	shelf.arms.append(tw.id)
	Audio.sfx("door", -4.0)
	room.spawn_directional_debris("scrap_paper", shelf.position + Vector2(0, -40), 0, 5, false)
	_speak("quill_filed_" + tw.id)

func _unfile(tw: Twin) -> void:
	tw.state = "up"
	tw.clock = 0
	tw.shelf.arms.erase(tw.id)
	tw.e.position = room.clamp_ground(Vector2(tw.shelf.position.x + tw.dx, tw.shelf.position.y + 8.0))
	tw.e.visible = true
	tw.e.frozen = false
	tw.e.set_meta("scripted_freeze", false)
	tw.e.team = Actor.TEAM_ENEMY
	tw.e.set_state("getup")
	Audio.sfx("door", -6.0)

## A shelf rolls into somebody: a twin is filed, Quill drops his papers and reels. Everybody else is hit as usual.
func _shelf_touch(a: Actor, shelf: RollingShelf) -> bool:
	if over:
		return false
	for tw in twins:
		if tw.e == a:
			if tw.state == "up" and not a.is_airborne():
				_file(tw, shelf)
			return true
	if a != b:
		return false
	b.take_damage_and_react(room.hazard_actor, {"kb": 90, "hitstun": 20, "sfx": "weapon_hit_blunt", "hitstop": 4}, 0.0, shelf.dir, true)
	for s in sheets:
		if is_instance_valid(s):
			s.tear()
	room.spawn_directional_debris("scrap_paper", b.position + Vector2(0, -34), shelf.dir, 8, false)
	_reel()
	if pay.is_empty():
		_speak("quill_shelf")
	return true

func _reel() -> void:
	stagger = longer("stagger", 60.0)
	cross = 0

# ---------------------------------------------------------------- objection
func _objector() -> Twin:
	for tw in twins:
		if tw.state == "up" and tw.object_cd == 0 and not tw.e.lying and not tw.e.is_airborne() and tw.e.state not in ["knockdown", "getup", "carried", "thrown"] \
				and tw.e.position.distance_to(b.position) <= num("quill", "object_r", 70.0):
			return tw
	return null

func hurt(attacker: Actor, d: Dictionary, raw: float) -> float:
	if over or attacker == null or attacker.team != Actor.TEAM_PLAYER or raw <= 0.0 or stagger > 0 or not b.is_hittable():
		return raw
	var tw := _objector()
	if tw == null:
		return raw
	tw.object_cd = longer("object_cd", 90.0)
	log.objections += 1
	var from := signf(attacker.position.x - b.position.x) if attacker.position.x != b.position.x else -float(attacker.facing)
	room.spawn_fx("dust_slide" if FX.has_v2("dust_slide") else "dust", tw.e.position, 0.0)
	tw.e.position = room.clamp_ground(b.position + Vector2(from * 13.0, 2.0))
	if attacker.state == "attack":
		attacker.atk_hit[tw.e.get_instance_id()] = {"t": attacker.atk_t, "n": 99}      # this blow has found its man
		attacker.atk_targets += 1
	tw.e.take_damage_and_react(attacker, d, raw * 0.5, 1 if from < 0.0 else -1, false)
	b.invuln = maxi(b.invuln, 9)          # what is left of this blow does not go through him
	if attacker.state == "attack":
		attacker.on_hit_landed(tw.e, "hit")
	_speak("quill_objection_" + tw.id)
	return -1.0

func was_hit(attacker: Actor, _d: Dictionary) -> void:
	if b.hp <= 0 or over:
		return
	if not pay.is_empty() and attacker != b:
		_burst()
	elif not half and frac() <= 0.5:
		half = true
		_speak("quill_half")

# ---------------------------------------------------------------- the retainer
func _wants_to_pay() -> bool:
	if envelopes <= 0:
		return false
	var best: Twin = null
	for tw in twins:
		if tw.state == "out" and tw.e.lying and tw.clock > longer("breath", 120.0):
			if best == null or tw.e.position.distance_to(b.position) < best.e.position.distance_to(b.position):
				best = tw
	if best == null:
		return false
	var hand := RecordsThings.InHand.new()
	hand.setup(b, "envelope")
	pay = {"twin": best, "t": 0, "bent": -1, "hand": hand}
	cross = 0
	if not envelope_told:
		envelope_told = true
		world.toast(Act4Part.short("quill_envelope"), UIKit.CREAM)
	return true

func _retainer() -> void:
	var tw: Twin = pay.twin
	pay.t += 1
	if pay.bent < 0:
		var side := 1.0 if b.position.x >= tw.e.position.x else -1.0
		var goal: Vector2 = room.clamp_ground(tw.e.position + Vector2(side * 16.0, 3.0))
		b.scripted_anim = ""
		b.intent = "approach"
		if b.position.distance_to(goal) > 7.0 and pay.t < 540:
			_go(goal, b.ai_speed * 1.1)
			return
		pay.bent = 0
		b.facing = 1 if tw.e.position.x > b.position.x else -1
		_speak("quill_retainer_" + tw.id)
	pay.bent += 1
	b.vel = b.vel.move_toward(Vector2.ZERO, 900 * Actor.DT)
	b.scripted_anim = "bend" if b.has_pose("bend") else "cower"
	if pay.bent < longer("window", 90.0):
		return
	envelopes -= 1
	log.paid += 1
	_put_away()
	b.scripted_anim = ""
	Audio.sfx("purchase", -6.0)
	_wake(tw)
	_speak("quill_paid_" + tw.id)

func _burst() -> void:
	var tw: Twin = pay.twin
	envelopes -= 1
	log.burst += 1
	_put_away()
	room.spawn_directional_debris("scrap_paper", b.position + Vector2(0, -30), 0, 8, false)
	room.spawn_cash(int(num("quill", "cash", 25.0)), b.position)
	Audio.sfx("cash", -3.0)
	tw.clock = 0
	_reel()
	_speak("quill_burst_" + tw.id)

func _put_away() -> void:
	if not pay.is_empty() and is_instance_valid(pay.hand):
		pay.hand.queue_free()
	pay = {}

# ---------------------------------------------------------------- the end
## The moment Quill falls: the twins are neighbours again, the machines stand still, the air is empty.
func end() -> void:
	if over:
		return
	over = true
	_put_away()
	for s in sheets:
		if is_instance_valid(s):
			s.tear()
	for s in room.get_meta("shelves", []):
		s.live = false
		s.touched = Callable()
		s.arms.clear()
	for tw in twins:
		if not is_instance_valid(tw.e):
			continue
		var at: Vector2 = tw.e.position
		var way: int = tw.e.facing
		room.remove_actor(tw.e)
		room.spawn_npc(tw.id, "twins", room.clamp_ground(at), {"mode": "idle", "talk": false, "facing": way})
	twins.clear()

func beaten() -> void:
	end()
