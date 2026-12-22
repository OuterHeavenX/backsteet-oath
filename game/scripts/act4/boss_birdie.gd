extends Act4Boss
## Birdie Strand plays catch (docs/ACT_FOUR.md, 6.1; the words: SCENES['birdie_fight']; the numbers: tuning.json act4.birdie).
## Between her throws she is an ordinary strong fighter: a punch, a clap whose wave runs along the floor, a hug.
##
##   toss   she hops away, a cousin rolls her a barrel, the gold lane lights up: CATCH! Whoever stands in the lane with GUARD
##          up catches it and throws it back; a PUNCH or a KICK in time knocks it back. Every throw is faster than the last.
##   sit    his third return lands on her foot: she sits on the floor and every blow counts
##   music  once, at half health: nobody can be hit, Tess pulls the lever, the ride turns
##   pair   from then on two barrels: the pink lane is Tess's, the blue one is his
##   ours   after every second pair: one barrel for both of them, one ring
##
## Nobody has to play: out of the lane, or over the barrel, is an answer too, and plain fighting beats her.

const Barrel := preload("res://scripts/act4/rally_barrel.gd")
const G := "birdie"
const LEVER := Vector2(760, 238)       # Tess stands here, nobody attacks her
const ARENA := Vector2(40, 1080)
const GRACE := 2.0                     # units he may stand outside the painted lane
const REACH := 8.0                     # and as many when he holds his hands out for it

var mode := "stalk"
var step := ""               # inside a game: hop, roll, wind, fly, hands, back
var clock := 0               # ticks in this mode
var pause := 0               # ticks until the step goes on
var next := 0                # ticks until the next game
var rest := 0                # out of breath after a big move
var barrel: Barrel           # the one for him
var other: Barrel            # the one for Tess
var lane: LaneHazard         # gold, later blue
var hers: LaneHazard         # pink
var ring: LaneHazard
var lane_y := 0.0
var speed := 0.0
var sent := 0                # how often he has sent this one back
var since := 0               # pairs since the last "ours"
var music_done := false
var ours_done := false
var struck := ""             # how "ours" ended: "both" or "hers"
var foot := false            # sit: she holds her foot (or sees stars)
var took := 0                # blows in a row
var took_at := 0
var shrug_from := 300
var fed_up := false
var count := {}              # how often something was said or shown
var tess: NPC
var tess_to := LEVER
var bat_t := 0               # Tess's swing
var last_atk := ""

# ---------------------------------------------------------------- what the body asks
func setup() -> void:
	own_end = true
	b.guard_chance = 0.12
	b.kb_scale = 0.45
	b.half_w = 12.0
	b.keep = 60.0

func begin() -> void:
	# she cannot go down before OURS! has been called once: the act needs the word again
	b.min_hp = int(ceil(b.max_hp * num(G, "hold", 0.1)))
	tess = room.find_npc("tess")
	take_barrel()
	# the barrel leaves her hand with the last word of the conversation
	_go("toss")
	lane_y = _lane_for(nico().position.y)
	lane = _mark(lane_y, "gold")
	_hint("birdie_hint_catch")
	_wind(0)

## She has a full barrel in her hand: from the first scene on, and again before every throw.
func take_barrel() -> void:
	if barrel == null or barrel.done:
		barrel = _new_barrel(b.position)
		barrel.hold(b)

func moves() -> Array:
	return [["e_heavy_punch", 3.0, 0, 45], ["otto_slam", 2.0, 0, 110], ["e_grab", 1.0, 0, 40]]

func hurt(_attacker: Actor, _d: Dictionary, raw: float) -> float:
	return -1.0 if mode == "music" or step == "hop" else raw

func soften(d: Dictionary) -> Dictionary:
	if mode == "stalk":
		return d
	# in the middle of a game nobody knocks her over
	var s := d.duplicate()
	s.erase("knockdown")
	s.erase("guard_break")
	s["kb"] = 0
	s["launch"] = 0
	return s

