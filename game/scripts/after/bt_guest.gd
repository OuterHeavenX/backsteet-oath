class_name BtGuest
extends Act4Boss
## A guest of the Big Top: an old friend or foe with a hat and one trick of his own. A guest is a script
## res://scripts/after/bt_<name>.gd with `extends BtGuest`. The body is the ordinary Boss: he walks, guards and hits with his old moves
## (Boss.MOVESETS), his numbers stand in own.guests. What is added here: his level, the clock of his own trick, the marks his health
## stops at until the trick has been played, and the end: nobody is knocked out in the tent, he taps out (min_hp 1).
##
## A guest overrides trick() and, where he needs them, the functions of Act4Boss (call super in setup, tick and was_hit).
##
##   func trick() -> void:                      his own trick, from the word in capitals to the end; it may wait:
##       say("ORDER UP!")
##       if not await ticks(20): return             false = the fight is over, leave at once
##       ..
##       show.count("pancake"); show.answer(id)

const HATS := {"duke": ["chef", 1.19], "rhea": ["rain", 1.02], "lou": ["rain", 1.0], "otto": ["bowler", 1.16], "jett": ["goggles", 1.0],
	"kowal": ["nightcap", 1.05], "mae": ["feathers", 1.0], "birdie": ["crown51", 1.08], "benny": ["towel_neck", 1.12]}

var id := ""
var clock := 420                     # ticks of free fight until his trick is due
var visit := -1                      # 0 or more: he only looks in (evening 8): his trick comes once, short, after so many ticks
var tricks := 0                      # how often it has been played
var trick_on := false
var out := false                     # he has tapped out
var show: BtShow:
	get: return After.parts.bigtop.show
var tent: AfterPart:
	get: return After.parts.bigtop

# ---------------------------------------------------------------- to be overridden
func trick() -> void:
	pass

## Ticks until the next one: own.num.<group>.first and .every, shorter in the open ring ("guest_clock").
func due() -> int:
	return 720

## Both must be on their feet before he begins; a guest who needs more (a sister, an empty curb) says so here.
func ready() -> bool:
	return b.state in ["idle", "walk"] and b.z <= 0.0 and nico().state in ["idle", "walk", "run", "guard", "attack"]

# ---------------------------------------------------------------- coming and going
## Through the curtain to his place, hat on. The words of the first time and Birdie's call are bigtop.gd's. False = the evening is over.
func enter(r: int) -> bool:
	return await tent.wait(room, 0.5) and tent.mine(r)

## It is over, and nobody has lost much: he lies there for a moment, gets up, puts the hat straight and gives Nico his hand.
func goodbye(r: int) -> bool:
	return await tent.wait(room, 70.0 / 60.0) and tent.mine(r)

# ---------------------------------------------------------------- the common part
func setup() -> void:
	id = b.boss_id
	b.min_hp = 1
	b.combo_limit = 6

func begin() -> void:
	clock = due() if visit < 0 else visit

func tick() -> bool:
	if out:
		return false
	b.min_hp = _mark()
	if b.hp <= b.min_hp and tricks < marks().size():
		clock = mini(clock, 30)
	if trick_on:
		return true
	if clock > 0:
		clock -= 1
	elif ready():
		_play()
	return true

func _play() -> void:
	trick_on = true
	tricks += 1
	show.air("trick")
	await trick()
	trick_on = false
	clock = due() if visit < 0 else 1 << 30

func was_hit(_attacker: Actor, _d: Dictionary) -> void:
	if not out and b.hp <= 1 and tricks >= marks().size():
		tap_out()

## Shares of his health at which he stops until his trick has been played once more: every main event shows it three times.
func marks() -> Array:
	return [] if visit >= 0 else tent.own().get("num", {}).get("trick_at", [])

func _mark() -> int:
	return int(b.max_hp * float(marks()[tricks])) if tricks < marks().size() else 1

func tap_out() -> void:
	out = true
	trick_on = false
	b.hold = true
	b.pending_attack = ""
	tent.guest_out(self)

## Is the fight over, for him or for Nico? Whoever waits in trick() asks through ticks().
func over() -> bool:
	return out or b == null or not is_instance_valid(b) or not b.is_inside_tree() or room == null or not tent.fighting()

## Waits so many ticks of play. False = the fight is over: leave trick() at once.
func ticks(count: int) -> bool:
	var i := 0
	while i < count:
		if over():
			return false
		if not b.get_tree().paused:
			i += 1
		await b.get_tree().physics_frame
	return not over()

## Waits until something holds, at most `limit` ticks. False = the fight is over, or it took too long (over() says which).
func when(cond: Callable, limit: int) -> bool:
	for i in limit:
		if over():
			return false
		if not b.get_tree().paused and cond.call():
			return true
		await b.get_tree().physics_frame
	return false

## A number of the tent: own.num.<group>.<key>; pairs are [normal, relaxed].
func tn(group: String, key: String, fallback: float = 0.0) -> float:
	return tent.num(group, key, fallback)
