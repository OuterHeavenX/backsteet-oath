extends LinePlatform
## KETTLE STREET, the platform: they cannot leave it like that. Everybody who falls leaves a stain (kettle_floor.gd), four fire buckets
## stand about and any blow spills them, and an inspector near a stain who has nothing else to do goes and wipes it with his back to
## Nico. The same in Miss Crisp's fight (boss_crisp.gd): the tiles SPOTLESS under her bar go gray with every stain.

const BUCKETS := [Vector2(420, 238), Vector2(660, 326), Vector2(900, 238), Vector2(1130, 322)]
const NEAR := 90.0

var ground: KettleFloor
var buckets: Array = []
var tiles: Tiles = null
var hosts: Array = []            # everybody who works here on a quiet day: [NPC, words, said]
var _down := {}                  # who lies on the floor already
var _t := 0

## Five little tiles under the bar of the guardian.
class Tiles extends Control:
	var hud: HUD
	var dirt := 0
	var _hit := 0.0
	func show_dirt(n: int) -> void:
		if n != dirt:
			_hit = 1.0 if n > dirt else 0.4
			dirt = n
			queue_redraw()
	func _process(delta: float) -> void:
		# in her bar between the name and the percent: above it they would hide whoever stands in front
		position = Vector2(hud.boss_box.position.x + 8.0, hud.boss_box.position.y + 5.0)
		size = Vector2(hud.boss_box.size.x, 12.0)
		if _hit > 0.0:
			_hit = maxf(0.0, _hit - delta * 2.0)
			queue_redraw()
	func _draw() -> void:
		var f := UIKit.font_bold
		var w := f.get_string_size("SPOTLESS", HORIZONTAL_ALIGNMENT_LEFT, -1, 9).x + 5.0 * 13.0 + 6.0
		var x := (size.x - w) * 0.5
		draw_string_outline(f, Vector2(x, 9), "SPOTLESS", HORIZONTAL_ALIGNMENT_LEFT, -1, 9, 4, Color(0.05, 0.03, 0.07, 0.92))
		draw_string(f, Vector2(x, 9), "SPOTLESS", HORIZONTAL_ALIGNMENT_LEFT, -1, 9, UIKit.CREAM if dirt == 0 else Color(0.70, 0.66, 0.70))
		x += w - 5.0 * 13.0
		for i in 5:
			var gray := i >= 5 - dirt
			var r := Rect2(x + 13.0 * i, 0.5, 10.0, 9.0)
			if gray and i == 5 - dirt:
				r = r.grow(_hit * 2.0)
			draw_rect(r.grow(1.2), Color(0.05, 0.03, 0.07, 0.92))
			draw_rect(r, Color(0.34, 0.30, 0.32) if gray else Color(0.97, 0.95, 0.88))
			if not gray:
				draw_line(r.position + Vector2(2, 6), r.position + Vector2(6, 2), Color(1, 1, 1), 1.4)
			else:
				draw_circle(r.get_center(), 2.4, Color(0.20, 0.17, 0.18), true, -1.0, true)

func setup() -> void:
	ground = KettleFloor.of(room)

func rule_on() -> void:
	ground.clean()
	_down.clear()
	for at in BUCKETS:
		_bucket(at)
	if kind in ["guardian", "guard"]:
		tiles = Tiles.new()
		tiles.hud = Story.world.hud
		tiles.mouse_filter = Control.MOUSE_FILTER_IGNORE
		tiles.hud.add_child(tiles)

func rule_off() -> void:
	for b in buckets:
		if is_instance_valid(b):
			b.gone()
	buckets.clear()
	if is_instance_valid(ground):
		ground.clean()
	_no_tiles()

func _no_tiles() -> void:
	if is_instance_valid(tiles):
		tiles.queue_free()
	tiles = null

func _exit_tree() -> void:
	_no_tiles()

func clear() -> void:
	super.clear()
	for h in hosts:
		if is_instance_valid(h[0]):
			room.remove_npc(h[0])
	hosts.clear()

# ---------------------------------------------------------------- buckets
## Small as it is, a fist reaches it as well: it counts as tall as a knee.
func _bucket(at: Vector2) -> void:
	var b := AfterThing.put(room, "bucket", at, {"size": Vector2(16, 30), "color": Color("b8402e"), "deep": 13.0})
	b.on_hit = func(_who): _spill(b)
	room.offer("thing:%d" % b.get_instance_id(), short("sx_tip"), short("sx_tip_label"), b, func(): _spill(b), Vector2(24.0, 20.0))
	buckets.append(b)

func _spill(b: AfterThing) -> void:
	if not is_instance_valid(b) or b.frame == 1:
		return
	b.frame = 1
	b.on_hit = Callable()
	room.withdraw("thing:%d" % b.get_instance_id())
	Audio.sfx("splash", -5.0)
	Audio.sfx("tin_hit", -6.0)
	var way: int = nico.facing if nico != null else 1
	room.spawn_debris("splash", b.position + Vector2(way * 14.0, -4.0))
	ground.puddle(b.position + Vector2(way * 26.0, 5.0))

