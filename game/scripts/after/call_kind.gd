class_name CallKind
extends AfterPiece
## One kind of call: CLEAR THE CORNER, MIND THE SHOP, AFTER HIM! (docs/AFTER_HOURS.md, Calls). A kind is a script
## res://scripts/after/call_<kind>.gd with `extends CallKind`; calls.gd makes one for every call, plays it and throws it away. What a
## call has in common with the others (black, bus, night, record, bells, sheet) is the business of calls.gd; time and people are in
## piece.gd; what everybody who is out at night has in common (gang, strength, the loud one, their shouts, Tess's words) is here.
##
## The order: dress(room) while the screen is black, in every street of the call; play() once, from the moment Nico can move until it
## returns "won" or "lost"; tick() in every tick of the fight; clear() when it is over, however it ended; after(won) before the sheet.
## A call through several streets: `if not await calls.go_on(next, "x:40", r): return "lost"`, and dress() comes again in the next one.
## Things that can be struck, walked round and used: AfterThing.put(room, "van", at, {..}) (thing.gd).

## Who is still out at one in the morning, by the place on the lamp map: gang, and the paper cap or boater all of them wear.
const GANGS := {"old_quarter": ["dogs", "paper"], "canal_market": ["rats", ""], "ironworks": ["yard", ""], "neon_mile": ["saints", ""],
	"underline": ["moles", ""], "floodgate": ["grays", ""], "boardwalk": ["strands", "boater"], "uptown": ["desk", ""]}
const LETTERS := {"B": "brawler", "F": "flanker", "K": "blocker", "H": "heavy", "W": "weapon", "T": "thrower"}
## Groups of three; a fourth man is one more of the first letter. The word about them stands on the card (own.crews).
const MIXES := {"m1": "BBF", "m2": "FFT", "m3": "BHB", "m4": "TTB", "m5": "WWB", "m6": "KTK", "m7": "BWK"}
const LOUD_HATS := ["bobble", "propeller", "party"]

var row: Dictionary = {}             # its line in own.calls, own.hats or own.odd
var said: Dictionary = {}            # which of Tess's lines of this kind have been heard
var keeper: Node2D = null            # who signs the lamp this call may light, if he stands there already (a man in a hat); null = somebody comes
var calls: AfterPart:                # calls.gd
	get: return part
var _big := false                    # twist "big": the tall one is among them
var _blocker := false                # one who blocks has been here (see crew)
var _shout_t := 200
var _shouted: Array = []

# ---------------------------------------------------------------- to be overridden
## The street is loaded and nobody sees it yet: people and things are put where they belong. A call that goes through several streets
## is asked in each of them.
func dress(_room: Node) -> void:
	pass

func play() -> String:
	return "won"

## What is loaded behind the curtain (core/ahead.gd): the list of its script, and the people who may come. A kind that sends for others than
## those of its mix says so in `also`.
func ahead() -> Array:
	var who := str(MIXES.get(str(row.get("mix", "m1")), "BBF")) + "B" + also() + ("H" if twist("big") else "")
	var res: Array = Ahead.of("calls") + Ahead.of(self)
	if row.has("house"):
		res.append("who:" + str(row.house))
	for i in who.length():
		if not "foe:" + one(who[i]) in res:
			res.append("foe:" + one(who[i]))
	for h in LOUD_HATS + [GANGS.get(place(), ["", ""])[1], str(row.get("hat", ""))]:
		if h != "":
			res.append("hat:" + h)
	return res

func also() -> String:
	return ""

## Every tick of the fight (not in a pause, not in the moment of a hard blow).
func tick() -> void:
	pass

## The bell that is this kind's own: [what it asks for, 1 = still to be had, 0 = lost, 2 = won]. [] = there is none.
func care() -> Array:
	return []

## The bell in the place of the record's, for a kind in which the record is only the clock: as care(). [] = the record has its own.
func second() -> Array:
	return []

