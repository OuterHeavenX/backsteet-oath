class_name Pennies
extends Node2D
## The Bore: somebody has put a penny into the bolt hole of every ring, one for each day of digging (docs/after_hours/3_line.md). They
## glint one after the other as Nico walks past, each once per pass. One of them is a trouser button; it does not glint.
##
##   Pennies.hang(room)           once per visit of the tunnel

const ROOM := "sx_bore"
const Y := 150.0
const AT := [156, 180, 588, 636, 660, 684, 708, 756, 780, 852, 876, 900, 924, 948, 1140, 1164, 1188, 1236, 1404, 1428, 1572, 1692, 1716, 1836]
const NEAR := 60.0
const LONG := 14                    # ticks of one glint

var room: Node
var _left: Array = []               # ticks each still glints
var _seen: Array = []               # he has not been away from it since it glinted
var _tex: Texture2D

static func hang(r: Node) -> Pennies:
	if r.room_id != ROOM:
		return null
	for c in r.get_children():
		if c is Pennies:
			return c
	var p := Pennies.new()
	p.room = r
	r.add_child(p)
	return p

func _ready() -> void:
	z_index = -14                   # on the wall, behind everybody
	material = RoomVisuals.veil_material()
	_tex = SpriteLib.tex("res://assets/fx2/glow_soft_premul.png")
	_left.resize(AT.size())
	_left.fill(0)
	_seen.resize(AT.size())
	_seen.fill(false)

func _physics_process(_d: float) -> void:
	var p: Node2D = room.player if is_instance_valid(room) else null
	if p == null or _tex == null:
		return
	var moving := false
	for i in AT.size():
		var far := absf(p.position.x - AT[i])
		if _left[i] > 0:
			_left[i] -= 1
			moving = true
		elif not _seen[i] and far < NEAR:
			_seen[i] = true
			_left[i] = LONG
			moving = true
			if not room.combat_active():
				Audio.sfx("coin", -31.0, 0.25)
		elif _seen[i] and far > NEAR * 1.6:
			_seen[i] = false
	if moving:
		queue_redraw()

func _draw() -> void:
	for i in AT.size():
		if _left[i] <= 0:
			continue
		var k := sin(PI * _left[i] / float(LONG))
		var at := Vector2(AT[i] - 1.0, Y - 1.5)
		_star(at, 5.0 + 3.0 * k, 0.9, k)
		_star(at, 0.9, 4.0 + 2.0 * k, k)
		_star(at, 4.0, 4.0, 0.55 * k)

func _star(at: Vector2, rx: float, ry: float, k: float) -> void:
	draw_texture_rect(_tex, Rect2(at - Vector2(rx, ry), Vector2(rx, ry) * 2.0), false, Color(1.0 * k, 0.86 * k, 0.62 * k, 0.5 * k))
