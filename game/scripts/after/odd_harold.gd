extends OddCall
## SOMETHING IN HIS THROAT (once): Harold in his glass case. Four knocks, four things in the tray, and the last is a card that has waited
## nine years.

const CASE := Vector2(930, 224)
const STAND := Vector2(900, 236)          # beside it: one wants to see the tray
const TRAY := Vector2(930, 206)

var _fell: Array = []                # [what, age]

func dress() -> void:
	OddThings.draw(room, CASE + Vector2(0, 0.6), _tray, {"live": true})

func play() -> bool:
	if not await go(STAND):
		return false
	nico.facing = 1
	_says(row.meet[0][2])
	if not await wait(50) or not await press(k.short("odd knock"), STAND, 4, _knock, 70):
		return false
	if not await wait(130):
		return false
	finished()
	if not await say(row.card_lines) or not await press(k.short("odd read"), STAND):
		return false
	nico.calm["pose"] = "phone"
	Audio.sfx("phone_click")
	if not await wait(40) or not await say(row.read):
		return false
	nico.calm["pose"] = "stroll"
	if GameState.has_flag("nc_odd_glove"):
		return await wait(40) and await say(row.known)
	return await wait(30)

func _says(text: String) -> void:
	bub(Vector2(CASE.x, 128), text, false)
	for p in room.props:
		if is_instance_valid(p) and p.type == "harold" and p.spr != null:
			p.shake_t = 6

func _knock(i: int) -> void:
	Audio.sfx("knock", -2.0) if i == 0 else Audio.sfx("weapon_hit_blunt", -10.0)
	room.shake(2)
	_fell.append([i, 0])
	_says(row.out[i])
	if i == 1:                           # four dimes; the till knows no half dollars
		GameState.add_cash(1)
		room.float_text(TRAY + Vector2(22, -10), "+$0.40", Color(0.7, 1.0, 0.6))

func _tray(n: CanvasItem) -> void:
	for f in _fell:
		var i: int = f[0]
		f[1] += 1
		var t: float = minf(f[1] / 16.0, 1.0)
		var at := Vector2([-13.0, -5.0, 4.0, 11.0][i], -48.0 + 30.0 * t * t - (sin(clampf((f[1] - 16) / 12.0, 0.0, 1.0) * PI) * 5.0))
		if SpriteLib.has_thing("harold_bits"):               # out of the slot, a hop, and down on the ledge under it
			var lies := Vector2([-11.0, -4.7, 1.0, 6.8][i], -3.6 - [2.9, 2.6, 3.7, 3.7][i])
			var hop := sin(clampf((f[1] - 16) / 12.0, 0.0, 1.0) * PI) * 3.0
			n.draw_set_transform(Vector2(lerpf(-1.0, lies.x, t), lerpf(-13.0, lies.y, t * t) - sin(t * PI) * 5.0 - hop), 0.0, Vector2.ONE * 0.8 * lerpf(0.5, 1.0, minf(1.0, t * 2.5)))
			SpriteLib.draw_thing(n, "harold_bits", i)
			n.draw_set_transform(Vector2.ZERO)
			continue
		match i:
			0:
				OddThings.ink_dot(n, at, 3.0, Color("4a78c8"))
				for p in [Vector2(-1, 0), Vector2(1, 0)]:
					n.draw_circle(at + p, 0.6, CombatMarks.INK)
			1:
				for j in 4:
					OddThings.ink_dot(n, at + Vector2(-2 + (j % 2) * 4, -j * 1.6), 2.0, Color("d8dce8"))
			2:
				OddThings.ink_box(n, Rect2(at - Vector2(2, 3), Vector2(4, 4)), Color("fbf6e6"))
				n.draw_colored_polygon(PackedVector2Array([at + Vector2(-2, 1), at + Vector2(0, 1), at + Vector2(-1, 4)]), Color("fbf6e6"))
				n.draw_colored_polygon(PackedVector2Array([at + Vector2(0, 1), at + Vector2(2, 1), at + Vector2(1, 4)]), Color("fbf6e6"))
			3:
				OddThings.ink_box(n, Rect2(at - Vector2(5, 7), Vector2(11, 8)), Color("ecd27a"))
				n.draw_line(at + Vector2(-3, -4), at + Vector2(4, -4), Color("8a6a3a"), 1.0)
