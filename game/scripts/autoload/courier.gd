extends Node
## Bellwether Courier rush jobs: Teddy's repeatable timed deliveries, unlocked by "Return to Sender".
##
## One parcel, one street, on foot, against the clock. Every street on the way may hold an ambush (once per street
## per run) and the drop itself is always contested. Ambushers are matched to Nico's level (enemy tiers up to 8), so
## this is the grind loop that keeps paying after the story. The rating (gold / silver / bronze) comes from the
## share of the clock still left at the drop.
##
## A running job lives in GameState.quests.courier.data.job, so a save made mid-run resumes it; the rank counters
## live beside it and survive every run. The clock stops while the game is paused, during conversations and room
## transitions; it keeps running through fights.

const QID := "courier"
const HOME := "cm_gate"
const BASE_TIME := 30.0
const PER_HOP := 20.0
const AMBUSH_CHANCE := 0.4
const GOLD := 0.30           # share of the limit still left for a gold rating
const SILVER := 0.12
const RATING_MULT := {"gold": 1.0, "silver": 0.8, "bronze": 0.6}
const RATING_COL := {"gold": Color(1.0, 0.82, 0.3), "silver": Color(0.85, 0.88, 0.95), "bronze": Color(0.85, 0.55, 0.3)}
## Ranks: deliveries (and golds) needed, and the gear Teddy hands over on reaching each.
const RANKS := [
	{"name": "Runner", "runs": 3, "golds": 0, "gear": "bellwether_cap"},
	{"name": "Express", "runs": 8, "golds": 3, "gear": "express_satchel"},
	{"name": "Lightning", "runs": 15, "golds": 8, "gear": "lightning_jacket"},
]
## Streets a parcel is never addressed to: Teddy's own corner, Big Mo's arena and the last warehouse floor.
const NO_DROP := ["cm_gate", "nm_backalley", "rw_floor", "bw_carousel", "bw_wheel", "bw_gondola", "up_incline", "up_lobby", "up_lift", "up_archive", "up_crown"]

var world: Node
var _hud_shown := false
var _last_tick_s := -1

func _ready() -> void:
	process_mode = Node.PROCESS_MODE_PAUSABLE

# ---------------------------------------------------------------- state
func data() -> Dictionary:
	var q: Dictionary = GameState.quests.get(QID, {})
	var d = q.get("data", {})
	return d if typeof(d) == TYPE_DICTIONARY else {}

func job() -> Dictionary:
	var j = data().get("job", {})
	if typeof(j) != TYPE_DICTIONARY or not Content.rooms.has(str(j.get("dest", ""))):
		return {}
	return j

func active() -> bool:
	return Quests.is_active(QID) and not job().is_empty()

func unlocked() -> bool:
	return not Content.quests.get(QID, {}).is_empty() and GameState.check(str(Content.quests[QID].get("requires", "")))

func runs() -> int:
	return int(data().get("runs", 0))

func golds() -> int:
	return int(data().get("gold", 0))

## The rank reached so far ("" before the first one).
func rank_name() -> String:
	var n := ""
	for r in RANKS:
		if runs() >= int(r.runs) and golds() >= int(r.golds):
			n = str(r.name)
	return n

func place(rid: String) -> String:
	return str(Content.room(rid).get("name", rid))

## Enemy tier for an ambush: follows Nico's level (2 at level 6, +1 every 4 levels, 8 at level 30), never below the
## street's own tier.
func tier_for(room_id: String) -> int:
	var dt := Content.tier_for_district(str(Content.room(room_id).get("district", "")))
	return clampi(2 + int((GameState.level - 6) / 4), dt, maxi(dt, mini(8, Content.max_tier())))

