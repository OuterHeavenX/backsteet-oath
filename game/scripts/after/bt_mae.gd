extends BtGuest
## Mae Okafor, two ostrich feathers (docs/after_hours/2_bigtop.md 8.7). What he hits her with comes back: "YOURS! COMBO!", a moment in which
## she winds up exactly as he did, then the same thing. Whoever has stepped aside gets the applause, and she stands open. He chooses what
## comes back: that is the whole trick of the evening.
##
## And three rounds: at two thirds and at one third of her health the bell rings, both go to their corners, a stool, Benny asks. Not in
## the open ring, and not when she only looks in (visit).

const CORNERS := [Vector2(372, 240), Vector2(908, 240)]
const TURNS := ["HURRICANE", "GIANT SWING"]       # these go round, so she does
const IN_A_ROW := 5                               # so many blows in a row floor him while she only boxes ..
const AS_EVER := 3                                # .. and so many when she calls it, as everywhere else (Player)
const FLIES := ["jump_kick", "jump_punch", "dropkick"]      # poses that leave the ground with their first picture

var word := ""                       # what she has to give back
var from := ""                       # .. his attack
var with := ""                       # .. and what he had in his hand
var light := ""                      # the last blow that has no name of its own
var met := ""                        # how her answer ended: hit, block, perfect
var copied := {}
var round_no := 1
var rung := 0                        # how many of the marks lie behind her
var fell := false                    # he has lain on the floor in this round
var wraps := 1.0
var corner := false
var stool: AfterThing

func setup() -> void:
	super()
	words = "bt_mae"
	b.guard_chance = 0.35
	b.counter_attacks = true
	b.combo_limit = 5

func begin() -> void:
	super()
	room.trick.connect(_struck)
	room.nico_hit.connect(_landed)
	b.tree_exiting.connect(_forget)

func _forget() -> void:
	if is_instance_valid(room) and is_instance_valid(room.player):
		room.player.combo_limit = AS_EVER
	if is_instance_valid(room) and room.trick.is_connected(_struck):
		room.trick.disconnect(_struck)
		room.nico_hit.disconnect(_landed)

func due() -> int:
	return int(tn("echo", "every", 150.0) * (0.4 if tricks == 0 else 1.0) * pace)

## She needs something to give back. When her health waits for it (marks) and he has no trick with a name, the light blow will do.
func ready() -> bool:
	if word == "" and b.hp <= b.min_hp and tricks < marks().size() and light != "":
		from = light
		word = "KICK" if light.begins_with("kick") else "COMBO"
	return word != "" and super()

func clear() -> void:
	super()
	if is_instance_valid(b):
		b.led = Vector2.ZERO
		b.spin = 0.0
		if b.held != "":
			b.held = ""
			b.weapon_spr.visible = false
		if b.state == "attack" and not over():
			b.set_state("idle")

func _struck(what: String, target: Node, res: String, _floored: bool) -> void:
	if target != b or trick_on or corner or not res in ["hit", "armor"]:
		return
	light = what
	var w := BtShow.word(what)
	if tent.own().get("echo", {}).has(w):
		word = w
		from = what
		with = nico().held if w == "PROP" else ""

func _landed(who: Actor, res: String, _floored: bool, _blow: Dictionary) -> void:
	if who == b and trick_on:
		met = res

func hurt(attacker: Actor, d: Dictionary, raw: float) -> float:
	return super(attacker, d, raw * wraps if attacker == nico() else raw)

# ---------------------------------------------------------------- YOURS!
func trick() -> void:
	var w := word
	var move := str(tent.own().echo[w])
	var d := _like_his(move)
	word = ""
	light = ""
	met = ""
	say(str(Content.bubbles[words][0][1]).replace("{trick}", w), 1.5)
	Audio.sfx("tell_heavy", -4.0, 0.0)
	tent.hint_once("bt_hint_6")
	if with != "":
		b.equip_weapon(with, 9999)
	act = "off"
	firm = true
	# she winds up for the whole call: blows hurt her, but they do not talk her out of it
	var call := int(tn("echo", "call", 72.0))
	var lock := int(tn("echo", "lock", 36.0))     # so long before the blow she has made up her mind where it goes
	var up := d.duplicate()
	up.merge({"air": false, "startup": call + int(d.startup) + 2, "armor": [0, 999], "telegraph": true}, true)
	if str(d.anim) in FLIES and b.has_pose("land"):
		up["anim"] = "land"                       # she crouches for the jump; the drawn wind-up is in the air already
	b.scripted_anim = ""
	b.facing = 1 if nico().position.x >= b.position.x else -1
	b.start_attack(move, up)
	var reach: Vector2 = b._attack_range(move)
	# a dash is over after 35 to 50 units: from the middle of its range (130) she would stop short of him, so she starts from the near end
	var far := clampf(reach.x if d.has("move") else (reach.x + reach.y) * 0.5, 18.0, 120.0)
	for i in call:
		if not await ticks(1):
			return
		if b.state != "attack" or b.hp <= 1 and tricks >= marks().size():      # (beaten in the middle of a word: that was that)
			return
		if i < call - lock:
			_after_him(far)
	d.armor = [0, 999]
	d.telegraph = false
	b.start_attack(move, d)
	if d.get("air", false):
		b.vz = 260.0
		b.z = 0.5
		b.vel.x = b.facing * 150.0
	if not copied.has(w):
		copied[w] = true
		show.count("copied")
	var time := int(d.startup) + int(d.active)
	for i in 160:
		if not await ticks(1):
			return
		if b.state != "attack":
			break
		if w == "COMBO":                   # one, two, three, like his
			b.atk["anim"] = ["punch_a", "punch_b", "punch_c"][clampi((b.atk_t - int(d.startup)) / 7, 0, 2)]
		elif w in TURNS and b.atk_t <= time:
			b.spin = TAU * 2.0 * b.atk_t / time
		else:
			b.spin = 0.0
	b.spin = 0.0
	firm = false
	if met == "hit":
		return
	show.small("echo")
	room.spawn_fx("sweat", Vector2(8, -b.height), 0.0, b, 30)
	await open_for(int(tn("echo", "open", 30.0)), "talk")

