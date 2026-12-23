class_name Armful
extends RefCounted
## One thing that goes from arm to ground and back: a cake, a clock, Lou's stool. In Nico's arms it is a weapon with the key "gentle"
## (see Player.gentle), drawn from its picture "carry_<x>" or "haul_<x>"; on the ground it is an AfterThing.
##
##   var arm := Armful.new(kind, "carry_cake", "carry_cake", Vector2(30, 40))
##   arm.take()                      into his arms; ACTION sets it down
##   arm.put_down(at, lift)          it stands there; lift = the height of a bench
##   arm.tick()                      every tick: notices that he has lost it
##   arm.frame = 2                   another picture of the strip, wherever it is
##   arm.fell / arm.set_down         Callables: he has gone down with it; he has set it down himself

var kind: CallKind
var weapon := ""                     # its line in the table "weapons"
var pic := ""
var size := Vector2(30, 40)
var color := Color("c98f5a")
var held := false
var thing: AfterThing = null         # while it stands somewhere
var fell := Callable()
var set_down := Callable()
var hit := Callable()                # somebody strikes it where it stands
var word := "SET DOWN"
var frame := 0:
	set(v):
		frame = v
		if is_instance_valid(thing):
			thing.frame = v
		if is_instance_valid(_pic):
			_pic.frame = v
			_pic.queue_redraw()
var _pic: Pic
static var _nothing: ImageTexture

func _init(k: CallKind, w: String, p: String, s: Vector2) -> void:
	kind = k
	weapon = w
	pic = p
	size = s

func take() -> void:
	var p := kind.nico
	if p == null:
		return
	if is_instance_valid(thing):
		thing.gone()
	thing = null
	if p.held != "":
		p.drop_weapon()
	p.equip_weapon(weapon)
	if _nothing == null:
		_nothing = ImageTexture.create_from_image(Image.create(2, 2, false, Image.FORMAT_RGBA8))
	p.weapon_spr.texture = _nothing
	p.weapon_spr.scale = Vector2.ONE
	_drop_pic()
	_pic = Pic.new()
	_pic.pic = pic
	_pic.size = size
	_pic.color = color
	_pic.frame = frame
	p.weapon_spr.add_child(_pic)
	held = true
	kind.room.offer("armful", word, "Set it down", p, _by_hand, Vector2(9999, 9999))

func _by_hand() -> void:
	var p := kind.nico
	if p == null or p.state in ["knockdown", "getup", "hurt"]:
		return
	Audio.sfx("land", -8.0)
	put_down(kind.room.clamp_ground(p.position + Vector2(p.facing * 16.0, 2.0)))
	if set_down.is_valid():
		set_down.call()

func _empty() -> void:
	held = false
	_drop_pic()
	if kind.room != null:
		kind.room.withdraw("armful")
	var p := kind.nico
	if p != null and p.held == weapon:
		p.held = ""
		p.weapon_spr.visible = false
		if p.state in ["carry", "guard"]:
			p.set_state("idle")

func _drop_pic() -> void:
	if is_instance_valid(_pic):
		_pic.queue_free()
	_pic = null

func put_down(at: Vector2, lift: float = 0.0) -> void:
	_empty()
	if is_instance_valid(thing):
		thing.gone()
	thing = AfterThing.put(kind.room, pic, at, {"size": size, "color": color, "frame": frame, "lift": lift, "deep": 22.0, "hit": hit})

func tick() -> void:
	var p := kind.nico
	if not held or p == null or p.held == weapon:
		return
	var at := p.position
	for q in kind.room.pickups.duplicate():
		if q.kind == "weapon" and q.weapon_id == weapon:
			at = q.position
			kind.room.remove_pickup(q)
	put_down(kind.room.clamp_ground(at))
	if fell.is_valid():
		fell.call()

## It is nowhere any more.
func gone() -> void:
	_empty()
	if is_instance_valid(thing):
		thing.gone()
	thing = null

## The picture over his head, its foot where his hands are.
class Pic extends Node2D:
	var pic := ""
	var size := Vector2(30, 40)
	var color := Color.WHITE
	var frame := 0

	func _draw() -> void:
		if SpriteLib.draw_thing(self, pic, frame):
			return
		var box := Rect2(-size.x * 0.5, -size.y, size.x, size.y)
		draw_rect(box.grow(1.0), Color("1a1226"))
		draw_rect(box, color)
		draw_string(ThemeDB.fallback_font, box.position + Vector2(2, 10), pic, HORIZONTAL_ALIGNMENT_LEFT, maxf(size.x - 4.0, 20.0), 7, Color.WHITE)