## Nobody boxes a woman who lifted pianos into a corner: after so many blows in a row she shrugs them off with a clap.
func was_hit(_attacker: Actor, _d: Dictionary) -> void:
	if mode != "stalk" or b.hp <= 0:
		return
	took = took + 1 if t - took_at < 150 else 1
	took_at = t
	if took >= int(num(G, "shrug_after", 5.0)) and t >= shrug_from:
		took = 0
		shrug_from = t + int(num(G, "shrug_every", 540.0))
		fed_up = true

func attack_over(id: String) -> void:
	last_atk = ""
	if mode == "stalk":
		rest = {"otto_slam": 48, "e_heavy_punch": 26, "e_grab": 34}.get(id, 0)

func throw(id: String) -> bool:
	if id != "birdie_toss":
		return false
	if step == "wind" and mode != "ours":        # in OURS! it goes up by the clock of the ring
		_throw()
	return true

func beaten() -> void:
	clear()
	b.scripted_anim = ""
	mode = "down"

## Everything a game has put into the room is gone.
func clear() -> void:
	for x in [lane, hers, ring]:
		if x != null and is_instance_valid(x):
			x.cancel()
	lane = null
	hers = null
	ring = null
	for x in [barrel, other]:
		if x != null and is_instance_valid(x) and not x.done:
			x.smash()
	barrel = null
	other = null

# ---------------------------------------------------------------- the clock
func tick() -> bool:
	clock += 1
	if nico() == null or nico().dead:
		return true
	if b.hp <= 0:                  # she is falling, perhaps in the middle of a game
		if mode != "down":
			beaten()
		nico().invuln = maxi(nico().invuln, 3)
		return true
	_tess_moves()
	if mode != "stalk":
		b.combo_hits = 0
		if b.is_airborne():
			return false
		b.vel = Vector2.ZERO
	match mode:
		"toss", "pair":
			_catch()
		"sit":
			_sit()
		"music":
			_music()
		"ours":
			_ours()
		_:
			return _stalk()
	if clock > 1500 and mode != "stalk":       # whatever went wrong: the fight goes on
		_done()
	return false

func _go(m: String) -> void:
	mode = m
	clock = 0
	step = ""
	pause = 0
	b.pending_attack = ""
	b.scripted_anim = ""

## A game is over: she walks up to him again until the next one.
func _done() -> void:
	clear()
	tess_to = LEVER
	_go("stalk")
	b.set_state("idle")
	var every: Array = Content.tuning.act4.birdie.get("every", [420, 330])
	next = int(every[0 if _next_game() == "toss" else 1])
	if since >= int(num(G, "ours_every", 2.0)):
		next = 80

func _next_game() -> String:
	if since >= int(num(G, "ours_every", 2.0)):
		return "ours"
	var from := maxf(num(G, "pair_at", 0.5), num("ng", "birdie_pair_at", 1.0) if ng() else 0.0)
	return "pair" if tess != null and (music_done or frac() <= from) else "toss"

func _stalk() -> bool:
	next -= 1
	if t > 1200 and not b.state in ["attack", "knockdown"]:
		_once("birdie_stalk")
	if b.state == "attack":
		if b.atk_id != last_atk:
			last_atk = b.atk_id
			if last_atk == "otto_slam":
				line("birdie_clap")
				_hint("birdie_hint_clap")
			elif last_atk == "e_grab":
				line("birdie_hug")
		return true
	if fed_up and b.state in ["idle", "walk", "run", "hurt"]:
		fed_up = false
		_look_at(nico())
		b._launch_attack("otto_slam")
		return true
	if not b.state in ["idle", "walk", "run"]:
		return true
	if not music_done and frac() <= 0.5:
		_go("music")
	elif b.hp <= b.min_hp and not ours_done:
		_begin_game("ours")
	elif next <= 0:
		_begin_game(_next_game())
	elif rest > 0:
		rest -= 1
		b.vel = Vector2.ZERO
		if rest % 20 == 10:
			room.spawn_fx("sweat", Vector2(8, -b.height), 0.0, b, 20)
	else:
		return true
	return false

