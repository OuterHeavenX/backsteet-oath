class_name BrassWhistle
extends Node
## The brass whistle from the prize counter, in the tent and below the sea (Night Calls have their own way with friends, call_twists.gd):
## once an evening or a service, when Nico is low and somebody is still standing there, a friend of this place comes running and stays for
## forty seconds. The part that runs keeps one of these and calls tick() every tick:
##
##   if whistle == null: whistle = BrassWhistle.new(self, "underline")          and at the end of the job: whistle.gone()

const LOW := 0.3
const STAYS := 2400

var part: AfterPart
var place := ""
var used := false
var friends: Array = []              # [actor, who]
var left := 0
var _room: Node = null

func _init(p: AfterPart, where: String) -> void:
	part = p
	place = where
	p.add_child(self)

func _row() -> Dictionary:
	return Content.after.get("calls", {}).get("friends", {}).get(place, {})

func tick(room: Node, busy: bool = false) -> void:
	if room != _room:                    # he does not come along into the next room
		_room = room
		friends = []
	var p: Player = room.player
	if not friends.is_empty():
		left -= 1
		if left <= 0 or p.dead or busy:
			_send_off(room)
		return
	if used or busy or room.cutscene or p.dead or p.hp <= 0 or p.hp >= GameState.max_hp() * LOW or not GameState.has_prize("brass_whistle") or _row().is_empty():
		return
	if room.enemies_alive() <= 0:
		return
	used = true
	Audio.sfx("whistle")
	_come(room)

func _come(room: Node) -> void:
	var side := -1.0 if room.player.position.x < room.cam_x else 1.0
	var x: float = clampf(room.cam_left() - 20.0 if side < 0.0 else room.cam_right() + 20.0, 12.0, room.width - 12.0)
	var row := _row()
	left = STAYS
	for i in row.ally.size():
		var a := Story.spawn_ally(room, str(row.ally[i]), room.clamp_ground(Vector2(x, 262.0 + 34.0 * i)))
		a.facing = int(-side)
		friends.append([a, str(row.ally[i])])
	_say(room, "in")

func _say(room: Node, what: String) -> void:
	for l in _row().get(what, []):
		for f in friends:
			if (f[1] == str(l[0]) or friends.size() == 1) and is_instance_valid(f[0]):
				room.call_out(f[0], str(l[2]), 2.4)
				break

func _send_off(room: Node) -> void:
	_say(room, "out")
	var them := friends
	friends = []
	for f in them:
		if is_instance_valid(f[0]):
			_leave(room, f[0])

func _leave(room: Node, a: Actor) -> void:
	a.set_meta("scripted_freeze", true)
	a.frozen = true
	a.invuln = 99999
	a.team = Actor.TEAM_NEUTRAL
	var side := -1.0 if a.position.x < room.cam_x else 1.0
	if await part.wait(room, 0.5) and is_instance_valid(a):
		await part.walk(room, a, Vector2(clampf(room.cam_left() - 40.0 if side < 0.0 else room.cam_right() + 40.0, -30.0, room.width + 30.0), a.position.y), 130.0)
	if is_instance_valid(a) and is_instance_valid(room) and a.get_parent() != null:
		room.remove_actor(a)

## The evening or the service is over: next time there is breath in it again.
func gone() -> void:
	if is_instance_valid(_room) and _room.is_inside_tree():
		_send_off(_room)
	queue_free()
