class_name AfterStand
extends Prop
## A thing of a call that wears one of the props' own pictures (assets/props2): the crate they play cards on, the barrel somebody hides
## behind. Like AfterThing it is sorted by depth, walked round, struck, and it goes with the call (Room.at_rest).
##
##   AfterStand.put(room, "crate", at, {"contents": {"cash": 8}})      can be lifted, thrown and broken, as every crate
##   AfterStand.put(room, "barrel", at, {"hit": func(who): _look(0)})  only answers a blow
##   AfterStand.settle(node, room, at, size, hit)                      the same for an AfterThing with a drawing of its own

static func put(r: Node, kind: String, at: Vector2, opts: Dictionary = {}) -> AfterStand:
	var s := AfterStand.new()
	s.setup(r, kind, at, 900 + r.props.size(), opts.get("contents", {}))
	if opts.has("hit"):
		s.on_hit = opts.hit
		s.breakable = false
		s.liftable = false
	r.props.append(s)
	r.add_thing(s)
	return s

static func settle(t: AfterThing, r: Node, at: Vector2, box: Vector2, hit: Callable = Callable()) -> AfterThing:
	t.room = r
	t.type = "thing"
	t.position = at
	t.size = box
	t.spr = Sprite2D.new()
	t.spr.visible = false
	t.add_child(t.spr)
	t.half_w = maxf(box.x * 0.5, 6.0)
	t.depth_r = 10.0
	t.on_hit = hit
	r.props.append(t)
	r.add_thing(t)
	return t

func tick() -> void:
	pass

func _exit_tree() -> void:
	if is_instance_valid(room):
		room.props.erase(self)
		room.things.erase(self)
