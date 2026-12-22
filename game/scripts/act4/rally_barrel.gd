extends Projectile
## The barrel of Birdie Strand's game of catch. It decides nothing by itself: it rolls in, lies in somebody's hands, flies
## along its lane or comes down in a high arc. Who catches it and whom it floors is up to boss_birdie.gd.

enum { ROLL, HELD, FLY, ARC }

var mode := ROLL
var lane := 0.0              # the y it flies along
var speed := 0.0             # units per second
var dir := 1
var left := 0                # ticks until it arrives (ROLL, ARC)
var goal := Vector2.ZERO
var holder: Actor
var tall := 24.0             # height of the picture in units

func place(r: Node, at: Vector2) -> void:
	room = r
	weapon_id = "crate"          # breaks like one
	position = at
	var info := SpriteLib.prop_info("barrel")
	shadow = Sprite2D.new()
	shadow.texture = Actor._shadow_tex()
	shadow.scale = Vector2(0.7, 0.7) * Actor._shadow_scale
	add_child(shadow)
	spr = Sprite2D.new()
	spr.texture = info.texture
	var k: float = float(info.scale) if not info.scale is Vector2 else float(info.scale.y)
	spr.scale = Vector2(k, k)
	tall = info.texture.get_height() * k
	add_child(spr)
	room.world_node.add_child(self)
	room.projectiles.append(self)
	_show()

## Rolls along the floor and arrives after `ticks`.
func roll(to: Vector2, ticks: int) -> void:
	mode = ROLL
	goal = to
	left = ticks
	z = 0.0

func hold(who: Actor) -> void:
	_let_go()
	mode = HELD
	holder = who
	if who is Boss:
		who.overhead = tall - 4.0

## A strong woman who stands there with a barrel over her head has her arms up there too.
func _arms_up() -> void:
	var still: bool = holder.state in ["idle", "cutscene", "talk"] and holder.vel.length() < 8.0
	if still and holder.scripted_anim == "" and holder.has_pose("hold"):
		holder.scripted_anim = "hold"
	elif not still and holder.scripted_anim == "hold":
		holder.scripted_anim = ""

func _let_go() -> void:
	if is_instance_valid(holder):
		holder.overhead = 0.0
		if holder.scripted_anim == "hold":
			holder.scripted_anim = ""
	holder = null

## Out of the hands and down the lane, a little above the boards.
func fly(way: int, along: float, v: float) -> void:
	mode = FLY
	dir = way
	lane = along
	speed = v
	_let_go()

## High through the air: `ticks` later it is `height` over that spot, on its way down.
func arc(to: Vector2, height: float, ticks: int) -> void:
	mode = ARC
	goal = to
	left = ticks
	_let_go()
	var s := ticks * Actor.DT
	vz = (height - z) / s + 0.5 * Actor.GRAVITY * s

func tick() -> void:
	if done:
		return
	life += 1
	match mode:
		ROLL:
			if left > 0:
				var d := (goal - position) / float(left)
				position += d
				spr.rotation += signf(d.x if absf(d.x) > 0.2 else 1.0) * 0.2
				left -= 1
		HELD:
			if not is_instance_valid(holder):
				smash()
				return
			# over the head of a strong woman, before the chest of a courier
			var strong := holder is Boss
			position = holder.position + Vector2(holder.facing * (3.0 if strong else 15.0), 1.0)
			z = holder.z + (holder.height * 0.94 if strong else 15.0)
			if strong:
				_arms_up()
			spr.rotation = lerpf(spr.rotation, 0.0, 0.3)
		FLY:
			position.x += dir * speed * Actor.DT
			position.y = move_toward(position.y, lane, 2.4)
			z = move_toward(z, 16.0, 2.2)
			spr.rotation += dir * (0.10 + speed * 0.0007)
		ARC:
			position += (goal - position) / float(maxi(left, 1))
			vz -= Actor.GRAVITY * Actor.DT
			z = maxf(z + vz * Actor.DT, 0.0)
			spr.rotation += 0.14
			left -= 1
	_show()

func _show() -> void:
	spr.position = Vector2(0, -z - tall * 0.5)

func smash() -> void:
	if done:
		return
	_let_go()
	Audio.sfx("crate_break")
	room.spawn_debris("debris_wood", Vector2(position.x, position.y - z - tall * 0.4))
	finish()

## Whoever takes it away takes it out of her hands too.
func _exit_tree() -> void:
	_let_go()
