class_name AfterThing
extends Prop
## A thing of an evening that stands in the room: a shutter, a breaker, a van, a row of trunks, a bucket. It is drawn from its rendered
## picture (assets/bg2/_things, tools/scenery/things/*.py) or, as long as nobody has painted it, as a plain box of its size with its name on
## it, so that everything can be built and tried before the picture exists. It is sorted by depth like everything else, can be walked
## round, struck (any blow, anything thrown) and used, and it goes with the job (Room.at_rest).
##
##   var van := AfterThing.put(room, "van", Vector2(700, 238), {"size": Vector2(150, 74), "solid": Vector2(140, 20),
##           "hit": func(who): _bang(), "use": ["BANG", "Bang on the van", _bang]})
##   van.frame = 2                         another picture of its strip
##   van.fps = 8.0                         runs through them by itself
##   if not await van.move_to(x, 90.0): return      it slides there, so many units a second; false = it is gone
##   van.gone()
##
## opts: size   what the box measures while the picture is missing, and how tall it is for a blow
##       solid  its footprint on the ground (width, depth): people walk round it; left out = they walk through
##       hit    Callable(who): a blow has struck it, PUNCH, KICK or anything thrown; it shakes by itself
##       deep   how far in front of it and behind it a blow still reaches (12): more for what hangs on the wall
##       use    [word on the button, label, Callable, (reach)]: ACTION near it, see Room.offer; PUNCH and KICK do the same if "hit" is there
##       color frame fps lift (drawn so much above its place) under (another parent than the ground)

var pic := ""
var size := Vector2(30, 24)
var color := Color("8a6a4a")
var frame := 0:
	set(v):
		if v != frame:
			frame = v
			queue_redraw()
var fps := 0.0
var lift := 0.0:
	set(v):
		lift = v
		queue_redraw()
var flip := false:
	set(v):
		flip = v
		queue_redraw()
var _t := 0.0

static func put(r: Node, id: String, at: Vector2, opts: Dictionary = {}) -> AfterThing:
	var t := AfterThing.new()
	t.room = r
	t.type = "thing"
	t.pic = id
	t.position = at
	t.spr = Sprite2D.new()
	t.spr.visible = false
	t.add_child(t.spr)
	var real := SpriteLib.thing(id)
	t.size = opts.get("size", Vector2(real.w, real.h) / float(real.den) if not real.is_empty() else t.size)
	t.footprint = opts.get("solid", Vector2.ZERO)
	t.half_w = maxf(t.size.x * 0.5, 6.0)
	t.depth_r = float(opts.get("deep", maxf(t.footprint.y * 0.5, 12.0)))
	t.color = opts.get("color", t.color)
	t.frame = int(opts.get("frame", 0))
	t.fps = float(opts.get("fps", 0.0))
	t.lift = float(opts.get("lift", 0.0))
	t.on_hit = opts.get("hit", Callable())
	r.props.append(t)
	r.add_thing(t, opts.get("under", null))
	if opts.has("use"):
		var u: Array = opts.use
		r.offer("thing:%d" % t.get_instance_id(), str(u[0]), str(u[1]), t, u[2], u[3] if u.size() > 3 else Vector2(t.half_w + 14.0, 26.0))
	return t

## It is not wanted any more.
func gone() -> void:
	broken = true
	if is_instance_valid(room):
		room.withdraw("thing:%d" % get_instance_id())
		room.props.erase(self)
		room.remove_thing(self)

func _exit_tree() -> void:
	if is_instance_valid(room):
		room.props.erase(self)

## Slides over the ground to `x` (and `y`). It stands still in pauses. False = it was taken away on the way.
func move_to(x: float, speed: float, y: float = INF) -> bool:
	var to := Vector2(x, y if y != INF else position.y)
	while is_inside_tree() and not broken and position.distance_to(to) > 0.5:
		if not get_tree().paused:
			position = position.move_toward(to, speed / 60.0)
		await get_tree().physics_frame
	return is_inside_tree() and not broken

func cur_height() -> float:
	return size.y

func new_light() -> void:
	queue_redraw()

func label() -> String:
	return pic.replace("_", " ").capitalize()

## Called by the room in every tick of the fight, like every thing in it.
func tick() -> void:
	pass

func _physics_process(d: float) -> void:
	if shake_t > 0:
		shake_t -= 1
		queue_redraw()
	if fps > 0.0:
		_t += d * fps
		frame = int(_t)

func _draw() -> void:
	var at := Vector2((1.0 if shake_t % 2 == 0 else -1.0) if shake_t > 0 else 0.0, -lift)
	draw_set_transform(Vector2.ZERO, 0.0, Vector2(-1.0 if flip else 1.0, 1.0))
	if pic == "" or SpriteLib.draw_thing(self, pic, frame, at):
		return
	var box := Rect2(at + Vector2(-size.x * 0.5, -size.y), size)
	draw_rect(box.grow(1.0), Color("1a1226"))
	draw_rect(box, color)
	draw_rect(Rect2(box.position, Vector2(size.x, minf(4.0, size.y))), color.lightened(0.25))
	draw_set_transform(Vector2.ZERO)
	draw_string(ThemeDB.fallback_font, box.position + Vector2(2, minf(12.0, size.y - 2.0)), pic, HORIZONTAL_ALIGNMENT_LEFT, maxf(size.x - 4.0, 20.0), 7, Color.WHITE)