# ---------------------------------------------------------------- catch: toss and pair
func _begin_game(m: String) -> void:
	_go(m)
	sent = 0
	struck = ""
	var p := nico().position
	var far: Array = [[p.x, num(G, "hop", 165.0)]]
	if tess != null and m != "toss":
		# she comes near enough to be in the picture, and then stays where she is until the barrels are gone
		tess_to = LEVER
		if absf(LEVER.x - p.x) > 210.0:
			tess_to = room.clamp_ground(Vector2(p.x + signf(LEVER.x - p.x) * (190.0 if m == "pair" else 110.0), LEVER.y + 4.0))
		far.append([tess_to.x, 110.0])
	_hop(_spot(far), p.y)

## The nearest place that keeps all these distances: [[x, distance], ..].
func _spot(far: Array) -> float:
	var best := b.position.x
	var least := INF
	for x in range(int(ARENA.x) + 40, int(ARENA.y) - 30, 10):
		var cost := absf(x - b.position.x)
		for f in far:
			cost += maxf(0.0, float(f[1]) - absf(x - float(f[0]))) * 8.0
		if cost < least:
			least = cost
			best = float(x)
	return best

func _hop(x: float, y: float) -> void:
	var to: Vector2 = room.clamp_ground(Vector2(x, y))
	var way := to - b.position
	if absf(way.x) < 24.0:
		_roll_in()
		return
	var ticks := clampf(absf(way.x) / 4.6, 24.0, 52.0)
	step = "hop"
	b.set_state("jump")
	b.facing = 1 if nico().position.x > to.x else -1
	b.vel = way * 60.0 / ticks
	b.vz = 0.5 * Actor.GRAVITY * ticks / 60.0
	b.z = 0.6
	Audio.sfx("jump", -3.0)

func _roll_in() -> void:
	step = "roll"
	pause = 38
	b.set_state("idle")
	_look_at(nico())
	lane_y = _lane_for(nico().position.y)
	barrel = _new_barrel(Vector2(b.position.x - b.facing * 46.0, room.walk_bot + 22.0))
	barrel.roll(b.position + Vector2(b.facing * 12.0, 3.0), pause)
	if mode == "pair":
		other = _new_barrel(Vector2(b.position.x - b.facing * 82.0, room.walk_bot + 26.0))
		other.roll(b.position + Vector2(-b.facing * 14.0, 3.0), pause)
	Audio.sfx("barrel_roll", -3.0)
	_voice("birdie_barrel", Vector2(b.position.x - b.facing * 50.0, room.walk_bot + 4.0))

func _catch() -> void:
	match step:
		"hop":        # she has landed
			room.shake(3)
			room.spawn_fx("land_dust", b.position, 0.0)
			Audio.sfx("slam", -8.0)
			_roll_in()
			return
		"roll":
			_step_into_lane()
			pause -= 1
			if pause <= 0:
				_call()
		"wind":
			_step_into_lane()
			_hold_wind()
			if mode == "pair" and lane == null and clock >= pause:
				_mark_his()
		"fly":
			_to_him()
		"hands":
			pause -= 1
			if pause <= 0:
				_send_back()
		"back":
			_step_into_lane()
			_to_her()
		"over":
			pause -= 1
			if pause <= 0 and (other == null or other.done):
				since += 1 if mode == "pair" else 0
				_done()
	_to_tess()

## She lifts it and shouts; from now on the lane lies on the floor and does not move any more.
func _call() -> void:
	barrel.hold(b)
	Audio.sfx("grab")
	if mode == "pair":
		other.hold(b)
		hers = _mark(tess.position.y, "hers")
		line("birdie_mine")
		_hint("birdie_hint_pair")
		pause = clock + 12               # hers first, his a fifth of a second later
		_wind(hers.warn + 12)
	else:
		_mark_his()
		_wind(lane.warn)

func _mark_his() -> void:
	lane_y = _lane_for(nico().position.y)
	lane = _mark(lane_y, "his" if mode == "pair" else "gold")
	line("birdie_yours" if mode == "pair" else "birdie_toss")
	if mode == "toss":
		_hint("birdie_hint_catch", not count.has("birdie_caught"))

