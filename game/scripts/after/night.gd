class_name Night
extends RefCounted
## Between midnight and three (docs/AFTER_HOURS.md, The night of the calls): the streets are painted by day and at dusk, so night falls
## over them. It gets lighter with every lamp he has lit. In a dark district he fights in the cone of one streetlight; the same
## street with all its lamps is warm from end to end. Nobody says so.
##
##   Night.begin()               before the street is loaded: a street with a picture of its own for the night (a mood with
##                               requires="night" in tools/scenery) is loaded with that one
##   Night.fall(room)            while the screen is black; the share of lamps decides how dark
##   Night.level(room, 0.3)      a blackout: this much light is left
##   Night.lift(room)            everything back, while the screen is black

const COLD := Color(0.55, 0.70, 1.25)
const WARM := Color(0.80, 0.84, 1.10)
const LAMP := Color(1.0, 0.78, 0.48)

static func rule(room: Node) -> Dictionary:
	return Content.after.get("lamps", {}).get("night", {}).get(str(room.district), {})

## 0 to 1: how many lamps of this district burn.
static func share(room: Node) -> float:
	if After.lamps == null:
		return 0.0
	var n: Array = After.lamps.of(str(room.district))
	return float(n[0]) / n[1] if n[1] > 0 else 0.0

static func begin() -> void:
	GameState.night = true

static func fall(room: Node, k: float = -1.0) -> void:
	if room == null or room.vis == null or room.has_meta("night"):
		return
	begin()
	room.vis.refresh_state(0.01)
	if k < 0.0:
		k = share(room)
	var r := rule(room)
	var drawn: bool = room.vis.mood == "night"         # this street has a night of its own: nothing to tint, a little less light with few lamps
	var span: Array = r.get("drawn", [0.72, 1.0]) if drawn else r.get("light", [0.54, 0.82])
	var cold := Color(str(r.cold)) * float(r.get("over", 1.0)) if r.has("cold") else COLD
	var how := 0.25 * (1.0 - k) if drawn else float(r.get("tint", 1.0))
	var glows: Array = room.vis.glows.map(func(g): return g.energy)
	room.set_meta("night", {"glows": glows, "modulate": room.modulate, "ground": -1.0})
	var c := cold.lerp(WARM, k)
	room.modulate = Color.WHITE.lerp(Color(c.r, c.g, c.b), how)
	room.vis.set_darkness(lerpf(float(span[0]), float(span[1]), k), 0.01)
	for g in room.vis.glows:
		g.energy = float(g.energy) * 1.5
	room.vis.add_follow_light(room.player, 110.0, LAMP, 0.34 - 0.2 * k, Vector2(40, -8), true)
	var s := strings(room)
	if s != null:
		room.get_meta("night")["ground"] = s.ground
		s.strength(0.42)

static func strings(room: Node) -> LampStrings:
	for c in room.get_children():
		if c is LampStrings:
			return c
	return null

static func level(room: Node, k: float, secs: float = 0.4) -> void:
	room.vis.set_darkness(k, secs)

static func lift(room: Node) -> void:
	GameState.night = false
	if room == null or not is_instance_valid(room) or not room.has_meta("night"):
		return
	var was: Dictionary = room.get_meta("night")
	room.remove_meta("night")
	for g in room.vis.glows.duplicate():
		if g.get("follow") == room.player and g.get("ground", false) and g.color == LAMP:
			g.spr.queue_free()
			room.vis.glows.erase(g)
	for i in mini(was.glows.size(), room.vis.glows.size()):
		room.vis.glows[i].energy = was.glows[i]
	room.vis.set_darkness(1.0, 0.01)
	room.modulate = was.modulate
	var s := strings(room)
	if s != null and float(was.ground) >= 0.0:
		s.share(-1.0)
		s.strength(was.ground)
	room.vis.refresh_state(0.01)