## Her move of the table, in his pose.
func _like_his(move: String) -> Dictionary:
	var d := Content.attack(move).duplicate()
	var pose_of_his := str(Content.attack(from).get("anim", ""))
	if with != "":
		pose_of_his = "swing"
	if pose_of_his != "" and b.has_pose(pose_of_his):
		d["anim"] = pose_of_his
	if int(d.get("hits", 1)) > 1:
		d["power"] = float(d.power) * 0.65       # three blows together cost what one big one does
	elif not d.get("knockdown", false):          # what she calls out puts him down, the plain KICK as well
		d["knockdown"] = true
		d["launch"] = 130
	return d

## While she calls it she comes near enough, and into his lane; a little slower than he can step out of it.
func _after_him(far: float) -> void:
	var p := nico().position
	var side := 1.0 if p.x >= b.position.x else -1.0
	b.facing = int(side)
	var to := Vector2(p.x - side * far, p.y) - b.position
	b.position = room.move_actor(b, Vector2(clampf(to.x, -2.4, 2.4), clampf(to.y, -0.8, 0.8)))

# ---------------------------------------------------------------- three rounds
func _rounds() -> bool:
	return visit < 0 and tent.no >= 1 and tent.no <= 8

## Her unannounced blows only shake him. What puts him on the floor is what she calls out, or five blows in a row: elsewhere three are
## enough, and her one, two, three would do it by itself. So one whole round without going down is a question of listening, of stepping
## aside, and of what he gave her to give back.
func _box() -> void:
	if _rounds():
		nico().combo_limit = AS_EVER if trick_on else IN_A_ROW
	if not trick_on and b.state == "attack" and b.atk.get("knockdown", false):
		b.atk = b.atk.duplicate()
		b.atk.knockdown = false

func tick() -> bool:
	_box()
	if corner:
		return false
	if not out and _rounds() and tent.fighting():
		if nico().state == "knockdown" and not fell:
			_down()
		var bells: Array = tent.own().lists.bells
		if rung < bells.size() and not trick_on and nico().hp > 0 and b.hp > 1 and frac() <= float(bells[rung]):
			while rung < bells.size() and frac() <= float(bells[rung]):       # one blow across both marks: one bell, and the next round is the last
				rung += 1
			_bell()
			return false
	return super()

## He lies there: this round is no longer a clean one, and as long as he still wants that star the game says so.
func _down() -> void:
	fell = true
	if not tent.star("c"):
		var says: Dictionary = tent.own().progress
		world.toast(str(says.bt_6c_down if rung < tent.own().lists.bells.size() else says.bt_6c_last), UIKit.CREAM)

func tap_out() -> void:
	if _rounds():
		_round_over()
	super()

func _round_over() -> void:
	if not fell:
		show.count("round")
	fell = false

## The bell, the corners, the stool, the question, the bell.
func _bell() -> void:
	corner = true
	var r: int = tent.run
	Audio.sfx("striker_bell", -3.0, 0.0)
	_round_over()
	word = ""
	b.pending_attack = ""
	b.scripted_anim = ""
	b.invuln = 1 << 20
	var p := nico()
	var here: Room = room
	p.invuln = maxi(p.invuln, 90)
	if not await when(func(): return b.state in ["idle", "walk", "guard"] and p.state in ["idle", "walk", "run", "guard"] and p.z <= 0.0, 100) and over():
		_corner_over(here, r)
		return
	here.set_cutscene(true)
	var there := [0]
	for row in [[p, CORNERS[0]], [b, CORNERS[1]]]:
		(func():
			await here.walk_to(row[0], row[1], 230.0)
			there[0] += 1).call()
	if not await when(func(): return there[0] >= 2, 240) and over():
		_corner_over(here, r)
		return
	p.facing = 1
	b.facing = -1
	stool = AfterThing.put(here, "corner_stool", p.position + Vector2(-2, -1), {"size": Vector2(26, 26), "color": Color("8a4a3a")})
	tent.pose(p, "sit")
	b.scripted_anim = "guard"
	Audio.sfx("cloth", -4.0)
	var pick: int = await tent.ask(here, "bt_corner", tent.own().answers.bt_corner)
	if over():
		_corner_over(here, r)
		return
	wraps = 1.0
	match pick:
		0:
			p.hp = mini(p.max_hp, p.hp + int(p.max_hp * tn("echo", "water", 0.25)))
			Audio.sfx("heal", -2.0)
		1:
			wraps = tn("echo", "wraps", 1.15)
			Audio.sfx("cloth")
		_:
			show.warm(tn("echo", "whistle", 60.0))
			Audio.sfx("whistle", -2.0)
	here.call_from(tent.STOOL + Vector2(0, -34), str(Content.bubbles[words][1 + clampi(pick, 0, 2)][1]), 2.0)
	round_no += 1
	tent.word("ROUND %d" % round_no)
	await ticks(40)
	if not over():
		tent.bell()
	_corner_over(here, r)

## Out of the corner, however it ended: a try that is over has cleared the scene away itself.
func _corner_over(here: Room, r: int) -> void:
	corner = false
	away(stool)
	stool = null
	if is_instance_valid(b):
		b.invuln = 0
		b.scripted_anim = ""
	if tent.run == r and is_instance_valid(here) and tent.fighting():
		tent.pose(here.player, "")
		here.set_cutscene(false)
		clock = maxi(clock, 60)