## His lane goes through him; when there are two, never closer to Tess's than one lane's width.
func _lane_for(y: float) -> float:
	var h := num(G, "lane", 14.0)
	var top: float = room.walk_top + h
	if mode == "pair" and tess != null:
		top = maxf(top, tess.position.y + h * 2.0 + 4.0)
	return clampf(y, top, room.walk_bot - h - 4.0)       # there is always a way out, along the near edge too

func _mark(y: float, look: String) -> LaneHazard:
	var h := num(G, "lane", 14.0)
	var way := signf((tess.position.x if look == "hers" else nico().position.x) - b.position.x)
	return LaneHazard.strip(room, Rect2(ARENA.x, y - h, ARENA.y - ARENA.x, h * 2.0),
		{"warn": num(G, "warn", 70.0), "act": "mark", "active": 99999, "look": look, "arrow": Vector2(way, 0), "warn_sfx": "tell_heavy"})

## The wind-up is held on its last picture until the warning is over.
func _wind(ticks: int) -> void:
	step = "wind"
	b.set_meta("wind", clock + ticks)
	_look_at(nico())
	b.start_attack("birdie_toss")
	if ticks <= 0:
		b.atk_t = int(b.atk.get("startup", 30)) - 1

func _hold_wind() -> void:
	if b.state != "attack" or b.atk_id != "birdie_toss":      # something came between: she lifts it again
		b.start_attack("birdie_toss")
	if clock < int(b.get_meta("wind", 0)):
		b.atk_t = mini(b.atk_t, int(b.atk.get("startup", 30)) - 1)

func _throw() -> void:
	speed = num(G, "speed", 150.0) if sent == 0 else speed * num(G, "gain", 1.15)
	step = "fly"
	if other != null and not other.done:
		other.fly(1 if tess.position.x > b.position.x else -1, hers.position.y, num(G, "speed", 150.0) * 1.2)
	if barrel == null or barrel.done:
		_past()
		return
	var way := 1 if nico().position.x > b.position.x else -1
	if lane != null:
		lane.arrow = Vector2(way, 0)
	barrel.fly(way, lane_y, speed)

## Is he standing in this lane?
func _in_lane(y: float, grace: float = GRACE) -> bool:
	return absf(nico().position.y - y) <= num(G, "lane", 14.0) + grace

func _to_him() -> void:
	var p := nico()
	var ahead := (p.position.x - barrel.position.x) * barrel.dir        # how far it still has to go to him
	if ahead < -70.0 or barrel.position.x < ARENA.x or barrel.position.x > ARENA.y:
		_past()
		return
	if not _in_lane(lane_y, REACH if p.state == "guard" else GRACE) or ahead < -14.0 or not p.is_hittable():
		return
	var touch := p.half_w + 9.0
	var ticks_left := (ahead - touch) / maxf(speed, 1.0) * 60.0
	if p.state == "guard" and ahead < touch + 14.0:
		_caught(true)
	elif p.state == "attack" and p.z < 14.0 and ticks_left <= num(G, "window", 12.0) and p.atk_t <= int(p.atk.get("startup", 4)) + int(p.atk.get("active", 3)) + 2:
		_caught(false)
	elif ahead <= touch and p.z < 20.0:
		_floor(num(G, "take", 0.09), barrel.dir)
		barrel.smash()
		if _second_time("missed"):
			line("birdie_missed")
		_over(40)

## In his hands (GUARD), or straight back off his fist or his boot.
func _caught(hands: bool) -> void:
	var p := nico()
	sent += 1
	p.facing = -barrel.dir
	var words: Array = Content.bubbles.get("birdie_count", [])
	if sent <= words.size():
		room.big_word(str(words[sent - 1][1]), Vector2(barrel.position.x, barrel.position.y - 92.0), 0.95, Color(1.0, 0.86, 0.32), 34)
	_once("birdie_caught")
	room.spawn_fx("hit_heavy", Vector2(barrel.position.x, barrel.position.y - barrel.z - 8.0), 0.0)
	if hands:
		Audio.sfx("grab")
		barrel.hold(p)
		p.invuln = maxi(p.invuln, 18)
		p.vel = Vector2(barrel.dir * 40.0, 0)
		p.set_state("throw")
		step = "hands"
		pause = 9
	else:
		Audio.sfx("weapon_hit_blunt", 2.0)
		room.do_hitstop(4)
		room.impulse(Vector2(-barrel.dir, 0), 1.6)
		_send_back()

