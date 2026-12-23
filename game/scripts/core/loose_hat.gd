class_name LooseHat
extends Node2D
## A hat without a head: it flies off somebody (Actor.lose_hat) or out of a box, turns over in the air, bounces once, lies in the street
## for a while and fades. The room ticks it (Room.add_thing), so it holds its breath with everybody else.
##
##   var h := LooseHat.fly(room, "bowler", from, 40.0, Vector2(120, 20), 180.0)
##   await h.landed

signal landed

var room: Node
var hat := ""
var z := 0.0
var v := Vector2.ZERO
var vz := 0.0
var turn := 0.0
var lies := 600                  # ticks it stays on the ground, -1 = until somebody takes it away
var down := false
var pic: Sprite2D
var shade: Sprite2D

static func fly(r: Node, id: String, from: Vector2, height: float, speed: Vector2, up: float = 170.0, stay: int = 600) -> LooseHat:
	var info := SpriteLib.hat(id)
	if r == null or info.is_empty():
		return null
	var h := LooseHat.new()
	h.room = r
	h.hat = id
	h.z = height
	h.v = speed
	h.vz = up
	h.lies = stay
	h.turn = signf(speed.x) * randf_range(0.10, 0.18)
	h.position = from
	h.shade = Sprite2D.new()
	h.shade.texture = Actor._shadow_tex()
	h.shade.scale = Vector2(0.42, 0.42) * Actor._shadow_scale
	h.add_child(h.shade)
	h.pic = Sprite2D.new()
	h.pic.texture = info.texture
	h.pic.scale = Vector2(0.5, 0.5)      # the pictures have two texels to a unit, on a head as well
	h.add_child(h.pic)
	r.add_thing(h)
	h._show()
	return h

func tick() -> void:
	if down:
		if lies > 0:
			lies -= 1
			modulate.a = clampf(lies / 60.0, 0.0, 1.0)
			if lies == 0:
				room.remove_thing(self)
		return
	vz -= 620.0 * Actor.DT
	z += vz * Actor.DT
	position.x = clampf(position.x + v.x * Actor.DT, 10.0, room.width - 10.0)
	position.y = clampf(position.y + v.y * Actor.DT, room.walk_top + 2.0, room.walk_bot - 2.0)
	pic.rotation += turn
	if z <= 0.0 and vz < 0.0:
		z = 0.0
		if vz < -110.0:              # one small hop, then it lies the way hats lie
			vz = -vz * 0.32
			v *= 0.4
			turn *= 0.4
		else:
			down = true
			pic.rotation = 0.0
			landed.emit()
	_show()

func _show() -> void:
	var h := float(pic.texture.get_height()) * 0.5 * pic.scale.y
	pic.position = Vector2(0, -z - h + 2.0)
	shade.modulate.a = clampf(1.0 - z / 160.0, 0.2, 1.0)
	if room.has_method("light_at"):
		pic.modulate = room.light_at(position)