## What stands at the top of the screen, and below it: "" = the time the record still plays.
func counter() -> Array:
	return ["", ""]

## Has he won although play() has not returned yet (the last blow in slow motion, a hand held out)? Who goes down now is helped up.
func decided() -> bool:
	return false

## How much of it is done, 0 to 1: who loses with half of it done is paid a third all the same.
func share() -> float:
	return clampf(float(down()) / maxf(1.0, men.size()), 0.0, 1.0)

## What this kind has put into the street goes again. People who still stand are sent home by calls.gd.
func clear() -> void:
	pass

## Won: whatever happens before the sheet, while everybody can still be seen (a handshake, a man takes his hat off).
func after(_won: bool) -> void:
	pass

## A number of this kind: own.num.<kind>.<key> in data/after/calls.json; a pair is [normal, relaxed].
func n(key: String, fallback: float = 0.0) -> float:
	return calls.num(str(row.get("kind", "")), key, fallback)

## Form "A" the first two times this kind is won, from then on "B" and "A" take turns; at heat 10 always "B". What B is stands in the
## design (1_calls.md 6); a kind without one does not ask. A row may say it itself ("form").
func form() -> String:
	var met := int(calls._map("met").get(str(row.get("kind", "")), 0))
	return str(row.get("form", "B" if heat >= 10 or (met >= 2 and met % 2 == 0) else "A"))

## How long a warning is, in ticks: a number or a pair [normal, relaxed]. From heat 8 on they are a little shorter. (LaneHazard asks
## LaneHazard.warning itself: give it `warn(..)` in a pair, [w, w], when it is to be shorter.)
func warn(v) -> int:
	var t := LaneHazard.warning(v)
	return t if heat < 8 or Settings.difficulty == "relaxed" else maxi(48, int(t * calls.num("heat", "warn_8", 0.85)))

## Has this call one of the twists of own.twists ("rain", "tess", "sleepers", "shy", "big", "window", "friend", "street")? The board
## deals them, call_twists.gd plays them; a kind only asks when it wants to behave differently.
func twist(id: String) -> bool:
	return id in row.get("twists", [])

# ---------------------------------------------------------------- who is there
func place() -> String:
	return str(row.get("place", ""))

## "B" -> "rats_brawler" in the Canal Market. A call may name another gang ("gang").
func one(letter: String) -> String:
	return "%s_%s" % [str(row.get("gang", GANGS.get(place(), GANGS.old_quarter)[0])), LETTERS.get(letter, "brawler")]

## A group of the call's mix: `count` men (0 = three, from heat 3 on four).
func crew(count: int = 0) -> Array:
	var m := str(MIXES.get(str(row.get("mix", "m1")), "BBF"))
	var k := count if count > 0 else 3 + (1 if heat >= 3 else 0)
	var res: Array = []
	for i in k:
		res.append(one(m[i % 3] if i < 3 else m[0]))
	if heat < 2:                               # on the first nights one man in a whole call has learned to hide behind his arms, no more
		for i in res.size():
			if res[i] == one("K") and _blocker:
				res[i] = one("B")
			_blocker = _blocker or res[i] == one("K")
	if twist("big") and not _big and not one("H") in res:      # one of them had to duck under the awning
		res[0] = one("H")
	_big = _big or twist("big")
	return res

## How strong they are here, and what they have on their heads.
func strength() -> Dictionary:
	# the pier and uptown are hard, but on the first night there nobody is more than one step above him
	var here := int(Content.enemies.district_tier.get(str(Content.room(str(row.room)).get("district", "")), 1))
	var p := Pay.foes(mini(here, int(Pay.foes(0).tier) + 1), heat)
	# where many of them stand round him while he has something else to do they hit more gently (a kind, or one call: "gentle"); at heat 4 that is over
	var gentle := lerpf(float(row.get("gentle", n("gentle", 1.0))), 1.0, clampf(heat / 4.0, 0.0, 1.0))
	# and where he has more to look after than himself their blows grow more slowly with the heat: `soft` is what they lack at heat 10
	# from heat 4 on a man more stands there: where the way is long each of them has a little less in him, half of `lean` at first, all of it at heat 10
	var lean := n("lean") * (0.5 + 0.5 * hotter()) if heat >= 4 else 0.0
	return {"tier": p.tier, "hp_mult": float(p.hp) * (1.0 - lean), "power_mult": float(p.power) * gentle * (1.0 - n("soft") * hotter()), "hat": GANGS.get(place(), ["", ""])[1]}