# ---------------------------------------------------------------- jobs
## Streets Nico has walked (so the route is known and open), with their distance from Teddy in streets.
func destinations() -> Array:
	var hops := _hops_from(HOME)
	var out: Array = []
	for rid in hops:
		var rd: Dictionary = Content.room(rid)
		if rd.get("kind", "") != "exterior" or rd.get("safe", false) or rid in NO_DROP:
			continue
		if not GameState.visited.has(rid) or int(hops[rid]) < 1:
			continue
		out.append({"room": rid, "hops": int(hops[rid])})
	out.sort_custom(func(a, b): return int(a.hops) < int(b.hops) or (int(a.hops) == int(b.hops) and str(a.room) < str(b.room)))
	return out

## Up to three jobs: a short, a middle and a long run. They change after every run, delivered or not.
func offers() -> Array:
	var d := destinations()
	if d.is_empty() or GameState.quiet_streets():
		return []
	var seed := runs() * 5 + int(data().get("late", 0)) * 3 + int(data().get("lost", 0))
	var thirds: Array = [[], [], []]
	for i in d.size():
		thirds[mini(2, int(i * 3 / d.size()))].append(d[i])
	var out: Array = []
	for t in thirds:
		if t.is_empty():
			continue
		var pick: Dictionary = t[(seed + out.size()) % t.size()]
		var hops := int(pick.hops)
		out.append({"dest": str(pick.room), "hops": hops, "limit": BASE_TIME + PER_HOP * hops, "pay": pay(hops, "gold")})
	return out

## Reward for a delivery: XP is a share of the current level's XP bar (more for longer runs), cash grows with level.
func pay(hops: int, rating: String) -> Dictionary:
	var m: float = RATING_MULT.get(rating, 0.6)
	var xp := int(float(GameState.xp_needed(GameState.level)) * (0.05 + 0.025 * hops) * m)
	var cash := int(float(15 + 8 * hops) * m * (1.0 + GameState.level / 20.0))
	return {"cash": cash, "xp": xp}

func begin(o: Dictionary) -> void:
	var q: Dictionary = GameState.quests.get(QID, {})
	var d := data()
	d["job"] = {"dest": str(o.dest), "hops": int(o.hops), "limit": float(o.limit), "left": float(o.limit), "seen": []}
	q["state"] = "active"
	q["step"] = 0
	q["data"] = d
	GameState.quests[QID] = q
	_last_tick_s = -1
	Audio.sfx("quest_update")
	if world:
		world.toast("Rush job: deliver to %s. %s on the clock!" % [place(str(o.dest)), clock(float(o.limit))], UIKit.MUSTARD)
		world.hud.refresh_objective()
	Quests.quest_changed.emit(QID)

static func clock(sec: float) -> String:
	var s := int(ceil(maxf(sec, 0.0)))
	return "%d:%02d" % [s / 60, s % 60]

## True when the journal line for a running job names its street (used by the tests).
func dest_in_text() -> bool:
	return active() and step_text().contains(place(str(job().dest)))

func step_text() -> String:
	var j := job()
	if Quests.is_active(QID) and not j.is_empty():
		return "Deliver Teddy's parcel to %s (%s from the Market Gate). Time left %s. No buses on a rush job." % [place(str(j.dest)), streets(int(j.hops)), clock(float(j.left))]
	var r := rank_name()
	var tally := "%d delivered (%d gold)" % [runs(), golds()]
	if Quests.state(QID) == "failed":
		return "That parcel missed its window. Talk to Teddy at the Market Gate for another run. %s." % tally
	if runs() > 0:
		return "%s%s. Talk to Teddy at the Market Gate for another run." % [tally, (", rank: %s" % r) if r != "" else ""]
	return "Talk to Teddy at the Market Gate to take a rush job."