func _send_back() -> void:
	speed *= num(G, "gain", 1.15)
	step = "back"
	Audio.sfx("throw")
	barrel.fly(1 if b.position.x > barrel.position.x else -1, lane_y, speed)

func _to_her() -> void:
	var ahead := (b.position.x - barrel.position.x) * barrel.dir
	if ahead > b.half_w + 6.0:
		return
	if sent >= 3:
		# one too many: it lands on her foot
		barrel.smash()
		_hit_her(num(G, "third", 0.14), barrel.dir)
		if b.hp > 0:
			since += 1 if mode == "pair" else 0
			clear()
			_go("sit")
			foot = true
			line("birdie_sit", 0)
		return
	barrel.hold(b)
	Audio.sfx("grab")
	line("birdie_back_%d" % sent)
	step = "wind"
	b.set_meta("wind", 0)
	_look_at(nico())
	b.start_attack("birdie_toss")
	b.atk_t = int(b.atk.get("startup", 30)) - 12

func _past() -> void:
	if barrel != null and not barrel.done:
		barrel.smash()
	if _second_time("dodged"):
		line("birdie_dodged")
	_over(20)

func _over(ticks: int) -> void:
	step = "over"
	pause = ticks
	if lane != null:
		lane.cancel()
		lane = null

# ---------------------------------------------------------------- MINE
func _to_tess() -> void:
	if other == null or other.done or other.mode != Barrel.FLY:
		return
	var p := nico()
	if hers != null and _in_lane(hers.position.y) and p.z < 20.0 and p.is_hittable() and absf(p.position.x - other.position.x) < p.half_w + 9.0:
		_not_yours()
	elif (tess.position.x - other.position.x) * other.dir < 26.0:
		_tess_swings()
		if hers != null and _in_lane(hers.position.y) and p.is_hittable() and absf(p.position.x - tess.position.x) < 34.0:
			_not_yours()
		else:
			room.do_hitstop(3)
			other.smash()
			_hers_over()

func _not_yours() -> void:
	_floor(num(G, "mine", 0.06), other.dir)
	line("birdie_wrong_lane")
	other.smash()
	_hers_over()

func _hers_over() -> void:
	if hers != null:
		hers.cancel()
		hers = null

# ---------------------------------------------------------------- sit
func _sit() -> void:
	if clock == 60 and foot:
		line("birdie_sit", 1)
	if b.state in ["idle", "walk"]:
		var pose := "sit" if foot else "dizzy"
		b.scripted_anim = pose if b.has_pose(pose) else "dizzy"
	else:
		b.scripted_anim = ""
	if clock % 40 == 1:
		room.spawn_fx("stars" if not foot else "sweat", Vector2(0, -b.height - 4.0), 0.0, b, 40)
	if clock >= _stretch(num(G, "sit" if foot else "ours_stun", 150.0)):
		_done()

## Relaxed gets more of every rest she takes.
func _stretch(ticks: float) -> int:
	return int(ticks * (Content.tune("act4", "relaxed_timer", 1.35) if Settings.difficulty == "relaxed" else 1.0))

# ---------------------------------------------------------------- the music
func _music() -> void:
	var p := nico()
	if clock == 1:
		music_done = true
		p.control_enabled = false
		p.vel = Vector2.ZERO
		if p.state in ["walk", "run", "guard"]:
			p.set_state("idle")
		b.set_state("idle")
		b.facing = 1 if p.position.x > b.position.x else -1
		if b.has_pose("look_up"):
			b.scripted_anim = "look_up"
		line("birdie_music", 0)
	p.invuln = maxi(p.invuln, 3)
	if clock == 50 and tess != null and tess.has_pose("lean_on"):
		tess.scripted_anim = "lean_on"
	if clock == 70:
		start_ride()
	if clock == 105:
		if tess != null:
			tess.scripted_anim = ""
			p.facing = 1 if tess.position.x > p.position.x else -1
			tess.facing = -p.facing
		line("birdie_music", 1)
	if clock == 185:
		line("birdie_music", 2)
	if clock >= int(num(G, "music", 250.0)):
		p.control_enabled = not room.cutscene
		p.lock_input(8)
		_done()
		next = 60