## The gentlemen bring full ones along: the two that stand furthest from him.
func refill(how_many: int) -> void:
	var dry := buckets.filter(func(b): return is_instance_valid(b) and b.frame == 1)
	dry.sort_custom(func(a, b): return a.position.distance_to(nico.position) > b.position.distance_to(nico.position))
	for b in dry.slice(0, how_many):
		var at: Vector2 = b.position
		buckets.erase(b)
		b.gone()
		_bucket(at)

# ---------------------------------------------------------------- the rule
func rule_tick() -> void:
	_t += 1
	for a in room.actors:
		var id: int = a.get_instance_id()
		if not a.lying:
			_down.erase(id)
		elif not _down.has(id):
			_down[id] = true
			ground.stain(a.position)
			if a == nico and _guardian() != null:
				var words: Array = line.own().crisp.nico_fell
				room.call_out(_guardian(), words[randi() % words.size()], 1.6)
	if is_instance_valid(tiles):
		tiles.show_dirt(mini(ground.count(), 5))
	if _t % 15 == 0:
		_wipers()

func _guardian() -> Boss:
	for a in room.actors:
		if a is Boss and not a.dead and a.team == Actor.TEAM_ENEMY:
			return a
	return null

## Whoever stands near a stain and has nothing better to do. Never all of them at once; the two with mops have come for nothing else.
func _wipers() -> void:
	for s in ground.stains:
		if s.by != null and (not is_instance_valid(s.by) or s.by.dead or (s.by is Enemy and not s.by.is_boss and s.by.errand.is_empty())):
			s.by = null
	var all := standing()
	var busy := all.filter(func(e): return not e.errand.is_empty()).size()
	for e in all:
		var mop: bool = e.has_meta("mop")
		if e.hold or e.token or e.entering or not e.errand.is_empty() or not e.can_act() or e.gang != "insp" or (not mop and busy * 2 >= all.size()):
			continue
		var s := ground.nearest(e.position, func(x): return x.by == null)
		if s.is_empty() or (not mop and s.at.distance_to(e.position) > NEAR):
			continue
		busy += 1
		s.by = e
		var side := -1.0 if e.position.x < s.at.x else 1.0
		var spot: Vector2 = room.clamp_ground(s.at + Vector2(side * 11.0, 1.0))
		e.set_meta("stain", s)
		e.errand = {"kind": "stop", "spots": [[spot.x, spot.y], [spot.x, spot.y], [spot.x, spot.y], [spot.x, spot.y], [spot.x, spot.y], [spot.x, spot.y]],
			"ticks": int(n("wipe_staff", 60.0)), "anim": "wipe" if e.has_pose("wipe") else "pickup", "facing": -int(side)}
		if randf() < 0.4:
			var words: Array = line.own().crisp.staff
			room.call_out(e, words[randi() % words.size()], 1.5)

func n(key: String, fallback: float = 0.0) -> float:
	return line.num("crisp", key, fallback)

func errand(e: Enemy, event: String, _i: int) -> void:
	for k in room.errand_done.keys():                # the next stain is a new one, whatever number it has
		if str(k).begins_with("stop:"):
			room.errand_done.erase(k)
	var s: Dictionary = e.get_meta("stain", {})
	e.remove_meta("stain")
	if s.is_empty():
		return
	s.by = null
	if event == "done" and s in ground.stains:
		ground.wipe(s, 1.0)

## "Gentlemen. The floor.": two with mops come and clean for her. Hit them.
func gentlemen() -> void:
	for side in [1, -1]:
		send("insp_brawler", side, {"hp_mult": n("staff_hp", 0.6)}).set_meta("mop", true)
	refill(2)

func work(e: Enemy, i: int) -> void:
	e.scripted_anim = ["wipe", "look_up", "wipe", "attention", "watch"][i % 5] if e.has_pose("wipe") else ["look_up", "watch", "stand"][i % 3]

# ---------------------------------------------------------------- a quiet day
## Everybody is at work and nobody minds him: two on their knees, one who counts the globes, one asleep under his cap, one with a mop two
## steps behind him who has seen nothing, and Miss Crisp at the one stain she keeps.
func quiet() -> bool:
	ground.clean()
	var barks: Array = line.own().crisp.barks
	_host("insp_brawler", Vector2(1210, 262), "wipe", -1, str(barks[1]))
	_host("insp_blocker", Vector2(1090, 226), "look_up", -1, "")
	_host("insp_heavy", Vector2(973, 226), "sleep", 1, "Zzz.")
	_host("insp_brawler", Vector2(640, 250), "wipe", 1, str(barks[0]))
	_host("insp_flanker", Vector2(470, 226), "look_up", 1, str(line.own().says_more.cleared[1]))
	_host("crisp", Vector2(762, 299), "kneel_still", 1, str(barks[2]))
	return await until(func():
		_greet()
		return nico.position.x < span().x + 60.0, 1800) or alive()

func _host(sheet: String, at: Vector2, pose: String, way: int, words: String) -> void:
	var p: NPC = room.spawn_npc("sx_host_%d" % hosts.size(), sheet, at, {"talk": false, "pose": pose, "facing": way})
	hosts.append([p, words, false])

func _greet() -> void:
	for h in hosts:
		if not h[2] and is_instance_valid(h[0]) and absf(h[0].position.x - nico.position.x) < 64.0:
			h[2] = true
			if h[1] != "":
				room.call_out(h[0], h[1], 1.8)