# ---------------------------------------------------------------- Teddy
func talk_teddy() -> void:
	var d := data()
	if active():
		var j := job()
		await world.say_lines([["teddy", "surprised", "Mister, the parcel for %s! The clock's still running!" % place(str(j.dest))]])
		return
	if not d.get("intro", false):
		await world.say("courier_intro")
		var q: Dictionary = GameState.quests.get(QID, {"state": "inactive", "step": 0})
		d["intro"] = true
		q["data"] = d
		GameState.quests[QID] = q
	var list := offers()
	if list.is_empty() and GameState.quiet_streets():
		await world.say_lines([["teddy", "happy", "Board's empty tonight, courier. Nobody's sending anything. Go on, you've got somewhere to be."]])
		return
	if list.is_empty():
		await world.say_lines([["teddy", "neutral", "No rush jobs for streets you don't know yet. Walk the town a bit, then come back."]])
		return
	var opts: Array = []
	for o in list:
		opts.append("%s (%s, %s)" % [place(str(o.dest)), streets(int(o.hops)), clock(float(o.limit))])
	opts.append("Not now")
	var r := rank_name()
	var head := "Rush jobs on the board. Which one?" if r == "" else "Rush jobs for my %s courier! Which one?" % r
	var c: int = await world.ask(["teddy", "happy", head], opts)
	if c < 0 or c >= list.size():
		return
	await world.say_lines([["teddy", "happy", "Gold if you get there with time to spare. And watch out, folks will want what you're carrying!"]])
	begin(list[c])

# ---------------------------------------------------------------- clock
func _physics_process(delta: float) -> void:
	if world == null or not is_instance_valid(world):
		return
	if not active():
		_clear_hud()
		return
	var r = world.room
	if r == null or not is_instance_valid(r) or world.transitioning or world.dialogue_active() or world.is_sim_paused() or r.cutscene:
		return
	var j := job()
	var left := float(j.get("left", 0.0)) - delta
	j["left"] = left
	if left <= 0.0:
		_late()
		return
	var s := int(ceil(left))
	if s != _last_tick_s:
		_last_tick_s = s
		if s <= 10:
			Audio.sfx("countdown_tick", -10.0)
	_show_hud(left)

func _show_hud(left: float) -> void:
	var cur: String = world.hud.timer_label.text
	if cur != "" and not cur.begins_with("PARCEL"):
		return   # another counter (the Cup, a shutter, the lights) has the slot for now
	world.hud.set_timer("PARCEL " + clock(left))
	_hud_shown = true

func _clear_hud() -> void:
	if not _hud_shown:
		return
	_hud_shown = false
	if world and is_instance_valid(world) and world.hud and str(world.hud.timer_label.text).begins_with("PARCEL"):
		world.hud.set_timer("")

func _end_job(counter: String) -> Dictionary:
	var d := data()
	var j := job()
	d.erase("job")
	if counter != "":
		d[counter] = int(d.get(counter, 0)) + 1
	_clear_hud()
	return j

func _late() -> void:
	var j := _end_job("late")
	Quests.fail(QID)
	Audio.sfx("deny")
	if world:
		world.toast("Too late! The parcel for %s missed its window." % place(str(j.get("dest", ""))), UIKit.DANGER)
		world.hud.refresh_objective()

## Knocked out on a run: the parcel is gone.
func on_defeat() -> void:
	if active():
		_end_job("lost")
		Quests.fail(QID)

## A scene takes the evening over (Act IV, the Crown): the parcel is let go of without a penalty and without a mark on the tally.
func call_off() -> void:
	if not active():
		return
	_end_job("")
	GameState.quests[QID]["state"] = "done" if int(GameState.quests[QID].get("times", 0)) > 0 else "inactive"
	Quests.quest_changed.emit(QID)
	if world and is_instance_valid(world):
		world.hud.refresh_objective()

# ---------------------------------------------------------------- streets

static func streets(n: int) -> String:
	return "1 street" if n == 1 else "%d streets" % n

