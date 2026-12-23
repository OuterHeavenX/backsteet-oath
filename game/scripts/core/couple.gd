class_name Couple
extends Actor
## Two people in one picture: a slow dance, a hug, a kiss. Arms that really lie round each other cannot be put together
## from two sprites, so such a moment is drawn as a whole (tools/art2/chars/pair.py, assets/sprites/chars/pair_<a>_<b>).
## Room.pair_start() lets a couple stand in for two actors, Room.pair_end() brings the two back. They stay in the room
## the whole time, only unseen, and go wherever the couple goes: the camera, a speech bubble and the talk gestures still
## find them.

var one: Actor               # the two it stands for, in the order of the picture's name
var two: Actor
var one_left := true         # on which side "one" is: that stays the same when the couple changes what they do
var side := 1                # -1: the picture is mirrored
var _stood: Array = []       # where each of them stood, from the middle of the couple: how far apart they are afterwards
var _step := 0               # ticks until the two have come together (or, once `leaving`, are apart again)
var leaving := false
var live := false           # begun while the player had control: the end of a cutscene does not part them
var live_pose := ""         # what a live couple does again when the conversation that changed it is over
const APART := 40.0         # whoever came from further away than this stays near when the two let go
const IN_THE_PICTURE := {"georgina_coat": "georgina"}      # a sheet in other clothes: under this name a couple is drawn

## The picture of these two in what they are wearing now ("" when nobody has drawn one).
static func picture_of(a: Actor, b: Actor) -> String:
	var id := "pair_%s_%s" % [IN_THE_PICTURE.get(a.char_id, a.char_id), IN_THE_PICTURE.get(b.char_id, b.char_id)]
	return id if SpriteLib.has_sheet(id) else ""

func join(r: Node, a: Actor, b: Actor, pose: String, at: Vector2) -> void:
	room = r
	one = a
	two = b
	team = TEAM_NEUTRAL
	position = at if at != Vector2.INF else (a.position + b.position) * 0.5
	setup_visual(picture_of(a, b))
	height = float(sheet.get("height", height))
	shadow_w = 1.5
	one_left = a.position.x < b.position.x if absf(a.position.x - b.position.x) > 1.0 else a.facing > 0
	_stood = [(a.position - position).limit_length(APART), (b.position - position).limit_length(APART)]
	_choose(pose)
	_walk_ticks([spot(0), spot(1)])
	_update_visual()

## Changes what they do ("dance", "hug", "kiss", "shoulder", "forehead"). Each of them stays on their own side.
func show_pose(pose: String) -> void:
	_choose(pose)
	_update_visual()

func _choose(pose: String) -> void:
	scripted_anim = pose
	var s := _spots()
	side = 1 if one_left == (s.x < s.y) else -1

## Turns the couple round where it stands: the picture is mirrored and the two have changed places.
func turn() -> void:
	one_left = not one_left
	_stood = [_mirrored(_stood[0]), _mirrored(_stood[1])]
	show_pose(scripted_anim)

static func _mirrored(v: Vector2) -> Vector2:
	return Vector2(-v.x, v.y)

## Where the two are in the picture, left or right of its middle (units, not mirrored).
func _spots() -> Vector2:
	return SpriteLib.anim_def(sheet, scripted_anim).get("spots", Vector2(-11, 11))

## The ground point of the first (0) or the second (1) of the two.
func spot(i: int) -> Vector2:
	return position + Vector2(_spots()[i] * side, 0.0)

func has(a: Actor) -> bool:
	return a != null and (a == one or a == two)

func is_hittable() -> bool:
	return false

func _seen(couple_seen: bool) -> void:
	visible = couple_seen
	for a in [one, two]:
		if is_instance_valid(a):
			a.visible = not couple_seen
			a.stepping = not couple_seen and _step > 0

## Nobody jumps into the picture or out of it: the last bit of the way is a quick step.
func _walk_ticks(goals: Array) -> void:
	var far := 0.0
	var who := [one, two]
	for i in 2:
		if is_instance_valid(who[i]):
			far = maxf(far, who[i].position.distance_to(goals[i]))
	_step = 0 if far < 0.5 else clampi(int(far / 1.4), 4, 45)      # at a walk (84 units a second), and never longer than 0.75 s
	_seen(false)
	if _step == 0:
		_arrived()

func _arrived() -> void:
	if leaving:
		_seen(false)
		if is_inside_tree():
			room.remove_actor(self)
		return
	anim = ""            # the picture starts with its first drawing
	_seen(true)

func _update_visual() -> void:
	var who := [one, two]
	if not leaving and not (is_instance_valid(one) and is_instance_valid(two)):
		room.pair_end(true)      # one of them is gone: the other one is not left behind unseen
		return
	facing = side        # which way it looks is decided by who stands where, not by where it is going
	super._update_visual()
	var s := _spots()
	for i in 2:
		if not is_instance_valid(who[i]):
			continue
		var a: Actor = who[i]
		var goal: Vector2 = position + _stood[i] if leaving else spot(i)
		a.position = a.position.lerp(goal, 1.0 / float(_step)) if _step > 1 else goal
		if not leaving:
			# whoever is on the right looks left; on a bench (the first one sits on the right) both look the same way
			a.facing = side if i == 0 or s.x > s.y else -side
	if _step > 0:
		_step -= 1
		if _step == 0:
			_arrived()

## The two let go of each other and are as far apart as before, wherever the couple has gone meanwhile.
func part(at_once: bool) -> void:
	leaving = true
	if at_once:
		_step = 0
		_update_visual()
		_arrived()
	else:
		_walk_ticks([position + _stood[0], position + _stood[1]])