## Tess has pulled the lever: the lamps under the canopy come on, the horses go round, the organ plays with its holes.
func start_ride() -> void:
	GameState.set_flag("a4_carousel")
	Audio.sfx("metal_clang", -4.0)
	Audio.sfx("lamp_on")
	Audio.sfx("ride_motor", -3.0)
	Audio.sfx("organ_wheeze", -2.0)
	Audio.play_music("boardwalk", 1.2)
	room.shake(2)
	if room.vis:
		room.vis.set_darkness(1.0, 1.6)
		room.vis.refresh_state()
		if room.vis.life:
			room.vis.life.set_spin("carousel", 60.0, 2.5)

# ---------------------------------------------------------------- OURS
func _ours() -> void:
	match step:
		"hop":
			room.shake(3)
			Audio.sfx("slam", -8.0)
			_roll_in()
		"roll":
			pause -= 1
			if pause <= 0:
				barrel.hold(b)
				_open_ring()
		"wind":
			_hold_wind_ours()
			_swing_together()
		"home":
			if (b.position.x - barrel.position.x) * barrel.dir < b.half_w + 8.0:
				_home_run()
		"over":
			pause -= 1
			if pause <= 0:
				_done()

func _open_ring() -> void:
	step = "wind"
	var p := nico().position
	var from: Vector2 = tess.position if tess != null else p + Vector2(60, 0)
	var way := from - p
	var c: Vector2 = p + way.limit_length(minf(num(G, "ours_reach", 90.0), way.length() * 0.5))
	c = Vector2(clampf(c.x, ARENA.x + 40.0, ARENA.y - 40.0), clampf(c.y, room.walk_top + 16.0, room.walk_bot - 14.0))
	ring = LaneHazard.ring(room, c, Vector2(26, 12), {"warn": Content.tuning.act4.birdie.get("ours_close", [90, 120]), "act": "mark",
		"active": 999, "look": "gold", "cue": "close", "warn_sfx": "tell_unblock"})
	tess_to = room.clamp_ground(c + Vector2(15.0 * signf(from.x - c.x + 0.01), -5.0))
	line("birdie_ours")
	_hint("birdie_hint_ours", not count.has("birdie_ours_hit"))
	b.facing = 1 if c.x > b.position.x else -1
	b.start_attack("birdie_toss")

## One full wind-up; the barrel goes up high and comes down where the circles meet.
func _hold_wind_ours() -> void:
	if ring == null or barrel == null:
		return
	var up := 46
	if ring.t < ring.warn - up:
		if b.state != "attack" or b.atk_id != "birdie_toss":
			b.start_attack("birdie_toss")
		b.atk_t = mini(b.atk_t, int(b.atk.get("startup", 30)) - 1)
	elif barrel.mode == Barrel.HELD:
		Audio.sfx("throw")
		barrel.arc(ring.position + Vector2(6.0 if barrel.position.x > ring.position.x else -6.0, 0), 24.0, maxi(ring.warn - ring.t, 8))

func _swing_together() -> void:
	if ring == null or barrel.mode != Barrel.ARC:
		return
	var p := nico()
	var half := int(num(G, "ours_window", 22.0) * 0.5)
	var off := ring.t - ring.warn
	if off >= -half and off <= half and p.state == "attack" and p.atk_t <= 2 and ring.holds(p):
		struck = "both"
	elif off > half:
		struck = "hers"
	else:
		return
	_tess_swings()
	var at := ring.position
	ring.cancel()
	ring = null
	var both := struck == "both"
	# hit or miss, the word hangs over the two of them
	room.big_word(Content.bubbles.birdie_ours[0][1], Vector2(at.x, at.y - 96.0), 1.7)
	Audio.sfx("weapon_hit_blunt", 4.0)
	room.spawn_fx("hit_heavy", Vector2(barrel.position.x, barrel.position.y - barrel.z - 10.0), 0.0)
	room.do_hitstop(9 if both else 4)
	if both:
		room.shake(5)
		p.facing = 1 if b.position.x > p.position.x else -1
	barrel.z = maxf(barrel.z, 18.0)
	barrel.fly(1 if b.position.x > barrel.position.x else -1, b.position.y, 460.0 if both else 300.0)
	step = "home"

