extends LineStop
## PRIVATE PARTY: behind the pump somebody is sixty-one today. Four of them stand round a trunk with a cake on it. Nico comes nearer, or
## they come to him; one press blows the candle out, and if nobody presses the birthday child does it himself. Full health, one coin, and from
## now on every inspector of this service wears a paper hat (result party: line.gd gives {"hat": "party"} to everybody it sends).

const HAT := "party"
const SHEETS := ["insp_blocker", "insp_brawler", "insp_flanker", "insp_brawler"]
const SPOTS := [[232, 252], [196, 262], [306, 256], [336, 268]]

var guests: Array = []
var cake: Cake = null

func setup() -> void:
	for i in 4:
		var g: NPC = room.spawn_npc("guest_%d" % i, SHEETS[i], at(SPOTS[i][0], SPOTS[i][1]), {"talk": false, "pose": "stand", "facing": 1 if SPOTS[i][0] < 268 else -1})
		g.mode = "still"
		g.wear_hat(HAT)
		guests.append(g)
	cake = Cake.new()
	cake.put(room, at(268, 262), 0)

func play() -> Dictionary:
	if not await until(func(): return s_of(nico) < 372.0, 600) and not alive():
		return {}
	line.open(room, at(290).x)
	for g in guests:
		g.set_meta("cutscene_active", true)
	await line.walk(room, nico, at(304, 303), 130.0, "run")
	if not alive():
		return {}
	nico.facing = -1
	var w: Array = LineProps.words(self, "talk")
	for k in 2:
		room.call_out(guests[0], str(w[k]), 2.0)
		if not await wait(124):
			return {}
	line.close(room)
	await LineProps.thumb(self, short("sx_blow"), 210)
	if not alive():
		return {}
	cake.lit = false
	Audio.sfx("whoosh", -5.0, 0.0, 1.5)
	if not await wait(26):
		return {}
	room.hats_on = true
	nico.wear_hat(HAT)
	line.pose(nico, "cheer")
	Audio.sfx("applause", -2.0)
	LineProps.heal(nico, 1.0)
	for g in guests:
		line.pose(g, "victory")
	Bits.new().put(room, at(268, 262), 20)
	room.call_out(guests[0], str(w[2]), 2.4)
	if not await wait(150):
		return {}
	line.pose(nico, "")
	for g in guests:
		line.pose(g, "")
	room.call_out(guests[0], str(w[3]), 2.6)
	return {"coins": 1, "party": true} if await wait(160) else {}

func clear() -> void:
	line.pose(nico, "")
	if room.cutscene:
		line.close(room)
	room.hats_on = false
	room.dress_player()
	for i in 4:
		line.gone(room, "guest_%d" % i)
	LineProps.sweep(room)

## A lemon cake on a trunk with a cloth, and one candle for all of them.
class Cake extends LineProps.Drawn:
	var lit := true
	func _draw() -> void:
		ellipse(Vector2(0, 0), 26, 7, Color(0.02, 0.01, 0.04, 0.45))
		if not SpriteLib.draw_thing(self, "trunk_b", 0, Vector2.ZERO):
			draw_rect(Rect2(-20, -20, 40, 20), CombatMarks.INK)
			draw_rect(Rect2(-19, -19, 38, 18), Color("4a7050"))
		draw_colored_polygon(PackedVector2Array([Vector2(-22, -22), Vector2(22, -22), Vector2(23, -14), Vector2(14, -11), Vector2(5, -15), Vector2(-5, -11), Vector2(-14, -15), Vector2(-23, -12)]), Color("f4ece0"))
		var pic := SpriteLib.thing("cake_lemon")
		if not pic.is_empty():
			draw_texture_rect(pic.tex, Rect2(-14, -41, 28, 19.2), false, Color(1.25, 1.1, 0.86))
		draw_line(Vector2(0, -40), Vector2(0, -48), Color("e85a5a"), 2.2, true)
		if lit:
			draw_circle(Vector2(0, -50), 13.0 + sin(t * 0.4), Color(1.0, 0.8, 0.35, 0.22), true, -1.0, true)
			draw_circle(Vector2(sin(t * 0.3) * 0.5, -51), 2.6, Color(1.0, 0.9, 0.5), true, -1.0, true)
		elif t % 60 < 40:
			draw_line(Vector2(0, -50), Vector2(3.0 * sin(t * 0.1), -58 - (t % 60) * 0.2), Color(0.9, 0.9, 0.95, 0.4), 1.4, true)

## What comes out of a ticket punch in seventeen years.
class Bits extends LineProps.Drawn:
	const COLS := [Color("f4d060"), Color("e85a5a"), Color("6ac0d0"), Color("f4ece0"), Color("8fd08a")]
	func _draw() -> void:
		for i in 70:
			var a := fposmod(i * 0.618, 1.0)
			var k := clampf((t - i * 0.4) / 130.0, 0.0, 1.0)
			if k <= 0.0 or k >= 1.0:
				continue
			var at := Vector2((a - 0.5) * 260.0 * sqrt(k) + sin(t * 0.08 + i) * 5.0, -50.0 - 110.0 * k * (1.0 - k) * (1.0 + a) + 62.0 * k * k)
			draw_set_transform(at, t * 0.1 + i)
			draw_rect(Rect2(-1.6, -1.0, 3.2, 2.0 + sin(t * 0.3 + i)), Color(COLS[i % 5], minf(1.0, (1.0 - k) * 4.0)))
		draw_set_transform(Vector2.ZERO)