func on_room_enter(room: Node) -> void:
	if not active():
		return
	var j := job()
	var rid: String = room.room_id
	var rd: Dictionary = Content.room(rid)
	if rid == str(j.dest):
		await _drop(room)
		return
	if rd.get("kind", "") != "exterior" or rd.get("safe", false) or rd.get("scene", false) or rid == HOME:
		return
	var seen: Array = j.get("seen", [])
	if rid in seen:
		return
	seen.append(rid)
	j["seen"] = seen
	if randf() < AMBUSH_CHANCE:
		await _ambush(room, 2 + (1 if int(j.hops) >= 5 else 0), "Ambush! They want the parcel.")

func _ambush(room: Node, n: int, text: String) -> bool:
	if not await Story._wait(room, 0.6):
		return false
	if room.cutscene or room.combat_active() or not active() or GameState.quiet_streets():
		return true   # never pile onto a scene or a fight already under way
	var gang := Preview.district_gang(str(Content.room(room.room_id).get("district", "")))
	if gang == "":
		gang = "dogs"
	var kinds: Array = ["brawler", "flanker", "thrower", "weapon"] if GameState.level < 12 else ["brawler", "flanker", "weapon", "blocker", "thrower", "heavy"]
	var t := tier_for(room.room_id)
	var ids: Array = []
	var start := randi() % kinds.size()
	for i in n:
		ids.append({"id": "%s_%s" % [gang, kinds[(start + i) % kinds.size()]], "tier": t})
	world.toast(text, UIKit.DANGER)
	return await Story._fight(room, ids, text, [1, -1])

func _drop(room: Node) -> void:
	var j := job()
	# a fight or scene already in this street comes first; the drop's own ambush follows it
	while Story._valid(room) and active() and (room.cutscene or room.combat_active()):
		await get_tree().physics_frame
	if not Story._valid(room) or not active():
		return
	var ok: bool = await _ambush(room, 3 + (1 if int(j.hops) >= 6 else 0), "They followed you to the drop!")
	if not ok or not active() or not Story._valid(room):
		return
	_deliver()

func _deliver() -> void:
	var j := job()
	var share := float(j.left) / maxf(1.0, float(j.limit))
	var rating := "gold" if share >= GOLD else ("silver" if share >= SILVER else "bronze")
	var reward := pay(int(j.hops), rating)
	var before := rank_name()
	_end_job(rating)
	data()["runs"] = runs() + 1
	Audio.sfx("crowd_cheer", -6.0)
	world.toast("Delivered to %s: %s! (%s left)" % [place(str(j.dest)), rating.to_upper(), clock(float(j.left))], RATING_COL[rating])
	Quests.complete(QID, reward)
	var now := rank_name()
	if now != before:
		for r in RANKS:
			if str(r.name) == now:
				GameState.give_gear(str(r.gear))
				world.toast("Courier rank: %s! Bellwether sends a %s." % [now, Content.item(str(r.gear)).get("name", r.gear)], UIKit.MUSTARD)
				if world.room and world.room.player:
					world.room.player.refresh_stats()
	world.hud.refresh_objective()

# ---------------------------------------------------------------- map
## Streets from `start` to every room, walking through exits and doors (both ways).
static func _hops_from(start: String) -> Dictionary:
	var adj := {}
	for rid in Content.rooms:
		var rd: Dictionary = Content.rooms[rid]
		var ex: Dictionary = rd.get("exits", {})
		for k in ex:
			_link(adj, rid, str(ex[k].get("to", "")))
		for door in rd.get("doors", []):
			_link(adj, rid, str(door.get("to", "")))
	var dist := {start: 0}
	var queue: Array = [start]
	while not queue.is_empty():
		var cur: String = queue.pop_front()
		for nb in adj.get(cur, []):
			if not dist.has(nb):
				dist[nb] = int(dist[cur]) + 1
				queue.append(nb)
	return dist

static func _link(adj: Dictionary, a: String, b: String) -> void:
	if b == "" or not Content.rooms.has(b):
		return
	for p in [[a, b], [b, a]]:
		if not adj.has(p[0]):
			adj[p[0]] = []
		if not p[1] in adj[p[0]]:
			adj[p[0]].append(p[1])