func _home_run() -> void:
	var both := struck == "both"
	barrel.smash()
	ours_done = true
	since = 0
	b.min_hp = 0
	_hit_her(num(G, "ours" if both else "ours_alone", 0.08), barrel.dir)
	if both:
		Audio.sfx("striker_bell", -5.0)
		clear()
		tess_to = LEVER
		_go("sit")
		foot = false
		count["birdie_ours_hit"] = 1
		line("birdie_ours_hit")
		return
	line("birdie_ours_missed")
	step = "over"
	pause = 50

# ---------------------------------------------------------------- Tess
func _tess_swings() -> void:
	bat_t = 18
	Audio.sfx("weapon_hit_blunt", 0.0)
	tess.facing = 1 if b.position.x > tess.position.x else -1
	tess.scripted_anim = "swing" if tess.has_pose("swing") else "attack_a" if tess.has_pose("attack_a") else ""

func _tess_moves() -> void:
	if tess == null or not is_instance_valid(tess):
		tess = null
		return
	if bat_t > 0:
		bat_t -= 1
		if bat_t == 0:
			tess.scripted_anim = ""
		return
	if mode == "music" or (mode == "pair" and hers != null):       # her lane goes through her: she stands
		if tess.scripted_anim in ["walk", "run"]:
			tess.scripted_anim = ""
		return
	var way := tess_to - tess.position
	if way.length() < 3.0:
		if tess.scripted_anim in ["walk", "run"]:
			tess.scripted_anim = ""
			tess.facing = 1 if b.position.x > tess.position.x else -1
		return
	var v := 180.0 if mode in ["pair", "ours"] else 95.0
	tess.position += way.limit_length(v * Actor.DT)
	tess.scripted_anim = "run" if v > 120.0 else "walk"
	if absf(way.x) > 2.0:
		tess.facing = 1 if way.x > 0.0 else -1

# ---------------------------------------------------------------- small things
func _new_barrel(at: Vector2) -> Barrel:
	var x: Barrel = Barrel.new()
	x.place(room, at)
	return x

func _look_at(who: Actor) -> void:
	b.facing = 1 if who.position.x > b.position.x else -1

func _step_into_lane() -> void:
	b.position.y = move_toward(b.position.y, lane_y, 1.6)

## A share of his full health, whatever he wears.
func _floor(part: float, dir: int) -> void:
	var p := nico()
	p.receive_hit(b, {"power": 0, "kb": 150, "launch": 170, "knockdown": true, "unblockable": true, "hitstun": 30,
		"sfx": "weapon_hit_blunt", "fx": "hit_heavy", "hitstop": 6, "shake": 3}, p.max_hp * part / p.defense_factor(), dir)

func _hit_her(part: float, dir: int) -> void:
	b.invuln = 0
	b.receive_hit(nico(), {"power": 0, "kb": 0, "hitstun": 26, "unblockable": true, "sfx": "weapon_hit_blunt", "fx": "hit_heavy",
		"hitstop": 7, "shake": 4}, b.max_hp * part / b.defense_factor(), dir)

func _voice(id: String, at: Vector2) -> void:
	for row in Content.bubbles.get(id, []):
		room.call_from(at, Story.format_text(str(row[1])), 1.4)

func _once(id: String) -> void:
	count[id] = int(count.get(id, 0)) + 1
	if count[id] == 1:
		line(id)

## True the first, the third, the fifth time.
func _second_time(id: String) -> bool:
	count[id] = int(count.get(id, 0)) + 1
	return int(count[id]) % 2 == 1

## `again`: he has not done it yet, so it is said up to three times (the first barrel is there before anybody has read it).
func _hint(id: String, again: bool = false) -> void:
	count[id] = int(count.get(id, 0)) + 1
	if (count[id] == 1 or again and count[id] <= 3) and world:
		world.hint(Act4Part.short(id), 7.0)