## 0 up to heat 3, 1 at heat 10: for what grows only in the hot half.
func hotter() -> float:
	return clampf((heat - 3) / 7.0, 0.0, 1.0)

func _opts(opts: Dictionary) -> Dictionary:
	var o := super._opts(opts)
	o.erase("loud")
	if opts.get("loud", false):
		o["hat"] = LOUD_HATS[(hash(str(row.id)) + men.size()) % LOUD_HATS.size()]
		o["hp_mult"] = float(o.get("hp_mult", 1.0)) * calls.num("loud", "hp", 1.4)
	return o

func _known(e: Enemy, opts: Dictionary) -> Enemy:
	if opts.get("loud", false):
		e.set_meta("loud", true)
	super._known(e, opts)
	if calls.twists != null:
		calls.twists.known(e)
	return e

## How many may attack at once, and how many may be on their feet at once.
func tokens() -> int:
	return int(calls.num("crowd", "tokens_4" if heat >= 4 else "tokens", 2.0))

func most() -> int:
	return int(calls.num("crowd", "standing_7" if heat >= 7 else ("standing_3" if heat >= 3 else "standing"), 3.0))

# ---------------------------------------------------------------- the loud one
## Every group has one man in a hat. When he goes down first, whoever of his group is under 60 percent goes home. calls.gd calls this in
## every tick; a kind without loud ones simply has none.
func hearts() -> void:
	for e in men:
		if not is_instance_valid(e) or not e.get_meta("loud", false) or not (e.dead or e.counted):
			continue
		e.set_meta("loud", false)
		var g := int(e.get_meta("group", 0))
		var left := standing(g)
		if left.is_empty():
			continue
		tess("loud")
		loud_down(e, g)
		var home: Array = calls.own().get("home", [""])
		for m in left:
			if m.hp < m.max_hp * calls.num("loud", "home_under", 0.6):
				m.lose_heart(str(home[randi() % home.size()]) if randf() < 0.6 else "")
			else:
				m.aggression *= 0.5
	_shout_t -= 1
	if _shout_t <= 0:
		_shout_t = int(calls.num("loud", "every", 240.0))
		shout()

## The loud one of group `g` has gone down before the others.
func loud_down(_e: Enemy, _g: int) -> void:
	pass

## One of them says what his gang says (own.shouts), never the same twice in a call.
func shout(who: Enemy = null) -> void:
	var here := standing().filter(func(e): return e.state in ["idle", "walk"] and room.on_screen(e, -20.0))
	if who == null and not here.is_empty():
		var loud := here.filter(func(e): return e.get_meta("loud", false))
		who = loud[0] if not loud.is_empty() else here[randi() % here.size()]
	var list: Array = calls.own().get("shouts", {}).get(place(), []).filter(func(s): return not s in _shouted)
	if who != null and not list.is_empty() and nico != null and nico.state != "down":
		var s: String = list[randi() % list.size()]
		_shouted.append(s)
		room.call_out(who, s, 1.8)

# ---------------------------------------------------------------- Tess on the radio
## One of her lines for this kind (own.kinds.<kind>.<key>), once per call, low on the screen while the game goes on.
func tess(key: String) -> void:
	var t := str(calls.own().get("kinds", {}).get(str(row.get("kind", "")), {}).get(key, ""))
	if t != "" and not said.has(key):
		said[key] = true
		air(t)

func air(text: String, who: String = "tess_radio") -> void:
	calls.caption(who, text)
