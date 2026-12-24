extends Node
## Story director: objectives, cutscenes, room events, boss fights, NPC conversations,
## followers (Biscuit, Mr. Hollis, Jett), the Alley Cat Cup and the ending.
## Cutscenes are coroutines; they bail out safely if the room changes underneath them.

var world: Node
var credits_return := "title"
var busy := false
var cup_timer := 0.0
var cup_round := 0
var cup_room: Node = null
var held_weapon_for_cup := ""
var ladder_active := false
var ladder_lost := false

const TOKENS := ["punch", "kick", "jump", "guard", "interact", "run", "status", "pause"]

func _ready() -> void:
	process_mode = Node.PROCESS_MODE_PAUSABLE

# ---------------------------------------------------------------- text helpers
func format_text(s: String) -> String:
	if not "{" in s:
		return s
	for t in TOKENS:
		s = s.replace("{" + t + "}", InputPrompts.tag(t))
	s = s.replace("{move}", InputPrompts.move_label())
	if "{told}" in s:       # Act IV: how long he took to tell her
		var t := int(float(GameState.stats.get("a4_told", 0.0)))
		s = s.replace("{told}", "%d:%02d" % [t / 60, t % 60])
	return After.fill(s) if "{" in s else s

func objective_text() -> String:
	if GameState.has_flag("a4_evening") and not GameState.has_flag("act4_done"):
		return "Walk her west."
	if Courier.active():
		return "Rush job: get the parcel to %s." % Courier.place(str(Courier.job().dest))
	var evening := After.objective()
	if evening != "":
		return format_text(evening)
	var t := _of_stage("objectives")
	return format_text(t if t != "" else "Explore Bellwether.")

func objective_detail() -> String:
	return format_text(_of_stage("details"))

## A stage with several steps has more texts under "<stage> <flag>", or "<stage> @<room>" for as long as he is in that room; the last
## one that applies counts.
func _of_stage(table: String) -> String:
	var texts: Dictionary = Content.story.get(table, {})
	var out := str(texts.get(GameState.stage, ""))
	for k in texts:
		if not str(k).begins_with(GameState.stage + " "):
			continue
		var when := str(k).get_slice(" ", 1)
		if GameState.room == when.trim_prefix("@") if when.begins_with("@") else GameState.has_flag(when):
			out = str(texts[k])
	return out

func new_game() -> void:
	GameState.stage = "intro"
	busy = false

func _valid(room) -> bool:
	return room != null and is_instance_valid(room) and room.is_inside_tree() and world != null and is_instance_valid(world) and world.room == room

func _wait(room, sec: float) -> bool:
	var t := get_tree().create_timer(sec, false)
	await t.timeout
	return _valid(room)

signal over_for_good         # nobody ever emits it: a scene that waits for it has ended

## A scene ends with its room. If the room has changed while they talked (the way out was already taken when the scene began, and
## on the web the next district may be a long time coming), nothing after this line may run: it would call people of a street that
## no longer exists, and an exported game, with no debugger to catch it, does not survive that. The same when he has been beaten
## meanwhile (a friend or a bottle in the air won the fight without him): nobody speaks over the defeat menu.
func _say(id: String) -> void:
	if not is_instance_valid(world):
		return
	if world.room == null or world.defeated:       # null, between two rooms: an open question has just been closed, and this was to be the reply
		await over_for_good
	var here: int = world.room.get_instance_id()
	await world.say(id)
	if not is_instance_valid(world) or world.room == null or world.room.get_instance_id() != here:
		await over_for_good

## A conversation in parts, because something happens in between: its lines from `from` up to, not including, `to`. False when somebody
## pressed SKIP: then the rest is not said either. (One part follows the other without the box closing in between.)
func _say_part(id: String, from: int, to: int = 9999) -> bool:
	var here: Node = world.room
	if here == null or world.defeated:
		await over_for_good
	await world.say_lines(Content.lines(id).slice(from, to))
	if not _valid(here):
		await over_for_good
	return world.dialogue.idx >= world.dialogue.lines.size()

## Where in a conversation these words are said.
func _line_of(id: String, words: String) -> int:
	var lines: Array = Content.lines(id)
	for i in lines.size():
		if words in str(lines[i][2]):
			return i
	return lines.size()

func _set_stage(s: String) -> void:
	GameState.set_stage(s)
	if world:
		world.hud.refresh_objective()
		world.toast("Objective: " + objective_text(), UIKit.MUSTARD)

func _note(n: String) -> void:
	GameState.add_note(n)

# ---------------------------------------------------------------- room lifecycle
func on_room_enter(room: Node, first: bool) -> void:
	busy = false
	_spawn_followers(room)
	_calm_card(room)
	_garage_smoke(room)
	_mural_notice(room)
	Courier.on_room_enter(room)
	Chains.on_room_enter(room)
	Act4.on_room_enter(room)
	After.on_room_enter(room)
	if room.room_id == "rw_office" and not GameState.has_flag("found_eli"):
		room.vis.show_state("after")      # they have dragged him out already: the cell behind him stands open
		room.waves_done.erase("o1")       # and whoever beat his guards but was gone before Eli could speak has them to beat again
	if room.room_id == "int_records" and GameState.check(TESS_ON_ROOF):
		var card: Node2D = load(KETTLE_THINGS).Upstairs.new()
		card.position = Vector2(372, 263)      # on the counter
		room.world_node.add_child(card)
		card.modulate = room.light_at(Vector2(372, 240)) if not SpriteLib.has_thing("upstairs") else Color.WHITE
	# (the very first time Dot has a word with him before that: act4/dawn.gd, a4_welcome)
	if room.room_id == "int_diner" and GameState.check("act4_done & act4_welcomed & !postgame_welcomed"):
		GameState.set_flag("postgame_welcomed")
		await get_tree().create_timer(0.6, false).timeout
		if _valid(room):
			await _say("postgame_welcome")
	if first and GameState.stage == "rook" and GameState.has_flag("act3_done"):
		_ending_in_town(room)             # the game was closed during these pictures
	await get_tree().process_frame

func on_room_exit(room: Node) -> void:
	Act4.on_room_exit(room)
	After.on_room_exit(room)

## Called by Room when the player reaches an encounter event marker.
func on_event(room: Node, id: String) -> void:
	match id:
		"intro": await _intro(room)
		"mara_meet": await _mara_meet(room)
		"jett_duel": await _jett_duel(room)
		"act2_card":
			GameState.set_flag("act2_card_seen")
			await _say("act2_card")
		"switch_fight": await _switch_fight(room)
		"arcade_jett": await _arcade_jett(room)
		"setback_arrive": await _setback_arrive(room)
		"setback_garage": await _setback_garage(room)
		"alliance": await _alliance(room)
		"price_meet": await _price_meet(room)
		"mara_arrives": await _mara_arrives(room)
		"escort_arrive": _escort_arrive(room)
		"cup_start": await _cup_start(room)
		"ul_enter": await _ul_enter(room)
		"ul_mid": await _ul_mid(room)
		"storage_run": await _storage_run(room)
		"tess_reunion": await _tess_reunion(room)
		"tess_list": await _tess_list(room)
		"tess_neon": await _tess_neon(room)
		"tess_roof": await _tess_roof(room)
		"tess_raid": await _tess_raid(room)
		_:
			if not await Act4.on_event(room, id) and not await After.on_event(room, id):
				await Chains.on_event(room, id)

# ---------------------------------------------------------------- helpers for scripted fights
func _spawn_from_side(room: Node, id: String, side: int, opts: Dictionary = {}) -> Enemy:
	var x: float = room.cam_right() + 24.0 if side > 0 else room.cam_left() - 24.0
	x = clampf(x, 10.0, room.width - 10.0)
	var y: float = room.free_y(x)
	var e: Enemy = room.spawn_enemy(id, Vector2(x, y), opts)
	e.entering = not room.on_screen(e, 20)
	e.leash = true
	return e

## Spawns a group, locks exits, and waits until they're all down. Returns false if the room went away.
func _fight(room: Node, ids: Array, lock_text: String = "", sides: Array = [1]) -> bool:
	if lock_text != "":
		room.lock_exits(true, lock_text)
	var list: Array = []
	var i := 0
	for id in ids:
		var opts: Dictionary = {}
		var eid := ""
		if typeof(id) == TYPE_DICTIONARY:
			opts = id.duplicate()
			eid = str(opts.id)
		else:
			eid = str(id)
		list.append(_spawn_from_side(room, eid, sides[i % sides.size()], opts))
		i += 1
		if not await _wait(room, 0.35):
			return false
	var sum := 0
	var still := 0               # as in Room._watch_standstill: for so long nobody has won or lost anything, and whoever is left starts afresh
	while _valid(room):
		list = list.filter(func(e): return is_instance_valid(e) and not e.dead)
		if list.is_empty():
			break
		if not get_tree().paused:
			var now := int(room.player.hp) if room.player != null else 0
			for e in list:
				now += 100000 + int(e.hp)
			still = 0 if now != sum else still + 1
			sum = now
			if still >= int(room.patience):
				still = 0
				for e in list:
					e.start_afresh()
		await get_tree().physics_frame
	if not _valid(room):
		return false
	if lock_text != "":
		room.lock_exits(false)
	return true

func _spawn_ally(room: Node, id: String, pos: Vector2) -> Enemy:
	var e: Enemy = room.spawn_enemy(id, pos, {"ally": true})
	e.team = Actor.TEAM_PLAYER
	e.ally = true
	e.max_hp = 9999
	e.hp = 9999
	e.power_mult *= 0.45
	e.aggression = 0.55
	e.xp_reward = 0
	e.cash_range = [0, 0]
	return e

## An ally for an evening after the story (calls, tent, line): the same helper, by a public name.
func spawn_ally(room: Node, id: String, pos: Vector2, opts: Dictionary = {}) -> Enemy:
	var e := _spawn_ally(room, id, pos)
	for k in opts:
		e.set(k, opts[k])
	return e

func _spawn_followers(room: Node) -> void:
	if GameState.busy_evening:          # nobody of the story walks along on a call; in the next street they are there again
		return
	var p: Player = room.player
	# (an evening for two at the fair; and at the end of Act IV the dog is out with Alvarez, act4/dawn.gd)
	var date: bool = GameState.stage == "a4_date" and Content.room(room.room_id).get("district", "") == "boardwalk"
	if GameState.has_flag("follower_biscuit") and room.room_id != "nm_backalley" and not date and not GameState.check("boss_georgina & !act4_done"):
		var b: NPC = room.spawn_npc("biscuit", "biscuit", room.clamp_ground(p.position + Vector2(-26 * p.facing, 6)), {"mode": "follow", "talk": true, "label": "Pet Biscuit"})
		b.follow_target = p
	if Quests.is_active("escort"):
		if Content.room(room.room_id).get("district", "") != "canal_market":
			Quests.fail("escort")
			world.toast("Mr. Hollis wouldn't leave the market and went home. Talk to him to try again.")
		else:
			var h: NPC = room.spawn_npc("hollis", "hollis", room.clamp_ground(p.position + Vector2(-30 * p.facing, -8)), {"mode": "follow", "escort": true, "hp": 70, "talk": true, "label": "Talk to Mr. Hollis"})
			h.follow_target = p
	if GameState.has_flag("alliance") and not GameState.has_flag("boss_sabine") and room.room_id in ["fr_pumpstation", "fr_dockgate"]:
		var j := _spawn_ally(room, "jett", room.clamp_ground(p.position + Vector2(-34 * p.facing, 10)))
		j.display_name = "Jett"

# ---------------------------------------------------------------- prologue
func _intro(room: Node) -> void:
	busy = true
	var p: Player = room.player
	room.set_cutscene(true)
	var dot: NPC = room.spawn_npc("dot", "dot", Vector2(470, 232), {"mode": "cower", "talk": false})
	var t1: Enemy = room.spawn_enemy("dogs_brawler", Vector2(520, 240), {"hp_mult": 0.7, "drops": [{"weapon": "bottle"}]})
	var t2: Enemy = room.spawn_enemy("dogs_brawler", Vector2(540, 268), {"hp_mult": 0.7})
	for t in [t1, t2]:
		t.facing = -1
	if GameState.ng_cycle > 0 and not GameState.has_flag("ngplus_card_seen"):
		GameState.set_flag("ngplus_card_seen")
		await _say("ngplus_card")
		if not _valid(room):
			return
	if not GameState.has_flag("intro_seen"):
		p.position = Vector2(30, 280)
		world.hud.show_card("Kettle Street", "Old Quarter  -  Bellwether, 1988", UIKit.MUSTARD)
		room.focus_camera(470)
		await room.walk_to(p, Vector2(330, 270), 80.0)
		if not _valid(room):
			return
		await _say("intro_1")
		room.release_camera()
		GameState.set_flag("intro_seen")
	room.set_cutscene(false)
	if not _valid(room):
		return
	# Teach through play. The tips stay up until the action is actually done (or skipped) and never gate the
	# fight: progress still follows the Chain Dogs going down, exactly as before.
	var tut: Tutor = world.tutor
	GameState.set_flag("tutor_v2")
	if GameState.ng_cycle == 0:
		for id in ["move", "combo", "guard", "throw"]:
			tut.arm(id)
	room.lock_exits(true, "Help Dot first!")
	room.token_cap = 1
	# A safe moment to learn to move: the two Dogs keep leaning on Dot until Nico walks up, swings, or skips.
	for t in [t1, t2]:
		t.hold = tut.is_pending("move")
	while _valid(room) and tut.is_pending("move") and _alive(t1) and _alive(t2) and t1.hold and t2.hold \
			and absf(p.position.x - t1.position.x) > 84.0 and absf(p.position.x - t2.position.x) > 84.0:
		await get_tree().physics_frame
	if not _valid(room):
		return
	for t in [t1, t2]:
		if _alive(t):
			t.hold = false
	while _valid(room) and (_alive(t1) or _alive(t2)):
		await get_tree().physics_frame
	if not _valid(room):
		return
	# One more arrives and shows off for a moment: time to pick up the bottle the first Dog dropped.
	var fl: Enemy = _spawn_from_side(room, "dogs_flanker", 1, {"hp_mult": 0.8})
	if tut.is_pending("throw"):
		fl.taunt_t = 130
		tut.prefer("throw")
		world.toast("One more! There's a bottle on the ground.")
	while _valid(room) and _alive(fl):
		await get_tree().physics_frame
	if not _valid(room):
		return
	room.token_cap = -1
	room.lock_exits(false)
	await _wait(room, 0.6)
	if not _valid(room):
		return
	dot.mode = "idle"
	dot.set_state("idle")
	room.set_cutscene(true)
	await room.walk_to(p, Vector2(430, 252), 80.0)
	p.facing = 1
	await _say("intro_2")
	room.set_cutscene(false)
	GameState.set_flag("intro_done")
	_note("eli_missing")
	_set_stage("find_mara")
	if GameState.ng_cycle == 0:
		for id in ["door", "eat", "save"]:
			tut.arm(id)
	await room.walk_to(dot, Vector2(460, 222), 50.0)
	if _valid(room):
		room.remove_npc(dot)
	busy = false
	world.autosave()

func _alive(e) -> bool:
	return e != null and is_instance_valid(e) and not e.dead

func _mara_meet(room: Node) -> void:
	room.set_cutscene(true)
	var mara: NPC = room.spawn_npc("mara", "mara", Vector2(420, 250), {"mode": "behind_counter", "talk": false, "facing": 1})
	await _wait(room, 0.4)
	if not _valid(room):
		return
	await room.walk_to(room.player, Vector2(330, 280), 80.0)
	room.player.facing = 1
	mara.facing = -1
	await _say("mara_meet")
	if not _valid(room):
		return
	room.set_cutscene(false)
	GameState.add_cash(20)
	GameState.set_flag("met_mara")
	_note("eli_note")
	mara.talkable = true
	mara.shop = "garage"
	_set_stage("chain_dogs")
	world.hint("Talk to Mara any time for weapon upgrades at her workbench.", 6.0)
	world.autosave()

# ---------------------------------------------------------------- bosses
const MEETING := 90.0         # nearer than this nobody makes a speech at him

## Act IV or the evenings after it: whoever has a function of this name (null = nobody).
func _host(f: String) -> PartsHost:
	return Act4 if Act4.wants(f) else (After if After.wants(f) else null)

func start_boss(room: Node, cfg: Dictionary) -> void:
	busy = true
	var p: Player = room.player
	var ids: Array = cfg.get("bosses", [cfg.id])
	var bosses: Array = []
	var side := -1 if cfg.get("from_east", false) else 1       # on the boardwalk Nico walks west: the boss stands on his left
	var bx := clampf(p.position.x + 170.0 * side, 80.0, room.width - 60.0)
	if cfg.has("x"):
		bx = float(cfg.x)
	elif (bx - p.position.x) * side < MEETING:      # no floor left on that side of him: they come from the other one
		side = -side
		bx = p.position.x + 170.0 * side
	for i in ids.size():
		var at := Vector2(bx + i * 30 * side, room.walk_top + 40 + i * 50)
		if not cfg.has("x"):
			at = _open_spot(room, [at])
		var b: Enemy = room.spawn_enemy(ids[i], at, {})
		b.facing = -side
		b.leash = true
		bosses.append(b)
	if bosses.size() == 2:
		bosses[0].partner = bosses[1]
		bosses[1].partner = bosses[0]
	room.lock_exits(true, cfg.get("lock_text", "No running now!"))
	var seen_flag: String = cfg.id + "_intro_seen"
	var host := _host("intro_" + str(cfg.id))
	if host != null:                             # a scene of its own, also for the second try
		await host.boss_intro(room, str(cfg.id), bosses)
		if not _valid(room):
			return
		GameState.set_flag(seen_flag)
	elif not GameState.has_flag(seen_flag):
		room.set_cutscene(true)
		p.facing = side
		Audio.sfx("boss_intro")
		room.focus_camera((p.position.x + bx) * 0.5)
		await _wait(room, 0.6)
		if not _valid(room):
			return
		await _say(cfg.get("intro", ""))
		GameState.set_flag(seen_flag)
		room.release_camera()
		room.set_cutscene(false)
	if not _valid(room):
		return
	Audio.play_music(cfg.get("music", "boss"), 0.4)
	if cfg.id == "kowal":
		room.setup_work_lights([330, 640, 800])
	room.begin_boss_fight(cfg, bosses)
	_boss_tip(cfg.id)
	busy = false

## Scenes and machines behind props: a prop whose "talk" is one of these names calls it with (room, prop).
## Everything else a prop says is a conversation of that name.
var prop_uses: Dictionary = {}

## What comes of an enemy's errand (a notice nailed up, a bell rung): its kind -> Callable(room, enemy, event, index of the spot).
## event is "done", or "broken" when somebody hit him first.
var errand_calls: Dictionary = {}

## The scene of a prop or an errand, not valid if it has none. The scenes of the later acts are made one by one (PartsHost); asking for
## them makes those the story needs by now, so this finds a thing in the very moment in which its time has come.
func _scene_of(table: Dictionary, id: String) -> Callable:
	for host: PartsHost in [Act4, After]:
		host.parts.size()
	return table.get(id, Callable())

func use_of(id: String) -> Callable:
	return _scene_of(prop_uses, id)

func on_errand(room: Node, e: Enemy, err: Dictionary, event: String, i: int) -> void:
	var scene := _scene_of(errand_calls, str(err.get("kind", "")))
	if scene.is_valid():
		scene.call(room, e, event, i)

func use_prop(room: Node, pr: Prop) -> void:
	if busy or world.dialogue.active:
		return
	var id := GameState.pick(pr.talk, "")
	var scene := use_of(id)
	if scene.is_valid():
		await scene.call(room, pr)
	elif await Act4.look(room, id):
		pass
	elif Content.dialogue.has(id):
		await _say(id)

func _boss_tip(id: String) -> void:
	var tips := {
		"duke": "Duke's chain has long reach. Watch for the red flash, then step out of his lane.",
		"pikes": "Rhea's pole outranges you and Lou throws from afar. Split them up and use the depth of the street.",
		"otto": "Otto's slam sends a shockwave along the ground. Jump over it! He's winded after big moves.",
		"jett": "Jett dodges predictable attacks. Punish him when he lands from a flip or dash.",
		"sabine": "Sabine counters blocked hits. Sweep, throw, or hit her from behind, and dodge the shield charge.",
		"rook": "Rook blocks and counters. Bait his attacks, guard, and punish the openings."
	}
	var text := str(tips.get(id, ""))
	for b in (world.room.boss_actors if text == "" and world.room else []):
		if is_instance_valid(b) and b.brain:
			text = b.brain.tip()
	if text != "":
		world.hint(text, 8.0)

## How the bosses of the first three acts hear and say their last words: on the ground, or on one knee.
const LOSERS := {"duke": "beaten", "pikes": "one_knee", "otto": "one_knee", "jett": "beaten", "sabine": "one_knee", "kowal": "beaten", "rook": "one_knee"}

## True when somebody who stands (or kneels) there can be seen: not inside a thing, and nothing that is drawn before them covers them.
func _in_the_open(room: Node, at: Vector2) -> bool:
	if room.point_blocked(at, 8.0):
		return false
	var body := Rect2(at.x - 13.0, at.y - 46.0, 26.0, 46.0)
	for pr in room.props:
		if is_instance_valid(pr) and pr.visible and pr.spr.visible and pr.position.y > at.y - 4.0:
			var pic: Rect2 = pr.spr.get_rect()
			if Rect2(pr.position + pic.position * pr.spr.scale, pic.size * pr.spr.scale).intersects(body):
				return false
	return true

## The nearest place to spots[0] where it and all the others, moved along with it, are in the open.
func _open_spot(room: Node, spots: Array) -> Vector2:
	var ways: Array = []
	for dx in range(-240, 241, 12):
		for dy in [0, 8, 16, 24, 32, -8, -16, -24]:
			ways.append(Vector2(dx, dy))
	ways.sort_custom(func(a, b): return a.length_squared() < b.length_squared())
	for by in ways:      # (nearly always the first one)
		if spots.all(func(s): return s.x + by.x > 26.0 and s.x + by.x < room.width - 26.0 and s.y + by.y > room.walk_top + 6.0 \
				and s.y + by.y < 292.0 and _in_the_open(room, s + by)):
			return spots[0] + by
	return spots[0]

## Whoever is beaten has something to say. They get as far as `pose`, Nico walks up to them, and both are in the picture from the
## first box on: 56 units apart, turned to each other, the camera between them. A second loser stays beside the first. Where a
## stack of crates would hide one of them, they get a little further, out of its way.
func _face_to_face(room: Node, who: Array, pose: String = "one_knee") -> void:
	who = who.filter(func(a): return is_instance_valid(a))
	var p: Actor = room.player
	if who.is_empty() or not is_instance_valid(p):
		return
	var first: Actor = who[0]
	var at := Vector2(clampf(first.position.x, 70.0, room.width - 70.0), clampf(first.position.y, 240.0, 268.0))
	var side := -1.0 if p.position.x <= first.position.x else 1.0      # he comes from where he stood, unless a wall is there
	if at.x + side * 56.0 < 30.0 or at.x + side * 56.0 > room.width - 30.0:
		side = -side
	var places := [at, at + Vector2(side * 56.0, 2.0), at + Vector2(-side * 42.0, -5.0)]      # the third: Price, when it is Rook
	for i in range(1, who.size()):
		places.append(at - Vector2(side * 44.0 * i, -10.0 * i))
	at = _open_spot(room, places)
	var spot := at + Vector2(side * 56.0, 2.0)
	room.focus_camera((at.x + spot.x) / 2.0)
	for i in who.size():
		var a: Actor = who[i]
		a.scripted_anim = pose if a.has_pose(pose) else "dizzy"
		a.set_meta("scripted_freeze", true)
		a.frozen = true
		a.facing = int(side)
		var to := at - Vector2(side * 44.0 * i, -10.0 * i)
		var tw := a.create_tween()
		tw.tween_property(a, "position", to, maxf(0.35, a.position.distance_to(to) / 160.0)).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
	var pace := clampf(p.position.distance_to(spot) / 1.3, 80.0, 220.0)
	if not room.free_way(p.position, spot):      # nobody stands behind a stack of crates and walks on the spot
		for stop in room.way_round(p.position, spot):
			await room.walk_to(p, stop, pace)
	await room.walk_to(p, spot, pace)
	if _valid(room) and is_instance_valid(p):
		p.facing = -int(side)

func boss_defeated(room: Node, cfg: Dictionary, _ids: Array) -> void:
	busy = true
	for a in room.actors:
		if a is Boss and a.brain and a.brain.own_end:      # no fanfare, nobody staggers: the scene does it all
			await _host("beaten_" + str(cfg.id)).boss_defeated(room, str(cfg.id))
			busy = false
			return
	Audio.play_music("victory", 0.2)
	room.lock_exits(true, cfg.get("lock_text", "No running now!"))      # whoever is out of the door now would have to beat them again
	var beaten: Array = []
	for a in room.actors:
		if a is Boss and a.dead:
			beaten.append(a)
	await _wait(room, 1.4)
	if not _valid(room) or room.player.dead:      # they went down together: he has to try again
		return
	for b in beaten:
		if is_instance_valid(b):
			b.dead = true
			b.state = "cutscene"
			b.lying = false
			b.visible = true
			b.scripted_anim = "dizzy"
			b.set_meta("scripted_freeze", true)
			b.frozen = true
	room.set_cutscene(true)
	if cfg.id == "kowal":                  # light, before he walks up to her
		room.end_light_contest()
		room.vis.set_darkness(1.0, 1.2)
	if LOSERS.has(str(cfg.id)):
		await _face_to_face(room, beaten, LOSERS[str(cfg.id)])
		if not _valid(room):
			return
	match cfg.id:
		"duke":
			await _say("duke_defeat")
			GameState.defeat_boss("duke")
			_note("gray_coat")
			if _valid(room):
				await _say("duke_list")
			GameState.give_key("window_list")
			_set_stage("tess_list")
			await _duke_aftermath(room)
			await _say("bus_unlocked")
		"pikes":
			await _say("pikes_defeat")
			GameState.defeat_boss("pikes")
			GameState.defeat_boss("rhea")
			GameState.defeat_boss("lou")
			for k in ["satchel", "manifest", "photo"]:
				GameState.give_key(k)
			GameState.set_flag("act1_done")
			GameState.set_flag("act2_started")
			_note("satchel")
			GameState.set_stage("ironworks")
			if GameState.has_flag("tess_met") and _valid(room):
				await _radio_night(room, beaten)
				if not _valid(room):
					return
			_set_stage("ironworks")
		"otto":
			await _say("otto_defeat")
			GameState.defeat_boss("otto")
			GameState.give_key("payroll_pages")
			_note("rook_name")
			_set_stage("neon")
			world.toast("The rail tunnel between the Rail Spur and Brickrow Lane is open.")
			if GameState.has_flag("tess_met") and _valid(room):
				await _say("tess_radio_2")
		"jett":
			await _say_with(room, "jett_defeat", {7: _teddy_runs_in.bind(room, beaten)})
			GameState.defeat_boss("jett")
			GameState.give_key("count_book")
			GameState.give_key("eviction_notice")
			GameState.give_gear("lucky_bandana")
			_note("count_book")
			_set_stage("return_home")
		"sabine":
			await _say("sabine_defeat")
			GameState.defeat_boss("sabine")
			GameState.give_key("gate_key")
			_set_stage("warehouse")
		"kowal":
			await _say("kowal_defeat")
			GameState.defeat_boss("kowal")
			_note("deeds")
			if GameState.has_flag("tess_roof_done"):
				if _valid(room):
					await _say("kowal_deed")
				GameState.give_key("rosie_deed")
				if _valid(room):
					await _say("tess_mayday")
				_set_stage("tess_raid")
				world.hint("Climb the service ladder at the east end of the vault to Floodgate Bridge, then take the bus to Kettle Street.", 8.0)
			else:
				_set_stage("floodgate")
				world.hint("The service ladder at the east end of the vault climbs to Floodgate Bridge.", 7.0)
		"rook":
			await _rook_ending(room)
			return
		_:
			room.lock_exits(false)
			if await Act4.boss_defeated(room, str(cfg.id)) or await After.boss_defeated(room, str(cfg.id)):
				busy = false
				return       # its scene has put everything in order, music and doors included
	if not _valid(room):
		return
	for b in beaten:
		if is_instance_valid(b):
			b.set_meta("scripted_freeze", false)
			b.frozen = false
			b.scripted_anim = "walk"
			b.state = "cutscene"
			var tgt := Vector2(-60.0 if cfg.get("from_east", false) else room.width + 60, b.position.y)
			_walk_off(room, b, tgt)
	room.set_cutscene(false)
	room.release_camera()
	room.lock_exits(false)
	world.play_room_music(1.2)
	busy = false
	world.autosave()

## A conversation in which something happens with certain boxes: {number of the box, from 0: Callable}. What a skipped box
## would have done is done at the end: whoever was to leave is gone all the same.
func _say_with(room: Node, id: String, cues: Dictionary) -> void:
	var left := cues.duplicate()
	var box: DialogueBox = world.dialogue
	var turn := func(_notes):
		if _valid(room) and left.has(box.idx):
			var cue: Callable = left[box.idx]
			left.erase(box.idx)
			cue.call()
	box.line_shown.connect(turn)
	await _say(id)
	box.line_shown.disconnect(turn)
	for cue in left.values():
		cue.call()

const NIGHT := Color(0.55, 0.7, 1.25)
const NIGHT_WARM := Color(1.0 / 0.55, 0.74 / 0.7, 0.42 / 1.25)      # lamps stay warm in the blue
const NIGHT_LAMPS := [[Vector2(361, 170), 74.0, 0.3], [Vector2(520, 150), 44.0, 0.85], [Vector2(572, 52), 40.0, 0.8]]
const NIGHT_STALL := Rect2(326, 138, 71, 52)      # the kippers, and whoever sells them

## A window with the light on: the same piece of the painted street, as bright as by day, before the darkened one.
func _lit_window(room: Node, r: Rect2, col: Color) -> Sprite2D:
	for L in room.vis.layers:
		for s in (L.node.get_children() if L.name == "base" else []):
			var at: Rect2 = Rect2(s.position, s.texture.get_size() * s.scale) if s is Sprite2D and s.texture != null else Rect2()
			if at.encloses(r):
				var w := Sprite2D.new()
				w.texture = s.texture
				w.centered = false
				w.region_enabled = true
				w.region_rect = Rect2((r.position - at.position) / s.scale, r.size / s.scale)
				w.scale = s.scale
				w.position = r.position
				w.modulate = col
				room.vis.glow_back_ref.add_child(w)
				return w
	return null

## Night falls over the painted street: everything blue and dark but the lamps, each [where, how large, how bright]. The scene
## changes while the screen is black. `ahead` = how far before Nico the light on the ground lies. What was put up comes back, for _day.
func _night(room: Node, places: Array, ahead: float = 40.0, light: float = 0.36) -> Array:
	room.modulate = NIGHT
	room.vis.set_darkness(light, 0.01)
	var lamps: Array = []
	for l in places:
		var g: Sprite2D = room.vis.new_glow(l[1])
		room.vis.paint_glow(g, NIGHT_WARM, l[2])
		g.position = l[0]
		room.glow_front.add_child(g)
		lamps.append(g)
	room.vis.add_follow_light(room.player, 110.0, NIGHT_WARM, 0.34, Vector2(ahead, -8), true)
	return lamps

func _day(room: Node, lamps: Array) -> void:
	for g in lamps:
		g.queue_free()
	for g in room.vis.glows.duplicate():
		if g.get("follow") == room.player:
			g.spr.queue_free()
			room.vis.glows.erase(g)
	room.vis.set_darkness(1.0, 0.01)
	room.modulate = Color.WHITE

## 12:40 at night on the same pier: the sisters have gone home, one stall still has its lamp and its radio on, and Nico is up.
## It ends in the light of the next day, at the same stall.
func _radio_night(room: Node, gang: Array) -> void:
	await SceneFlow.fade_out(0.7)
	if not _valid(room):
		SceneFlow.fade_in(0.3)
		return
	for a in gang:
		if is_instance_valid(a):
			room.remove_actor(a)
	var p: Player = room.player
	p.position = Vector2(312, 250)
	room.act(p, "pockets", 1)
	var lamps := _night(room, NIGHT_LAMPS)
	var lit := _lit_window(room, NIGHT_STALL, NIGHT_WARM)
	if lit != null:
		lamps.append(lit)
	room.focus_camera(400)
	room._update_camera(true)
	Audio.play_music("safe_hub", 0.8)
	Audio.sfx("radio_static", -14.0)
	await SceneFlow.fade_in(0.8)
	if _valid(room):
		await _say("tess_radio_1")
	await SceneFlow.fade_out(0.7)
	if _valid(room):
		_day(room, lamps)
		room.act(p, "")
	await SceneFlow.fade_in(0.8)

## The paper boy comes running up behind Nico with the bad news, out of breath, and runs ahead again. Whoever skipped the talk
## does not wait for him.
func _teddy_runs_in(room: Node, beaten: Array) -> void:
	var p: Player = room.player
	if not world.dialogue.active or room.find_npc("teddy") != null or beaten.is_empty() or not is_instance_valid(beaten[0]):
		return
	var from := -1.0 if minf(p.position.x, beaten[0].position.x) > 90.0 else 1.0      # out of the alley, unless they stand at that wall
	var edge: float = room.cam_left() - 20.0 if from < 0.0 else room.cam_right() + 20.0
	var stop: float = (minf(p.position.x, beaten[0].position.x) if from < 0.0 else maxf(p.position.x, beaten[0].position.x)) + from * 48.0
	var y := clampf(p.position.y + 8.0, room.walk_top + 6.0, room.walk_bot - 6.0)
	var t: NPC = room.spawn_npc("teddy", "teddy", Vector2(edge, y), {"mode": "idle", "talk": false, "facing": int(-from)})
	t.scripted_anim = "run"
	if signf(p.position.x - stop) == -from and absf(p.position.x - stop) < 90.0:
		p.facing = int(from)
	await room.walk_to(t, Vector2(stop, y), 210.0)
	if _valid(room) and is_instance_valid(t):
		t.scripted_anim = ""
	while _valid(room) and room.cutscene:
		await get_tree().physics_frame
	if _valid(room) and is_instance_valid(t):
		t.scripted_anim = "run"
		t.mode = "leave"
		await room.walk_to(t, Vector2(clampf(edge + from * 60.0, 14.0, room.width - 14.0), y), 190.0)
		if _valid(room) and is_instance_valid(t):
			room.remove_npc(t)

## Neighbours come out as soon as Duke is down: the first visible sign that the street has changed.
## They are the same two residents the Chain Lot keeps from then on (encounters.json, requires boss_duke).
func _duke_aftermath(room: Node) -> void:
	if not _valid(room):
		return
	var spots := {"lot_neighbor": Vector2(520, 300), "lot_kid": Vector2(690, 250)}
	var sprites := {"lot_neighbor": "townd", "lot_kid": "townc"}
	var modes := {"lot_neighbor": "wander", "lot_kid": "idle"}
	var came: Array = []
	var i := 0
	for id in spots:
		if room.find_npc(id) != null:
			continue
		var start := Vector2(maxf(room.cam_left() - 24.0, 12.0), 280.0 + i * 24.0)
		var n: NPC = room.spawn_npc(id, sprites[id], start, {"mode": "idle", "talk": true})
		came.append([n, spots[id], modes[id]])
		i += 1
	for c in came:
		var n2: NPC = c[0]
		var goal := Vector2(clampf(float(c[1].x), room.cam_left() + 50.0, room.cam_right() - 50.0), float(c[1].y))
		room.walk_to(n2, goal, 95.0)
	await _wait(room, 1.3)
	if not _valid(room):
		return
	await _say("duke_after")
	if not _valid(room):
		return
	for c in came:
		var n3: NPC = c[0]
		if is_instance_valid(n3):
			n3.home = n3.position
			n3.mode = c[2]
	_calm_card(room)

## One-time card the first time a street is visited after its gang boss fell: names what changed and why.
func _calm_card(room: Node) -> void:
	var dist := str(room.district)
	if room.interior or After.job != null or GameState.district_calm(dist) == "" or GameState.has_flag("calm_seen_" + dist):
		return                                 # (an evening has a title of its own; the street's comes with the next quiet visit)
	GameState.set_flag("calm_seen_" + dist)
	var d: Dictionary = Content.story.get("districts", {}).get(dist, {})
	world.hud.show_card(Content.district_name(dist), str(d.get("card", "The streets are quieter.")), UIKit.CASHC)

func _walk_off(room: Node, a: Actor, tgt: Vector2) -> void:
	var guard := 0
	if a is NPC:
		a.mode = "leave"      # an idle neighbour keeps turning to the player, and would leave walking backwards
	var gait: String = a.scripted_anim if a.scripted_anim != "" else "walk"
	while _valid(room) and is_instance_valid(a) and absf(a.position.x - tgt.x) > 4 and guard < 400:
		if a.scripted_anim == "":
			a.scripted_anim = gait      # the end of the scene takes every pose away, and nobody glides out standing still
		var d := signf(tgt.x - a.position.x)
		a.position.x += d * 1.4      # the room draws them, in step with the ground
		a.facing = int(d)
		guard += 1
		await get_tree().physics_frame
	if _valid(room) and is_instance_valid(a):
		room.remove_actor(a)

func boss_retreat(room: Node, b: Boss) -> void:
	# Jett at the Canal Walk: he leaves at half health
	if not _valid(room):
		return
	b.invuln = 9999
	b.set_meta("scripted_freeze", true)
	room.boss_actors.clear()
	room.boss_active = false
	world.boss_bar(null)
	for t in room.actors.duplicate():
		if t is Enemy and not t.is_boss and t.team == Actor.TEAM_ENEMY:
			room.remove_actor(t)
	room.set_cutscene(true)
	await _wait(room, 0.8)
	if not _valid(room):
		return
	b.frozen = true
	b.state = "cutscene"
	b.scripted_anim = "victory"
	room.focus_camera((b.position.x + room.player.position.x) / 2.0)
	await _say_with(room, "jett_retreat", {4: _over_the_rail.bind(room, b)})
	if not _valid(room):
		return
	room.release_camera()
	GameState.add_xp(60)
	room.float_text(room.player.position + Vector2(0, -60), "+60 XP", UIKit.XPC)
	GameState.set_flag("met_jett")
	room.set_cutscene(false)
	room.lock_exits(false)
	world.play_room_music(1.0)
	_set_stage("pikes")
	busy = false
	world.autosave()

## Jett's way out: a few steps to the edge of the water, over the rail, and down behind it. What is below the edge cannot be
## seen, so his picture ends there.
func _over_the_rail(room: Node, b: Actor) -> void:
	if not _valid(room) or not is_instance_valid(b):
		return
	var side := 1 if b.position.x >= room.player.position.x else -1
	if b.position.x + side * 100.0 < 40.0 or b.position.x + side * 100.0 > room.width - 40.0:
		side = -side
	var from: Vector2 = room.clamp_ground(Vector2(b.position.x + side * 40.0, 0.0))
	var rim := from.y - 16.0
	b.facing = side
	b.scripted_anim = "run"
	var tw := b.create_tween()
	tw.tween_property(b, "position", from, maxf(b.position.distance_to(from) / 230.0, 0.1))
	tw.tween_callback(func():
		b.scripted_anim = "jump"
		b.no_shadow = true
		Audio.sfx("jump", -4.0))
	tw.tween_method(func(k: float):
		b.position = from + Vector2(side * 54.0 * k, (rim - 4.0 - from.y) * k)
		b.z = 230.0 * k - 292.0 * k * k
		if k > 0.4:
			RenderingServer.canvas_item_set_custom_rect(b.get_canvas_item(), true, Rect2(-90, -300, 180, 300.0 + rim - b.position.y))
			RenderingServer.canvas_item_set_clip(b.get_canvas_item(), true), 0.0, 1.0, 0.62)
	tw.tween_callback(func():
		Audio.sfx("land", -6.0)
		if _valid(room):
			room.remove_actor(b))

func _jett_duel(room: Node) -> void:
	busy = true
	room.set_cutscene(true)
	var p: Player = room.player
	var j: Enemy = room.spawn_enemy("jett_cm", Vector2(clampf(p.position.x + 150, 0, room.width - 40), p.position.y), {})
	j.facing = -1
	j.leash = true
	if not GameState.has_flag("jett_intro_seen"):
		await _wait(room, 0.4)
		if not _valid(room):
			return
		await _say("jett_intro")
		GameState.set_flag("jett_intro_seen")
	room.set_cutscene(false)
	if not _valid(room):
		return
	Audio.play_music("boss", 0.4)
	room.lock_exits(true, "Jett's blocking the walk!")
	room.boss_actors = [j]
	room.boss_active = true
	world.boss_bar([j])
	busy = false

func rook_phase_two(room: Node, b: Boss) -> void:
	if not _valid(room):
		return
	var p: Player = room.player
	room.set_cutscene(true)
	b.set_meta("cutscene_active", true)      # he may finish getting up, but he fights nobody until the last box is gone
	b.hold = true
	if b.state == "attack":
		b.set_state("idle")
	var t := 0
	while t < 180 and (t < 18 or b.state != "idle" or b.is_airborne()):
		t += 1
		await get_tree().physics_frame
		if not _valid(room) or not is_instance_valid(b):
			return
	var side := 1.0 if b.position.x >= p.position.x else -1.0
	var back: Vector2 = room.clamp_ground(Vector2(clampf(p.position.x + side * 64.0, 60.0, room.width - 60.0), b.position.y))
	if side * (b.position.x - p.position.x) < 56.0 and side * (back.x - b.position.x) > 0.0:      # a step back, if there is room behind him
		await room.walk_to(b, back, 90.0)
		if not _valid(room) or not is_instance_valid(b):
			return
		b.set_meta("cutscene_active", true)
	b.facing = -int(side)
	if p.state == "idle":
		p.facing = int(side)
	room.focus_camera((b.position.x + p.position.x) * 0.5)
	await _say_with(room, "rook_phase2", {1: b.become_phase_two})      # "Rook peels off his coat ..."
	if not _valid(room) or not is_instance_valid(b):
		return
	b.invuln = 40
	b.hold = false
	b.set_meta("cutscene_active", false)
	room.release_camera()
	room.set_cutscene(false)
	Audio.sfx("alarm")
	room.shake(3)
	_rook_barks(room, b)

func _rook_barks(room: Node, b: Boss) -> void:
	var said := {}
	while _valid(room) and is_instance_valid(b) and not b.dead:
		var f := float(b.hp) / float(b.max_hp)
		for pair in [[0.4, "rook_bark_2"], [0.2, "rook_bark_3"]]:
			if f <= pair[0] and not said.has(pair[1]):
				said[pair[1]] = true
				world.bark(b, pair[1])
		await get_tree().create_timer(0.5, false).timeout

# ---------------------------------------------------------------- act II
func _switch_fight(room: Node) -> void:
	busy = true
	await _wait(room, 0.4)
	if not _valid(room):
		return
	await _say("switch_hint")
	room.lock_exits(true, "Clear out Otto's boys first!")
	var ok := await _fight(room, ["yard_brawler", "yard_heavy", "yard_weapon", "yard_thrower"], "", [1, 1, -1, 1])
	if not ok:
		return
	await _wait(room, 0.6)
	if not _valid(room):
		return
	var gus: NPC = room.find_npc("gus")
	room.set_cutscene(true)
	room.lock_exits(false)
	if gus:
		gus.mode = "idle"
		gus.set_state("idle")
		await room.walk_to(room.player, gus.position + Vector2(-40, 6), 80.0)
		room.player.facing = 1
		gus.facing = -1
		room.focus_camera(gus.position.x - 20.0)
	await _say("gus_rescue" if GameState.has_flag("tess_list_done") else "gus_rescue_plain")
	if not _valid(room):
		return
	room.release_camera()
	GameState.set_flag("rescued_gus")
	_note("greyline")
	_set_stage("foundry")
	room.set_cutscene(false)
	if gus:
		await room.walk_to(gus, Vector2(80, room.walk_bot - 4), 70.0)
		if _valid(room) and is_instance_valid(gus):
			room.remove_npc(gus)
	busy = false
	world.autosave()

func _arcade_jett(room: Node) -> void:
	busy = true
	room.set_cutscene(true)
	room.vis.show_state("backroom")      # he comes out of it, and the door stays open
	var j: NPC = room.spawn_npc("jett", "jett", Vector2(664, 238), {"mode": "idle", "talk": false, "facing": -1})
	var p: Player = room.player
	room.focus_camera(500)
	room.walk_to(j, Vector2(636, 254), 40.0)
	p.scripted_anim = "run"      # the whole length of the hall lies between them
	await room.walk_to(p, Vector2(500, 304), 230.0)
	await room.walk_to(p, Vector2(574, 272), 150.0)
	if not _valid(room):
		return
	p.scripted_anim = ""
	p.facing = 1
	await _say_with(room, "arcade_jett", {4: _jett_bolts.bind(room, j)})
	if not _valid(room):
		return
	if GameState.has_flag("tess_met") and not GameState.has_key("transmitter_tube"):
		await room.walk_to(p, Vector2(630, 250), 90.0)      # what the open door shows
		if not _valid(room):
			return
		await _say("tess_tube_found" if GameState.has_flag("tess_neon_done") else "tess_tube_found_plain")
		GameState.give_key("transmitter_tube")
		if not _valid(room):
			return
	GameState.set_flag("arcade_backroom")
	_set_stage("rooftops")
	room.set_cutscene(false)
	busy = false
	world.autosave()

## Past Nico, who turns too late, and out by the front door.
func _jett_bolts(room: Node, j: Actor) -> void:
	if not _valid(room) or not is_instance_valid(j):
		return
	j.facing = -1
	j.scripted_anim = "run"
	var tw := j.create_tween()
	tw.tween_property(j, "position", Vector2(566, 292), 0.28)
	tw.tween_callback(func(): room.player.facing = -1)
	tw.tween_property(j, "position", Vector2(120, 300), 1.3)
	tw.tween_callback(func():
		if _valid(room):
			room.remove_npc(j))

# ---------------------------------------------------------------- setback
## The men at the garage: who, where they come from, where to. Two carry boxes out of the roll-up doors, one keeps watch.
const LOOTERS := [["grays_brawler", Vector2(556, 224), Vector2(516, 256)], ["grays_blocker", Vector2(742, 224), Vector2(692, 262)],
	["grays_weapon", Vector2(640, 240), Vector2(640, 240)]]

## What they set fire to still smokes when he comes home, up past the roofs.
func _garage_smoke(room: Node) -> void:
	if room.room_id != "oq_brickrow" or GameState.stage != "return_home" or not room.vis.v2:
		return
	for c in [[552.0, 5.0], [758.0, 3.0]]:
		var s: CPUParticles2D = room.vis._make_ambient({"type": "smoke", "x": c[0], "y": 134, "w": 20, "h": 4, "rate": c[1] if Settings.effects_full() else c[1] * 0.5},
			room.vis.glow_back_ref, room.vis.glow_back_ref)
		if s == null:
			return
		s.lifetime = 9.0
		s.preprocess = 9.0
		s.spread = 5.0
		s.gravity = Vector2(1.6, -0.6)
		s.initial_velocity_min = 13.0
		s.initial_velocity_max = 18.0
		s.scale_amount_min *= 3.0
		s.scale_amount_max *= 3.4
		var ramp := Gradient.new()      # dark where it comes out, pale in the evening light further up
		ramp.offsets = PackedFloat32Array([0.0, 0.05, 0.35, 1.0])
		ramp.colors = PackedColorArray([Color(0.14, 0.11, 0.14, 0.0), Color(0.17, 0.14, 0.18, 0.6), Color(0.7, 0.59, 0.64, 0.5), Color(0.92, 0.79, 0.78, 0.0)])
		s.color_ramp = ramp

func _setback_arrive(room: Node) -> void:
	busy = true
	Audio.play_music("setback", 0.6)
	room.set_cutscene(true)
	var first := not GameState.has_flag("setback_seen")
	var p: Player = room.player
	var east: bool = p.position.x > 640.0      # through the rail tunnel or the Chain Lot: then he stops on that side of them
	var mott_preview: Enemy = room.spawn_enemy("sergeant", Vector2(664 if east else 572, 282), {})
	mott_preview.facing = 1 if east else -1
	var men: Array = []
	for m in LOOTERS:
		var e: Enemy = room.spawn_enemy(m[0], m[1], {"tier": 4})
		e.leash = true
		e.hold = true
		men.append(e)
		if first and m[1] != m[2]:
			e.equip_weapon("crate")
			room.walk_to(e, m[2], 44.0)
	if first:      # he runs the last bit home
		p.scripted_anim = "run"
		if p.position.x > 960.0:      # from far down the street, and we with him
			await room.walk_to(p, Vector2(940, 286), 260.0)
			if not _valid(room):
				return
		room.focus_camera(640 if east else 600)
		await room.walk_to(p, Vector2(784 if east else 452, 286), 200.0)
		if not _valid(room):
			return
		p.scripted_anim = ""
		p.facing = -1 if east else 1
		await _say("setback_arrive")
		GameState.set_flag("setback_seen")
	else:
		room.focus_camera(640 if east else 600)
		await _wait(room, 0.8)
	if not _valid(room):
		return
	for e in men:
		if is_instance_valid(e):
			e.hold = false
			if e.held == "crate":
				e.drop_weapon()
	room.release_camera()
	room.set_cutscene(false)
	Audio.play_music("boss", 0.5)
	room.boss_actors = [mott_preview]
	room.boss_active = true
	world.boss_bar([mott_preview])
	room.lock_exits(true, "Save the garage!")
	if not await _await_clear(room, men):
		return
	while _valid(room) and is_instance_valid(mott_preview) and not mott_preview.dead:
		await get_tree().physics_frame
	if not _valid(room):
		return
	room.boss_active = false
	room.boss_actors.clear()
	world.boss_bar(null)
	room.lock_exits(false)
	GameState.set_flag("setback_fought")
	Audio.play_music("setback", 0.8)
	world.toast("Get inside the garage!", UIKit.MUSTARD)
	busy = false
	world.autosave()

## Rook leaves while the line about it is read: what Mara and Nico say then, they say without him.
func _rook_goes(room: Node, rook: NPC) -> void:
	if not _valid(room) or not is_instance_valid(rook):
		return
	await room.walk_to(rook, Vector2(60, room.walk_bot - 2), 70.0)
	if _valid(room) and is_instance_valid(rook):
		room.remove_npc(rook)
		if room.cutscene:
			room.player.facing = 1

func _setback_garage(room: Node) -> void:
	busy = true
	Audio.play_music("setback", 0.6)
	room.set_cutscene(true)
	var mara: NPC = room.find_npc("mara")
	if mara == null:
		mara = room.spawn_npc("mara", "mara", Vector2(400, 246), {"mode": "idle", "talk": false})
	await _wait(room, 0.3)
	if not _valid(room):
		return
	await room.walk_to(room.player, Vector2(320, 284), 80.0)
	room.player.facing = 1
	await _say("setback_garage")
	if not _valid(room):
		return
	var rook: NPC = room.spawn_npc("rook", "rook", Vector2(80, room.walk_bot - 4), {"mode": "idle", "talk": false})
	await room.walk_to(rook, Vector2(180, 290), 50.0)
	if not _valid(room):
		return
	room.player.facing = -1
	await _say_with(room, "rook_garage", {8: _rook_goes.bind(room, rook)})
	if not _valid(room):
		return
	GameState.give_key("cassette")
	await _say("underline_plan")
	if not _valid(room):
		return
	GameState.set_flag("act3_started")
	_note("setback")
	_note("cassette")
	_note("underline")
	if GameState.has_flag("tess_met") and GameState.has_key("transmitter_tube") and not GameState.has_flag("tess_roof_done"):
		await _say("tess_go")
		_set_stage("tess_roof")
	else:
		_set_stage("underline")
		await _say("act3_card")
	if not _valid(room):
		return
	room.set_cutscene(false)
	Audio.play_music("safe_hub", 1.0)
	busy = false
	world.autosave()

# ---------------------------------------------------------------- act III
func _alliance(room: Node) -> void:
	busy = true
	room.set_cutscene(true)
	var p: Player = room.player
	var allies: Array = []
	var spots := [["jett", Vector2(380, 250)], ["saints_flanker", Vector2(410, 300)], ["lou", Vector2(440, 236)], ["rhea", Vector2(470, 280)], ["duke", Vector2(350, 320)]]
	var first := not GameState.has_flag("alliance_seen")
	for s in (spots.slice(0, 2) if first else spots):      # "That's... two guys." The others come when they are spoken of
		var a := _spawn_ally(room, s[0], s[1])
		a.facing = -1
		allies.append(a)
	if first:
		room.focus_camera(390)
	await _wait(room, 0.5)
	if not _valid(room):
		return
	if first:
		var talk := "alliance_tess" if GameState.has_flag("tess_raid_done") else "alliance"
		await _say_with(room, talk, {_line_of(talk, "Plus us."): _comrades.bind(room, spots.slice(2, 4), allies),
			_line_of(talk, "And the Chain Dogs"): _comrades.bind(room, spots.slice(4), allies)})
		GameState.set_flag("alliance_seen")
	if not _valid(room):
		return
	room.release_camera()
	world.hud.refresh_objective()      # they have met: now it is about the bridge
	room.set_cutscene(false)
	Audio.play_music("boss", 0.4)
	var waves := [
		[{"id": "grays_brawler"}, {"id": "grays_flanker"}, {"id": "grays_thrower"}, {"id": "grays_brawler"}],
		[{"id": "grays_blocker"}, {"id": "grays_weapon"}, {"id": "grays_flanker"}, {"id": "grays_thrower"}],
		[{"id": "grays_heavy"}, {"id": "grays_blocker"}, {"id": "grays_weapon"}, {"id": "grays_brawler"}],
	]
	room.lock_exits(true, "Hold the bridge!")
	for w in waves:
		var ok := await _fight(room, w, "", [1, -1, 1, 1])
		if not ok:
			return
		if not await _wait(room, 0.8):
			return
	room.set_cutscene(true)
	room.lock_exits(false)
	await _say("alliance_done")
	if not _valid(room):
		return
	for a in allies:
		if is_instance_valid(a) and a.enemy_id != "jett":
			a.set_meta("scripted_freeze", true)
	room.set_cutscene(false)
	GameState.set_flag("alliance")
	_set_stage("dockgate")
	Audio.play_music("floodgate", 1.0)
	busy = false
	world.autosave()

## They come running along the bridge into the picture. Whoever skipped the talk finds them on their way into the fight.
func _comrades(room: Node, who: Array, allies: Array) -> void:
	for i in who.size():
		var to: Vector2 = who[i][1]
		var a := _spawn_ally(room, who[i][0], Vector2(room.cam_right() + 22.0 + 26.0 * i, to.y + 6.0))
		a.facing = -1
		allies.append(a)
		if world.dialogue.active:
			_run_up(room, a, to)

func _run_up(room: Node, a: Enemy, to: Vector2) -> void:
	a.scripted_anim = "run"
	await room.walk_to(a, to, 190.0)
	if _valid(room) and is_instance_valid(a):
		a.scripted_anim = ""
		a.facing = -1

## She waits until nobody else is in the street (encounters.json, "calm"): what she has to say is not for Gray Jackets.
func _price_meet(room: Node) -> void:
	var price: NPC = room.find_npc("price")
	var p: Player = room.player
	busy = true
	room.set_cutscene(true)
	if not await _wait(room, 0.5):
		return
	if price and is_instance_valid(p):
		var side := -1 if p.position.x <= price.position.x else 1
		if absf(price.position.x - p.position.x) > 150.0:      # the fight has carried him away from her: she comes after him
			var out: float = room.cam_right() + 24.0 if side < 0 else room.cam_left() - 24.0
			price.position.x = minf(price.position.x, out) if side < 0 else maxf(price.position.x, out)
			await room.walk_to(price, Vector2(p.position.x - side * 46.0, clampf(p.position.y - 6.0, 230.0, 268.0)), 130.0)
		else:
			await room.walk_to(p, price.position + Vector2(side * 44.0, 8), 80.0)
		if not _valid(room):
			return
		p.facing = -side
		price.facing = side
	await _say("price_meet")
	GameState.set_flag("met_price")
	_note("ledger_needed")
	room.set_cutscene(false)
	busy = false

func _mara_arrives(room: Node) -> void:
	busy = true
	GameState.set_flag("mara_arrived")
	room.vis.refresh_state()      # her truck stands where the gate was
	room.set_cutscene(true)
	Audio.sfx("crate_break")
	room.shake(5)
	var mara: NPC = room.spawn_npc("mara", "mara", Vector2(40, 300), {"mode": "idle", "talk": false})
	await room.walk_to(mara, room.player.position + Vector2(-40, 10), 90.0)
	if not _valid(room):
		return
	room.player.facing = -1
	await _say("mara_arrives")
	if not _valid(room):
		return
	await room.walk_to(mara, Vector2(30, 300), 90.0)
	if _valid(room) and is_instance_valid(mara):
		room.remove_npc(mara)
	room.set_cutscene(false)
	busy = false

func on_wave_clear(room: Node, wid: String) -> void:
	Chains.on_wave_clear(room, wid)
	await Act4.on_wave_clear(room, wid)
	if not is_instance_valid(room):      # a scene after the fight may have taken him somewhere else
		return
	await After.on_wave_clear(room, wid)
	if not is_instance_valid(room):
		return
	if room.room_id == "rw_office" and wid == "o1":
		await _eli_found(room)
	elif room.room_id == "oq_chainlot" and wid == "tag1":
		GameState.set_flag("mural_tag1")
		world.toast("One crew down. Another is coming for the wall!", UIKit.MUSTARD)
	elif room.room_id == "oq_chainlot" and wid == "tag2":
		GameState.set_flag("mural_tag2")
		if Quests.is_active("mural"):
			Quests.set_step("mural", 1)

func _eli_found(room: Node) -> void:
	busy = true
	await _wait(room, 0.8)
	if not _valid(room) or room.player.dead:
		return
	room.set_cutscene(true)
	var eli: NPC = room.find_npc("eli")
	if eli == null:
		eli = room.spawn_npc("eli", "eli", Vector2(640, 250), {"mode": "cower", "talk": false})
	await room.walk_to(room.player, eli.position + Vector2(-42, 8), 80.0)
	room.player.facing = 1
	eli.mode = "idle"
	eli.set_state("idle")
	eli.facing = -1
	room.focus_camera(eli.position.x - 20.0)
	var mara: NPC = room.spawn_npc("mara", "mara", Vector2(maxf(room.cam_left() - 24.0, 30.0), 300), {"mode": "idle", "talk": false})
	mara.scripted_anim = "run"
	await room.walk_to(mara, eli.position + Vector2(6, 34), 190.0)      # past Nico and round Eli: the three of them can all be seen
	await room.walk_to(mara, eli.position + Vector2(28, 3), 120.0)
	if not _valid(room):
		return
	mara.scripted_anim = ""
	mara.facing = -1
	var hug := _line_of("eli_found", "Mara hugs him")
	await _say_with(room, "eli_found", {_line_of("eli_found", "You IDIOT!"): func(): eli.facing = 1,
		hug: func():
			if world.dialogue.active:
				room.pair_start("eli", "mara", "squeeze", eli.position + Vector2(11.4, 1)),
		hug + 1: _after_the_hug.bind(room, eli)})
	if not _valid(room):
		return
	room.release_camera()
	GameState.set_flag("found_eli")
	_note("eli_truth")
	_set_stage("rook")
	await _night_kit(room)
	if not _valid(room):
		busy = false
		return
	_walk_off(room, eli, Vector2(-40, eli.position.y))
	_walk_off(room, mara, Vector2(-40, mara.position.y))
	room.set_cutscene(false)
	busy = false
	world.autosave()

## They let go, and both of them look at Nico.
func _after_the_hug(room: Node, eli: NPC) -> void:
	room.pair_end(not world.dialogue.active)
	while _valid(room) and is_instance_valid(eli) and not eli.visible:
		await get_tree().physics_frame
	if _valid(room) and is_instance_valid(eli):
		eli.facing = -1

# ---------------------------------------------------------------- ending
func _rook_ending(room: Node) -> void:
	var burst := _line_of("rook_defeat", "burst through the door")
	if await _say_part("rook_defeat", 0, burst):
		var came := _burst_in(room)
		if await _say_part("rook_defeat", burst, burst + 1):
			var t := 0
			while _valid(room) and t < 150 and came.any(func(c): return is_instance_valid(c[0]) and c[0].position.distance_to(c[1]) > 4.0):
				t += 1
				await get_tree().physics_frame
			if _valid(room):
				await _say_part("rook_defeat", burst + 1)
	if not _valid(room):
		return
	GameState.defeat_boss("rook")
	GameState.give_key("ledger")
	GameState.set_flag("act3_done")
	_note("ending")
	await SceneFlow.fade_out(1.0)
	world.room.set_cutscene(false)
	world._load_room("int_diner", "south")
	await _ending_in_town(world.room)

## From the diner on. It is saved now: `act3_done` while the stage is still "rook" says that the story stands here, and whoever closes
## the game during these pictures sees them again (on_room_enter) without another fight.
func _ending_in_town(diner: Node) -> void:
	busy = true
	Audio.play_music("ending", 1.0)
	diner.set_cutscene(true)
	GameState.hp = GameState.max_hp()
	SaveService.save_game()
	_seat_ending_guests(diner)
	diner.player.position = ENDING_NICO
	diner.player.facing = 1
	var jett: NPC = diner.find_npc("jett")
	if jett:
		jett.position.y = ENDING_NICO.y
		jett.home = jett.position
	await SceneFlow.fade_in(0.8)
	await world.dialogue.play(ending_diner_lines())
	await get_tree().create_timer(0.8).timeout
	if GameState.has_flag("tess_raid_done"):
		await _tess_epilogue()
	await _act_four()

## Price, Mara and Eli come running from the office. Price goes to the free side of Rook; the other two stop a few steps from Nico, Mara
## ahead, or behind Price when Nico stands with his back to the hall. Returns [[who, where to], ..].
func _burst_in(room: Node) -> Array:
	var p: Actor = room.player
	var him := p.position + Vector2(56.0 if p.position.x < room.width - 90.0 else -56.0, 0)
	for a in room.actors:
		if a is Boss:
			him = a.position
	var side := -1.0 if p.position.x <= him.x else 1.0      # where Nico is, seen from Rook
	var price := Vector2(him.x - side * 42.0, him.y - 5.0)
	var row := minf(price.x, p.position.x)                  # they come from the west and stop west of everybody
	var dir := -1.0
	if row - 90.0 < 26.0:                                   # no floor there: past them, and round
		row = maxf(price.x, p.position.x)
		dir = 1.0
	var spots := {"price": price, "mara": Vector2(row + dir * 48.0, p.position.y + 3.0), "eli": Vector2(row + dir * 82.0, p.position.y - 7.0)}
	Audio.sfx("door_slam")
	room.shake(2.0)
	var out: Array = []
	for id in spots:
		var to: Vector2 = spots[id]
		to.y = clampf(to.y, room.walk_top + 8.0, 276.0)
		var n: NPC = room.spawn_npc(id, id, Vector2(maxf(room.cam_left(), 0.0) - 26.0 - 30.0 * out.size(), to.y - 8.0), {"mode": "idle", "talk": false, "facing": 1})
		out.append([n, to])
		_run_in(room, n, to, int(signf(him.x - to.x)))
	return out

func _run_in(room: Node, n: NPC, to: Vector2, look: int) -> void:
	await room.walk_to(n, to, maxf(185.0, n.position.distance_to(to) / 2.2))      # all of them are there before anybody speaks
	if _valid(room) and is_instance_valid(n):
		n.facing = look

## Rook is beaten, the diner was full, the 6:15 has gone. Somebody is hammering outside: the story goes on.
func _act_four() -> void:
	await SceneFlow.fade_out(0.9)
	if world.room:
		world.room.set_cutscene(false)
	GameState.set_stage("a4_west")      # only now: the men with the hammers must not stand in the pictures before
	GameState.hp = GameState.max_hp()
	busy = false
	world._load_room("int_diner", "south")
	Act4.begin()
	world.autosave()
	world.hud.show_card("ACT IV", "WEST", UIKit.MUSTARD)
	await SceneFlow.fade_in(1.0)

## The cards after the last scene of the story, the numbers of the run, the credits. `over_room`: the room that is loaded is
## the picture behind them, instead of the one of the title.
func ending_cards(lines: Array, over_room: bool = false) -> void:
	var overlay := _ending_backdrop()
	world.ui_layer.add_child(overlay)
	world.ui_layer.move_child(overlay, 0)
	overlay.visible = not over_room
	var photos: PhotoPile = null
	if PhotoPile.wanted(lines):
		photos = PhotoPile.new()
		photos.still = Settings.flash < 0.5
		world.ui_layer.add_child(photos)
		world.ui_layer.move_child(photos, world.dialogue.get_index())       # over the black bars, under the words
		photos.follow(world.dialogue)
	Audio.play_music("ending", 1.0)
	await SceneFlow.fade_in(0.8)
	await world.dialogue.play(lines)
	if photos and world.dialogue.idx >= lines.size():        # looked at to the end, not skipped
		photos.leave_a_light(SceneFlow.top_layer())
	await SceneFlow.fade_out(0.8)
	if photos:
		await photos.light_out()
		photos.queue_free()
	overlay.visible = true              # the town stands behind the numbers; it goes with the world, on the way to the credits
	GameState.hp = GameState.max_hp()
	SaveService.save_game()
	credits_return = "world"
	SceneFlow.fade_in(0.6)              # and light: the dark sheet lies over every menu and would take each touch
	await world.show_run_summary()
	busy = false
	SceneFlow.goto("res://scenes/credits.tscn", 1.0)

# ---------------------------------------------------------------- Tess
## Tess Navarro's story runs through the main path: met on Kettle Street, the list after Duke, the argument on the
## Neon Mile, the truth on Rosie's roof, the raid on her radio booth, and the 6:15 the morning after. Every beat is
## keyed to a flag or a stage, so a skipped or interrupted scene and a save from before 1.6 land in the same place.
const TESS_SHOP_X := 1030.0
const TESS_BOOTH := Vector2(196, 238)
const TESS_DINER_SEAT := Vector2(102, 250)      # the right-hand bench of the booth, facing the table
const TESS_BUS_STOP := Vector2(176, 246)
const TESS_ON_ROOF := "stage==underline & tess_roof_done"      # she broadcasts from up there until the Gray Jackets come (encounters.json)
const KETTLE_THINGS := "res://scripts/core/kettle_things.gd"      # the bus, the morning, the card on the counter
const TESS_BUS_BENCH := Vector2(150, 223)
## Rosie's two lawn chairs (painted at the back wall of the roof): the ground point of whoever sits in one.
const ROOF_CHAIRS := [Vector2(330, 214), Vector2(362, 214)]

## Wait for every visible enemy in the room to go down. Returns false if the room went away.
func _await_clear(room: Node, list: Array) -> bool:
	while _valid(room):
		var alive := false
		for e in list:
			if is_instance_valid(e) and not e.dead:
				alive = true
		if not alive:
			return true
		await get_tree().physics_frame
	return false

func _tess_reunion(room: Node) -> void:
	busy = true
	while _valid(room) and room.combat_active():
		await get_tree().physics_frame
	if not _valid(room):
		return
	var p: Player = room.player
	var early := not GameState.has_flag("boss_duke")
	if early:
		# Two Chain Dogs working down their list, bricks in hand, in front of Rosie's shutter
		room.set_cutscene(true)
		room.focus_camera(TESS_SHOP_X)
		var d1: Enemy = room.spawn_enemy("dogs_brawler", Vector2(TESS_SHOP_X + 30, 246), {})
		var d2: Enemy = room.spawn_enemy("dogs_flanker", Vector2(TESS_SHOP_X + 70, 280), {})
		for d in [d1, d2]:
			d.facing = -1
			d.leash = true
		await _wait(room, 0.4)
		if not _valid(room):
			return
		await _say("tess_reunion_pre")
		if not _valid(room):
			return
		room.release_camera()
		room.set_cutscene(false)
		room.lock_exits(true, "Chain Dogs at Rosie's window!")
		if not await _await_clear(room, [d1, d2]):
			return
		room.lock_exits(false)
		if not await _wait(room, 0.6):
			return
	room.set_cutscene(true)
	GameState.set_flag("tess_out")      # she comes out to him: nobody stands in the window until she is back inside
	GameState.set_flag("tess_met")
	room.vis.refresh_state()      # the shutter goes up
	var t: NPC = room.spawn_npc("tess", "tess", Vector2(TESS_SHOP_X + (0.0 if early else 36.0), 230 if early else 238), {"mode": "idle", "talk": false, "facing": -1})
	t.equip_weapon("bat" if early else "broom")
	if early:
		t.weapon_spr.visible = false      # on her shoulder it is part of her picture
		room.act(t, "bat", -1)
	await room.walk_to(p, Vector2(TESS_SHOP_X - 52, 268), 85.0)
	if not _valid(room):
		return
	p.facing = 1
	if early:
		room.act(t, "bat_tap", -1)      # so that he sees what she has there
		Audio.sfx("bat_tap", -8.0)
	await _say("tess_reunion" if early else "tess_reunion_late")
	if not _valid(room):
		return
	_note("tess")
	t.weapon_spr.visible = true      # she takes it in with her
	var door := Vector2(TESS_SHOP_X, 219)
	t.create_tween().tween_property(t, "modulate:a", 0.0, 0.25).set_delay(t.position.distance_to(door) / 80.0)
	await room.walk_to(t, door, 50.0)
	if _valid(room) and is_instance_valid(t):
		room.remove_npc(t)
	if not _valid(room):
		return
	GameState.set_flag("tess_out", false)
	room.vis.refresh_state()      # and there she is at work again
	room.set_cutscene(false)
	busy = false
	world.autosave()

func _tess_list(room: Node) -> void:
	busy = true
	room.set_cutscene(true)
	await _wait(room, 0.3)
	if not _valid(room):
		return
	var t: NPC = room.find_npc("tess")
	var spot := Vector2(t.position.x - 34, 264) if t else Vector2(348, 264)      # within reach across the counter
	if t:
		t.facing = -1
	await room.walk_to(room.player, spot, 85.0)
	if not _valid(room):
		return
	room.player.facing = 1
	await _say("tess_list")
	if not _valid(room):
		return
	GameState.set_flag("tess_list_done")
	_note("tess_deed_claim")
	_set_stage("market")
	room.set_cutscene(false)
	busy = false
	world.autosave()

func _tess_neon(room: Node) -> void:
	busy = true
	while _valid(room) and room.combat_active():
		await get_tree().physics_frame
	if not _valid(room):
		return
	var p: Player = room.player
	room.set_cutscene(true)
	var cx := clampf(p.position.x + 110.0, 200.0, room.width - 200.0)
	var tess := _spawn_ally(room, "tess", Vector2(cx, 276))
	tess.display_name = "Tess"
	tess.facing = 1
	var saints: Array = []
	for s in [["saints_brawler", Vector2(cx + 70, 250)], ["saints_flanker", Vector2(cx + 96, 300)], ["saints_weapon", Vector2(cx + 128, 270)]]:
		var e: Enemy = room.spawn_enemy(s[0], room.clamp_ground(s[1]), {})
		e.facing = -1
		e.leash = true
		saints.append(e)
	await _wait(room, 0.4)
	if not _valid(room):
		return
	await _say("tess_neon_pre")
	if not _valid(room):
		return
	room.set_cutscene(false)
	room.lock_exits(true, "Help Tess!")
	if not await _await_clear(room, saints):
		return
	if not await _wait(room, 0.6):
		return
	room.set_cutscene(true)
	room.lock_exits(false)      # not before: whoever ran on now would have to do it all again
	# She stops fighting and becomes a person in the street again
	var at: Vector2 = tess.position if is_instance_valid(tess) else Vector2(cx, 276)
	if is_instance_valid(tess):
		room.remove_actor(tess)
	var t: NPC = room.spawn_npc("tess", "tess", at, {"mode": "idle", "talk": false, "facing": -1})
	var side := -1.0 if p.position.x < at.x else 1.0
	if at.x + 46.0 * side < 26.0 or at.x + 46.0 * side > room.width - 26.0 or room.point_blocked(Vector2(at.x + 46.0 * side, at.y + 6), 8.0):
		side = -side      # a wall is there
	await room.walk_to(p, Vector2(at.x + 46.0 * side, at.y + 6), 85.0)
	if not _valid(room):
		return
	p.facing = -int(side)
	room.act(t, "bat", int(side))
	await _say_with(room, "tess_neon", {_line_of("tess_neon", "She walks off"): _tess_goes.bind(room, t, -side)})
	if not _valid(room):
		return
	GameState.set_flag("tess_neon_done")
	room.set_cutscene(false)
	busy = false
	world.autosave()

const ROOF_LAMPS := [[Vector2(57, 175), 54.0, 0.5]]      # over the door of the stairs

## Away from him, the bat on her shoulder, while the line about it is read.
func _tess_goes(room: Node, t: NPC, way: float) -> void:
	if _valid(room) and is_instance_valid(t):
		room.act(t, "bat_walk", int(way))
		_walk_off(room, t, Vector2(room.cam_left() - 40.0 if way < 0.0 else room.cam_right() + 40.0, t.position.y))

func _tess_roof(room: Node) -> void:
	busy = true
	room.set_cutscene(true)
	await _wait(room, 0.3)
	if not _valid(room):
		return
	var t: NPC = room.find_npc("tess")
	var spot := Vector2(t.position.x - 34, 264) if t else Vector2(348, 264)      # within reach across the counter
	if t:
		t.facing = -1
	await room.walk_to(room.player, spot, 85.0)
	if not _valid(room):
		return
	room.player.facing = 1
	await _say("tess_roof_shop" if GameState.has_flag("tess_neon_done") else "tess_roof_shop_plain")
	if not _valid(room):
		return
	GameState.take_key("transmitter_tube")
	GameState.set_flag("tess_roof_done")
	await SceneFlow.fade_out(0.7)
	room.set_cutscene(false)
	world._load_room("oq_roof", "south")
	var roof: Node = world.room
	busy = true
	roof.set_cutscene(true)
	# He is in the orange lawn chair, she still has the headphones on; the notes in dialogue.json seat her next to him
	roof.player.position = ROOF_CHAIRS[1]
	var t2: NPC = roof.spawn_npc("tess", "tess", ROOF_CHAIRS[0], {"mode": "idle", "talk": false, "facing": 1})
	roof.act(roof.player, "sit", -1)
	roof.act(t2, "headphones", 1)
	roof.focus_camera(320)
	await SceneFlow.fade_in(0.8)
	if not _valid(roof):
		return
	await _say("tess_roof")
	if not _valid(roof):
		return
	GameState.give_gear("rosie_mixtape")
	_note("tess_truth")
	_set_stage("underline")
	# they get up and stay until midnight; she goes on the air from up here, he listens and looks at the red lamp on the mast
	roof.walk_to(t2, Vector2(318, 266), 70.0)
	await roof.walk_to(roof.player, Vector2(368, 268), 70.0)
	if not _valid(roof):
		return
	await SceneFlow.fade_out(0.7)
	if not _valid(roof):
		SceneFlow.fade_in(0.3)
		return
	roof.act(t2, "headphones", 1)
	roof.act(roof.player, "look_up", 1)
	var lamps := _night(roof, ROOF_LAMPS, -25.0, 0.6)      # (the light lies between the two; it was evening before)
	Audio.sfx("radio_static", -14.0)
	await SceneFlow.fade_in(0.8)
	if _valid(roof):
		await _say("tess_radio_3")
	await SceneFlow.fade_out(0.7)
	if _valid(roof):      # the next evening
		_day(roof, lamps)
		roof.act(t2, "")
		roof.act(roof.player, "")
	await SceneFlow.fade_in(0.8)
	if not _valid(roof):
		return
	await _say("act3_card")
	if not _valid(roof):
		return
	if is_instance_valid(t2):
		t2.talkable = true
	roof.release_camera()
	roof.set_cutscene(false)
	busy = false
	world.autosave()

func _tess_raid(room: Node) -> void:
	busy = true
	var p: Player = room.player
	room.set_cutscene(true)
	var t: NPC = room.find_npc("tess")
	if t == null:
		t = room.spawn_npc("tess", "tess", TESS_BOOTH, {"mode": "idle", "talk": false, "facing": 1})
	t.rest_pose = "headphones"      # on the air through the whole fight, and again when Nico has left for the bridge
	var mott: Enemy = room.spawn_enemy("sergeant", Vector2(500, 290), {"hp_mult": 2.0})
	mott.facing = -1
	var guards: Array = [mott]
	for g in [["grays_weapon", Vector2(560, 252)], ["grays_brawler", Vector2(580, 320)]]:
		var e: Enemy = room.spawn_enemy(g[0], g[1], {"tier": 5})
		e.facing = -1
		guards.append(e)
	await _wait(room, 0.5)
	if not _valid(room):
		return
	if GameState.has_flag("tess_raid_seen"):      # he is back for a second try, and they have not stopped talking either
		await _say_part("tess_raid_pre", _line_of("tess_raid_pre", "cut that wire"))
	else:
		await _say("tess_raid_pre")
	if not _valid(room):
		return
	GameState.set_flag("tess_raid_seen")
	room.set_cutscene(false)
	Audio.play_music("boss", 0.5)
	room.boss_actors = [mott]
	room.boss_active = true
	world.boss_bar([mott])
	room.lock_exits(true, "Not while they're after Tess!")
	if not await _await_clear(room, guards):
		return
	room.boss_active = false
	room.boss_actors.clear()
	world.boss_bar(null)
	if not await _wait(room, 0.8):
		return
	room.set_cutscene(true)
	room.lock_exits(false)
	Audio.play_music("safe_hub", 1.0)
	await room.walk_to(p, Vector2(TESS_BOOTH.x + 56, 262), 85.0)
	if not _valid(room):
		return
	p.facing = -1
	var switch := _line_of("tess_raid_after", "ON AIR")
	var on := await _say_part("tess_raid_after", 0, switch)
	room.vis.show_state("on_air")
	if on:
		Audio.sfx("lamp_on")
		await _say_part("tess_raid_after", switch)
	if not _valid(room):
		return
	GameState.take_key("rosie_deed")
	GameState.set_flag("tess_raid_done")
	_note("tess_deed")
	_set_stage("floodgate")
	if is_instance_valid(t):
		t.talkable = true
	room.set_cutscene(false)
	busy = false
	world.autosave()

## The morning after: Kettle Street, the bus stop, 6:14. Plays inside the ending, so it neither saves nor changes the
## room the save points at (the caller puts that back to the diner).
func _tess_epilogue() -> void:
	await SceneFlow.fade_out(0.9)
	if world.room:
		world.room.set_cutscene(false)
	world._load_room("oq_kettle", "door:diner")
	var street: Node = world.room
	busy = true
	street.set_cutscene(true)
	var rider: NPC = street.find_npc("oq_busrider")
	if rider:
		street.remove_npc(rider)
	street.player.position = TESS_BUS_STOP + Vector2(24, -14)
	street.player.facing = -1
	var t: NPC = street.spawn_npc("tess", "tess", TESS_BUS_BENCH, {"mode": "idle", "talk": false, "facing": 1})
	street.act(t, "sit")            # on the bench where she once waited with two suitcases
	street.focus_camera(TESS_BUS_STOP.x + 142, 1.25)
	var bus: Node2D = load(KETTLE_THINGS).Bus.new()
	bus.sheet = load(KETTLE_THINGS).Morning.over(street)
	street.world_node.add_child(bus)
	bus.visible = false
	Audio.play_music("ending", 1.0)
	await SceneFlow.fade_in(1.0)
	if not _valid(street):
		await over_for_good
	await _the_6_15(street, bus)
	await get_tree().create_timer(0.8).timeout

## What they say and what the bus does, each in its time: its lamps come round the corner, it rolls in while she says what she has here,
## stands with its door open, and when it has passed them both are still there. SKIP leaves the bus where it is and ends the scene.
func _the_6_15(street: Node, bus: Node2D) -> void:
	const ID := "tess_epilogue"
	var corner := _line_of(ID, "turns the corner")
	var stop := _line_of(ID, "hisses to a stop")
	var away := _line_of(ID, "pulls away")
	if not await _say_part(ID, 0, corner):
		return
	Audio.sfx("bus_horn")
	bus.visible = true
	bus.approach(street, 358.0)
	if not await _say_part(ID, corner, stop - 1):
		return
	bus.roll_in()
	if not await _say_part(ID, stop - 1, stop):
		return
	while _valid(street) and not bus.stands:
		await get_tree().process_frame
	bus.open_door(true)
	if not await _say_part(ID, stop, away):
		return
	bus.pull_away()
	if not await _say_part(ID, away, away + 1):
		return
	while _valid(street) and not bus.gone and bus.position.x + bus.TAIL > TESS_BUS_BENCH.x - 24.0:
		await get_tree().process_frame
	await _say_part(ID, away + 1)

## The ending cards play over the street of the title picture, dimmed: with the sea behind it once the pier burns.
func _ending_backdrop() -> Control:
	var root := ColorRect.new()
	root.color = Color(0.05, 0.03, 0.07)
	root.set_anchors_preset(Control.PRESET_FULL_RECT)
	root.mouse_filter = Control.MOUSE_FILTER_IGNORE
	if TitleStreet.exists():
		var street := TitleStreet.make(GameState.has_flag("a4_lights_done"), false)
		street.still = Settings.flash < 0.5
		street.modulate = Color(0.62, 0.55, 0.6)
		root.add_child(street)
	return root

# ---------------------------------------------------------------- the neighbourhood remembers
## Side jobs that put a guest in the Lucky Spoon for the last scene, most personal first. Each has one line,
## "ending_guest_<quest>" in dialogue.json, and its speaker is the guest. At most ENDING_GUEST_CAP of them speak so
## the scene stays short; with no side jobs done the scene plays exactly as written.
const ENDING_FAVOURS := ["dog", "radio", "mural", "escort", "weights", "punch", "parcels", "score", "cup"]
const ENDING_GUEST_CAP := 3
const ENDING_NICO := Vector2(330, 262)         # beside Mara and Eli, with the counter and Dot before him
const ENDING_SEATS := [Vector2(286, 304), Vector2(452, 316), Vector2(366, 330)]
const ENDING_COMPANIONS := {"alvarez": "biscuit"}

## Quest ids whose guest speaks in the ending, in speaking order. Derived from saved quest states only.
func ending_guests() -> Array:
	var out: Array = []
	for qid in ENDING_FAVOURS:
		if out.size() >= ENDING_GUEST_CAP:
			break
		if Quests.state(qid) == "done" and not Content.lines("ending_guest_" + qid).is_empty():
			out.append(qid)
	return out

## The diner scene with the guests' lines slotted in after Dot's "a full house".
func ending_diner_lines() -> Array:
	var lines: Array = Content.lines("ending_diner").duplicate()
	var at := mini(1, lines.size())
	for qid in ending_guests():
		for l in Content.lines("ending_guest_" + qid):
			lines.insert(at, l)
			at += 1
	if GameState.has_flag("tess_raid_done"):
		var after := -1
		for i in lines.size():
			if str(lines[i][0]) == "nico" and "keep an eye on you two" in str(lines[i][2]):
				after = i
		if after >= 0:
			var k := after + 1
			for l in Content.lines("ending_diner_tess"):
				lines.insert(k, l)
				k += 1
	return lines

## The ending cards, with Tess's after Mara's once her shop is won back.
func ending_card_lines() -> Array:
	var lines: Array = Content.lines("ending_cards").duplicate()
	if GameState.has_flag("tess_raid_done"):
		var at := lines.size()
		for i in lines.size():
			if str(lines[i][0]) == "mara":
				at = i + 1
		for l in Content.lines("ending_card_tess"):
			lines.insert(at, l)
			at += 1
	return lines

## Guests are only in the diner for the scene itself; afterwards everyone is back in their usual place.
func _seat_ending_guests(diner: Node) -> void:
	# game_complete is already set here, but Price's postgame booth (Cold Cases) opens after the ending, not during it
	var booth: Variant = diner.find_npc("price")
	if booth != null:
		diner.remove_npc(booth)
	if GameState.has_flag("tess_raid_done") and diner.find_npc("tess") == null:
		diner.spawn_npc("tess", "tess", TESS_DINER_SEAT, {"mode": "idle", "talk": false, "facing": -1, "pose": "sit"})
	var i := 0
	for qid in ending_guests():
		var who := str(Content.lines("ending_guest_" + qid)[0][0])
		var seat: Vector2 = ENDING_SEATS[i % ENDING_SEATS.size()]
		i += 1
		if diner.find_npc(who) != null:
			continue
		var face := 1 if seat.x < 380.0 else -1
		diner.spawn_npc(who, who, seat, {"mode": "idle", "talk": false, "facing": face})
		if ENDING_COMPANIONS.has(who):
			var pal: String = ENDING_COMPANIONS[who]
			diner.spawn_npc(pal, pal, seat + Vector2(22 * face, 6), {"mode": "idle", "talk": false, "facing": face})

## Where a room's data puts an NPC in the current story state, so a scene and every later visit agree.
func _npc_spot(room_id: String, npc_id: String) -> Variant:
	for n in Content.encounters.get(room_id, {}).get("npcs", []):
		if str(n.get("id", "")) != npc_id or not GameState.check(str(n.get("requires", ""))):
			continue
		if n.has("hide_if") and GameState.check(str(n.hide_if)):
			continue
		return Vector2(float(n.x), float(n.y))
	return null

const MURAL_ROOM := "cm_gate"
const MURAL_VIEW_X := 392.0       # camera centre that frames the whole wall under the market arch

func _kiki(room: Node, npc: NPC) -> void:
	var was_done := Quests.state("mural") == "done"
	await _side_job(npc, "mural", "", "mural_offer", "mural_wait", "mural_return")
	if not was_done and Quests.state("mural") == "done":
		await _mural_unveil(room, npc)

## Wet Paint, finished: the wall is repainted while Nico is still there (a short fade stands in for an afternoon's
## work). Nothing here is state of its own. The finished wall, Kiki's place beside it and her new line all follow
## from quest:mural=done, so later visits, older saves and a skipped or interrupted scene all show the same thing.
func _mural_unveil(room: Node, kiki: NPC) -> void:
	GameState.set_flag("mural_seen")
	if not _valid(room):
		return
	room.set_cutscene(true)
	room.focus_camera(MURAL_VIEW_X)
	await SceneFlow.fade_out(0.35)
	if _valid(room):
		room.vis.refresh_state()
		var spot = _npc_spot(room.room_id, "kiki")
		if spot != null and is_instance_valid(kiki):
			kiki.position = spot
			kiki.home = spot
			kiki.facing = -1
		room.player.facing = -1
	await SceneFlow.fade_in(0.45)
	if not _valid(room):
		return
	await _say("mural_unveil")
	if not _valid(room):
		return
	room.release_camera()
	room.set_cutscene(false)
	world.autosave()

## The finished wall seen for the first time without the scene above (a save from before it existed, or the scene
## was cut short): say what changed, once.
func _mural_notice(room: Node) -> void:
	if room.room_id != MURAL_ROOM or GameState.has_flag("mural_seen") or Quests.state("mural") != "done":
		return
	GameState.set_flag("mural_seen")
	world.toast("Kiki's mural is finished. The Market Gate wall is hers again.", UIKit.CASHC)

## Static on the Line, repaid before Rook: Ines's night crew sends a kit in with Mara. It is the pickup
## encounters.json keeps in the Holding Office (same persist key), dropped here so it is on the floor straight away.
## Data decides if it exists and remembers when it was taken, so it can never be handed out twice.
func _night_kit(room: Node) -> void:
	for p in Content.encounters.get(room.room_id, {}).get("pickups", []):
		if str(p.get("id", "")) != "night_kit" or not p.has("key"):
			continue
		var persist := "%s:pk:night_kit" % room.room_id
		if GameState.is_collected(persist) or not GameState.check(str(p.get("requires", ""))):
			return
		for pk in room.pickups:
			if is_instance_valid(pk) and pk.persist_key == persist:
				return
		await _say("eli_found_radio")
		if _valid(room):
			room.spawn_key(str(p.key), Vector2(float(p.x), float(p.y)), persist)
		return

# ---------------------------------------------------------------- the Underline (Act III opener)
func _ul_enter(room: Node) -> void:
	busy = true
	GameState.set_flag("ul_entered")
	room.set_cutscene(true)
	world.hud.show_card("The Underline", "Kessler St. Station  -  closed 1971", Color(0.55, 0.85, 0.75))
	await _wait(room, 0.8)
	if not _valid(room):
		return
	await _say("ul_enter")
	room.set_cutscene(false)
	busy = false

func _ul_mid(room: Node) -> void:
	GameState.set_flag("ul_mid_seen")
	room.impulse(Vector2(0, 1), 0.6)
	Audio.sfx("alarm", -12.0)
	await _say("ul_mid")

# ---------------------------------------------------------------- Storage Floor: the shutter run
## The east shutter starts coming down. Reach the door in time and the door crew is skipped (with a bonus that
## stands in for the fight); miss it and the shutter has to be forced by beating that crew. Either way the
## room is finished: nothing here can leave the way shut.
const SHUTTER_SECONDS := 24.0
const SHUTTER_BONUS_XP := 300
const SHUTTER_BONUS_CASH := 40

func _storage_run(room: Node) -> void:
	var p: Player = room.player
	Audio.sfx("alarm", -6.0)
	world.toast("The office shutter is coming down! Get to the east door.", UIKit.DANGER)
	var foes: Array = []
	for id in ["grays_flanker", "grays_flanker", "grays_heavy"]:
		foes.append(_spawn_from_side(room, id, 1))
		if not await _wait(room, 0.3):
			return
	var left := SHUTTER_SECONDS * (1.35 if Settings.difficulty == "relaxed" else 1.0)
	var made_it := false
	while _valid(room):
		if not get_tree().paused and not room.cutscene and not world.dialogue_active():
			left -= Actor.DT
		world.hud.set_timer("SHUTTER %d" % int(ceil(maxf(left, 0.0))))
		if p.position.x >= room.width - 70.0 and not p.dead:
			made_it = true
			break
		if left <= 0.0:
			break
		await get_tree().physics_frame
	if not _valid(room):
		return
	world.hud.set_timer("")
	if made_it:
		GameState.set_flag("storage_run_done")
		GameState.add_cash(SHUTTER_BONUS_CASH)
		GameState.add_xp(SHUTTER_BONUS_XP)
		Audio.sfx("quest_update")
		world.toast("Under the shutter!  +%d XP  +$%d" % [SHUTTER_BONUS_XP, SHUTTER_BONUS_CASH], UIKit.CASHC)
		world.autosave()
		return
	Audio.sfx("metal_clang")
	room.lock_exits(true, "The shutter is down. Beat the door crew to raise it!")
	world.toast("The shutter slams down. Beat the door crew to raise it.", UIKit.DANGER)
	for id in ["grays_heavy", "grays_blocker"]:
		foes.append(_spawn_from_side(room, id, 1))
		if not await _wait(room, 0.3):
			return
	while _valid(room):
		var alive := false
		for e in foes:
			if _alive(e):
				alive = true
		if not alive:
			break
		await get_tree().physics_frame
	if not _valid(room):
		return
	GameState.set_flag("storage_run_done")
	room.lock_exits(false)
	Audio.sfx("door")
	world.toast("The shutter grinds back up.")
	world.autosave()

# ---------------------------------------------------------------- side jobs (simple fetch/defeat pattern)
## Offer -> wait -> return. key == "" means the quest advances some other way (waves, counters).
func _side_job(npc: NPC, qid: String, key: String, offer: String, wait_line: String, ret: String) -> void:
	if Quests.is_active(qid) and Quests.step(qid) >= 1 and (key == "" or GameState.has_key(key)):
		await _say(ret)
		if key != "":
			GameState.take_key(key)
		Quests.complete(qid)
		return
	if Quests.is_active(qid):
		await _say(wait_line)
		return
	if Quests.available(qid):
		await _say(offer)
		Quests.start(qid)
		return
	await _chat(npc)

func _sal(npc: NPC) -> void:
	var keys := ["weight_pier", "weight_iron", "weight_neon"]
	if Quests.is_active("weights") and Quests.step("weights") >= 1:
		await _say("weights_return")
		for k in keys:
			if GameState.has_key(k):
				GameState.take_key(k)
		GameState.set_flag("weights_returned")
		Quests.complete("weights")
		return
	await _side_job(npc, "weights", "", "weights_offer", "weights_wait", "weights_return")

# ---------------------------------------------------------------- Benny's ladder (Rec Center)
func _benny(room: Node, npc: NPC) -> void:
	if _benny_lesson_due():
		if await _benny_lesson(room):
			return
	if not GameState.has_flag("boss_duke"):
		var pre: Dictionary = Content.shops.get(npc.shop, {})
		var pc: int = await world.ask([npc.npc_id, "neutral", pre.get("greet", "Take a look.")], ["Shop", "Spar a round", "Chat", "Leave"])
		match pc:
			0: await world.open_shop(npc.shop)
			1:
				busy = false
				await _spar(room, false)
			2: await _chat(npc)
		return
	var shop: Dictionary = Content.shops.get(npc.shop, {})
	var best := int(GameState.stats.get("ladder_best", 0))
	var label := "Ladder" if best == 0 else ("Ladder (best: bout %d)" % best if best < 9 else "Ladder (champion)")
	var line := [npc.npc_id, "happy", shop.get("greet", "What can I do for you?")]
	var choice: int = await world.ask(line, ["Shop", label, "Chat", "Leave"])
	match choice:
		0: await world.open_shop(npc.shop)
		1:
			if not GameState.has_flag("ladder_offered"):
				GameState.set_flag("ladder_offered")
				await _say("ladder_offer")
			busy = false
			await _ladder(room)
		2: await _chat(npc)

# ---------------------------------------------------------------- opening favours (Dot's plate, Benny's lesson)
## Offered once. New games get it whenever they first talk to Dot; saves from before this opening only get
## it while they are still in the Old Quarter chapter, so nobody is pushed back into a tutorial.
func _dot_meal_due() -> bool:
	return not GameState.has_flag("dot_meal_done") and (GameState.has_flag("tutor_v2") or not GameState.has_flag("boss_duke"))

## A plate on the house: shows that food heals and that a dish can add a permanent bonus.
func _dot_meal(room: Node) -> void:
	await _say("dot_meal_offer")
	if not _valid(room):
		return
	# The flag goes first and the game saves straight after, so the plate can never be served twice.
	GameState.set_flag("dot_meal_done")
	var res: Dictionary = GameState.consume("pancakes")
	room.player.refresh_stats()
	Audio.sfx("eat")
	var gain := int(res.bonus.get("hp", 0))
	var perm := ("Max HP +%d for good." % gain) if gain > 0 else "You've had all the lasting good pancakes can do."
	if int(res.heal) > 0:
		world.toast("Pancake Stack: +%d HP. %s" % [int(res.heal), perm], UIKit.CASHC)
	else:
		world.toast("Already at full health. %s" % perm, UIKit.CASHC)
	world.tutor.notify("eat")
	world.tutor.arm("food")
	world.autosave()
	await _say("dot_meal_after")

func _benny_lesson_due() -> bool:
	return not GameState.has_flag("benny_lesson_done") and (GameState.has_flag("tutor_v2") or not GameState.has_flag("boss_duke"))

## Benny's first lesson is free: Shoulder Charge, then (optionally) two short sparring rounds.
## Returns true when the conversation is finished, false to fall through to his usual menu.
func _benny_lesson(room: Node) -> bool:
	if GameState.has_skill("shoulder"):
		# Already known (a save from before this opening, or New Game+): nothing to hand out twice.
		GameState.set_flag("benny_lesson_done")
		await _say("benny_lesson_known")
		return false
	await _say("benny_lesson_offer")
	if not _valid(room):
		return true
	var c: int = await world.ask(["benny", "happy", "First lesson is free. Want to try it on a sparring partner?"], ["Take the lesson", "Just teach me the move", "Not now"])
	if c != 0 and c != 1:
		return false
	GameState.set_flag("benny_lesson_done")
	GameState.learn("shoulder")
	Audio.sfx("level_up", -4.0)
	world.toast("Learned Shoulder Charge!", UIKit.MUSTARD)
	world.autosave()
	if c == 1:
		world.tutor.arm_skill("shoulder")
		await _say("benny_lesson_quick")
		return true
	busy = false
	await _spar(room, true)
	return true

var sparring := false

func _spar_partner(room: Node, id: String, nm: String, pos: Vector2) -> Enemy:
	var e: Enemy = room.spawn_enemy(id, pos, {"name": nm, "tier": 1})
	e.leash = true
	e.xp_reward = 0
	e.cash_range = [0, 0]
	e.drops = []
	e.power_mult *= 0.5
	e.aggression = 0.4
	e.max_hp = int(e.max_hp * 1.5)
	e.hp = e.max_hp
	e.min_hp = 1            # sparring partners tap out; they are never knocked out
	e.facing = -1
	return e

func _spar_tap_out(room: Node, e: Enemy) -> void:
	if not _alive(e) or not _valid(room):
		return
	e.team = Actor.TEAM_NEUTRAL
	e.hold = true
	e.invuln = 999
	room.float_text(e.position + Vector2(0, -e.height - 12), "Taps out!", UIKit.CREAM)
	var tw := e.create_tween()
	tw.tween_interval(0.5)
	tw.tween_property(e, "modulate:a", 0.0, 0.5)
	await tw.finished
	if is_instance_valid(e) and _valid(room):
		room.remove_actor(e)

## A sparring round runs until the partner is worn down to a third of their health, or (in the lesson) until
## the thing being taught has actually been done. A knockout ends the session with no penalty.
func _spar_round(room: Node, e: Enemy, tip: String) -> bool:
	var tut: Tutor = world.tutor
	var done_t := 0
	while _valid(room) and not ladder_lost and _alive(e):
		if e.hp <= int(e.max_hp * 0.34):
			break
		if tip != "" and not tut.is_pending(tip):
			done_t += 1
			if done_t > 70:
				break
		await get_tree().physics_frame
	if not _valid(room):
		return false
	await _spar_tap_out(room, e)
	return _valid(room) and not ladder_lost

func _spar(room: Node, lesson: bool) -> void:
	busy = true
	sparring = true
	Playtest.count("sparring")
	ladder_lost = false
	var tut: Tutor = world.tutor
	var p: Player = room.player
	room.lock_exits(true, "Finish the round with Benny's sparring partner first.")
	world.hud.show_card("Sparring", "No stakes. Benny stops it if it goes bad.", UIKit.MUSTARD)
	if lesson:
		tut.arm("run")
		tut.arm("shoulder")
	var ok := await _wait(room, 0.8)
	if ok:
		# Round 1: a patient partner to run at.
		var tully := _spar_partner(room, "dogs_brawler", "Tully", Vector2(570, 318))
		ok = await _spar_round(room, tully, "shoulder" if lesson and tut.is_pending("shoulder") else "")
	if ok:
		await _say("benny_lesson_r2")
		ok = _valid(room)
	if ok:
		# Round 2: a blocker. A full combo, a thrown tire or a step behind gets through the guard.
		if tut.state("blocker") == 0:
			tut.arm("blocker")
		room.spawn_weapon_pickup("tire", Vector2(110, 322), -1, 0.0)
		var brick := _spar_partner(room, "dogs_blocker", "Brick", Vector2(570, 318))
		ok = await _spar_round(room, brick, "blocker" if tut.is_pending("blocker") else "")
	for a in (room.actors.duplicate() if _valid(room) else []):
		if a is Enemy and (a as Enemy).min_hp > 0:
			room.remove_actor(a)
	if _valid(room):
		for pk in room.pickups.duplicate():
			if pk.kind == "weapon" and pk.weapon_id == "tire":
				pk.collect()
		if p.held == "tire":
			p.held = ""
			p.weapon_spr.visible = false
			if p.state == "carry":
				p.set_state("idle")
		room.lock_exits(false)
	sparring = false
	if _valid(room):
		p.refresh_stats()
		await _say("benny_spar_ko" if ladder_lost else ("benny_lesson_end" if lesson else "benny_spar_end"))
	ladder_lost = false
	busy = false
	if world:
		world.autosave()

## Opponents per bout (bout 9 is Mae). Tiers follow the player's level so the ladder stays a challenge.
const LADDER := [
	["dogs_brawler", "dogs_flanker"],
	["rats_brawler", "rats_thrower", "rats_flanker"],
	["yard_heavy", "yard_brawler"],
	["saints_flanker", "saints_flanker", "saints_blocker"],
	["moles_weapon", "moles_brawler", "moles_thrower"],
	["grays_heavy", "grays_blocker"],
	["dogs_weapon", "rats_weapon", "yard_weapon", "saints_weapon"],
	["grays_brawler", "grays_flanker", "moles_heavy", "saints_brawler"],
	["mae"],
]

func _ladder_tier() -> int:
	return clampi(1 + int(GameState.level / 3), 1, 6)

func _ladder(room: Node) -> void:
	busy = true
	ladder_active = true
	ladder_lost = false
	GameState.set_flag("ladder_running")
	var p: Player = room.player
	if p.held != "":
		held_weapon_for_cup = p.held
		p.held = ""
		p.weapon_spr.visible = false
	room.lock_exits(true, "Benny's ladder is on! Win or lose the bout first.")
	world.hud.show_card("Benny's Ladder", "Nine bouts. Nothing off the floor.", UIKit.MUSTARD)
	Audio.play_music("boss", 0.6)
	var cleared := 0
	for bout in LADDER.size():
		if not _valid(room) or ladder_lost:
			break
		var n := bout + 1
		for t in ["BOUT %d" % n, "FIGHT!"]:
			world.hud.set_timer(t)
			Audio.sfx("countdown_tick")
			if not await _wait(room, 0.7):
				return              # he has left for the title in the middle of it; the next street begins without a ladder (World)
		world.hud.set_timer("")
		var list: Array = []
		var k := 0
		for id in LADDER[bout]:
			if id == "mae":
				if not GameState.has_flag("ladder_champion"):
					room.set_cutscene(true)
					await _say("mae_intro")
					room.set_cutscene(false)
				else:
					await _say("mae_rematch")
				var mae: Enemy = _spawn_from_side(room, "mae", 1, {})
				mae.max_hp = int(mae.max_hp * (1.0 + 0.12 * clampf(GameState.level - 10, 0.0, 10.0)))
				mae.hp = mae.max_hp
				world.boss_bar([mae])
				list.append(mae)
			else:
				list.append(_spawn_from_side(room, id, 1 if k % 2 == 0 else -1, {"tier": _ladder_tier()}))
			k += 1
		while _valid(room) and not ladder_lost:
			var alive := false
			for e in list:
				if is_instance_valid(e) and not e.dead:
					alive = true
			if not alive:
				break
			await get_tree().physics_frame
		if not _valid(room):
			return                  # (as above: neither the bar nor the music of Benny's place belongs to the title)
		world.boss_bar(null)
		if ladder_lost:
			for e in list:
				if is_instance_valid(e) and not e.dead:
					room.remove_actor(e)
			break
		cleared = n
		GameState.add_cash(10 * n)
		GameState.add_xp(15 * n)
		if n < LADDER.size():
			GameState.hp = mini(GameState.max_hp(), GameState.hp + int(GameState.max_hp() * 0.3))
			p.refresh_stats()
			world.toast("Bout %d won!  +$%d  HP +30%%" % [n, 10 * n], UIKit.CASHC)
			Audio.sfx("crowd_cheer", -6.0)
		if n == 5 and not GameState.gear.has("ladder_belt"):
			GameState.gear.append("ladder_belt")
			p.refresh_stats()
			world.toast("Benny hands you the Ladder Belt! (DEF +2, HP +10)", UIKit.MUSTARD)
	world.hud.set_timer("")
	GameState.set_flag("ladder_running", false)
	if _valid(room):
		room.lock_exits(false)
	_cup_return_weapon(p)
	ladder_active = false
	if cleared > int(GameState.stats.get("ladder_best", 0)):
		GameState.stats["ladder_best"] = cleared
	if _valid(room):
		if cleared >= LADDER.size():
			Audio.sfx("crowd_cheer")
			if not GameState.has_flag("ladder_champion"):
				await _say("mae_defeat")
				GameState.set_flag("ladder_champion")
				if not GameState.gear.has("iron_wraps"):
					GameState.gear.append("iron_wraps")
				_note("ladder_champ")
				GameState.add_cash(150)
				GameState.add_xp(400)
				world.toast("Iron Wraps (ATK +2, TEC +1), $150, 400 XP", UIKit.MUSTARD)
			else:
				GameState.add_cash(60)
				world.toast("Champion again! +$60", UIKit.CASHC)
		elif ladder_lost:
			await _say("ladder_lose")
	if room and is_instance_valid(room) and room.player:
		room.player.refresh_stats()
	Audio.play_music("safe_hub", 1.0)
	busy = false
	world.autosave()

## Called by World when the player is knocked out during the ladder: no defeat screen, the night just ends.
func ladder_knockout() -> void:
	ladder_lost = true
	GameState.hp = maxi(1, int(GameState.max_hp() * 0.5))

# ---------------------------------------------------------------- conversations
func talk(room: Node, npc: NPC) -> void:
	if busy or world.dialogue.active:
		return
	busy = true
	var id := npc.npc_id
	if await After.talk_first(room, npc) or await Act4.talk(room, npc) or await After.talk(room, npc):
		busy = false
		return
	if not (id == "dot" and _dot_meal_due()) and await Chains.talk(room, npc):
		busy = false
		return
	match id:
		"dot":
			if _dot_meal_due():
				await _dot_meal(room)
			else:
				await _hub_keeper(room, npc)
		"fong", "hank", "gus":
			await _hub_keeper(room, npc)
		"marv":
			if Quests.is_active("score") and not GameState.has_key("arcade_log"):
				await _say("score_marv")
				GameState.give_key("arcade_log")
				_score_clue("marv")
			else:
				await _hub_keeper(room, npc)
		"benny":
			await _benny(room, npc)
		"rosa":
			await _shopkeeper(room, npc)
		"ines":
			await _side_job(npc, "radio", "radio", "radio_offer", "radio_wait", "radio_return")
		"otis":
			await _side_job(npc, "punch", "conductor_punch", "punch_offer", "punch_wait", "punch_return")
		"kiki":
			await _kiki(room, npc)
		"sal":
			await _sal(npc)
		"hollis":
			await _hollis(room, npc)
		"mara":
			await _mara(room, npc)
		"alvarez":
			await _alvarez(room, npc)
		"biscuit":
			await _biscuit(room, npc)
		"teddy":
			await _teddy(room, npc)
		"lacey":
			await _lacey(room, npc)
		"pip":
			await _chat(npc)
			if Quests.is_active("score"):
				_score_clue("pip")
		"townc":
			if room.room_id == "int_arcade" and Quests.is_active("score"):
				await _say("score_teen")
				_score_clue("teen")
			else:
				await _chat(npc)
		"bigmo":
			await _bigmo(room, npc)
		"price":
			if room.room_id == "fr_pumpstation" and not GameState.has_flag("met_price"):      # spoken to before the street is quiet
				await _price_meet(room)
			else:
				await _chat(npc)
		_:
			await _chat(npc)
	busy = false

## What a neighbour says: the first line whose condition holds. Lines with "turn": true take turns with what comes below them: this time
## the first of them, next time the next one, then what the person has always said, then from the top again.
var _turns: Dictionary = {}      # npc id -> the last line of that kind
func _chat(npc: NPC) -> void:
	var opts: Array = Content.npc_talk.get(npc.npc_id, [])
	var last := str(_turns.get(npc.npc_id, ""))
	var past := last == "" or not opts.any(func(o): return str(o.say) == last and GameState.check(o.get("if", "")))
	for o in opts:
		if not past:
			past = str(o.say) == last
			continue
		if GameState.check(o.get("if", "")):
			_turns[npc.npc_id] = str(o.say) if o.get("turn", false) else ""
			await _say(o.say)
			return
	_turns.erase(npc.npc_id)

func _hub_keeper(room: Node, npc: NPC) -> void:
	var shop: Dictionary = Content.shops.get(npc.shop, {})
	var line := [npc.npc_id, "happy", shop.get("greet", "What can I do for you?")]
	var choice: int = await world.ask(line, ["Order food", "Save game", "Chat", "Leave"])
	match choice:
		0:
			await world.open_shop(npc.shop)
		1:
			if SaveService.save_game():
				Audio.sfx("save")
				world.toast("Game saved to slot %d." % SaveService.current_slot, UIKit.CASHC)
			else:
				world.toast("Save failed: " + SaveService.last_error, UIKit.DANGER)
		2:
			await _chat(npc)

func _shopkeeper(_room: Node, npc: NPC) -> void:
	var shop: Dictionary = Content.shops.get(npc.shop, {})
	var line := [npc.npc_id, "neutral", shop.get("greet", "Take a look.")]
	var choice: int = await world.ask(line, ["Shop", "Chat", "Leave"])
	match choice:
		0: await world.open_shop(npc.shop)
		1: await _chat(npc)

func _mara(room: Node, npc: NPC) -> void:
	if Quests.is_active("tools") and GameState.has_key("toolbox"):
		await _say("tools_return")
		GameState.take_key("toolbox")
		Quests.complete("tools")
		return
	if Quests.available("tools"):
		await _say("tools_offer")
		Quests.start("tools")
		return
	await _shopkeeper(room, npc)

func _hollis(room: Node, npc: NPC) -> void:
	if npc.escort:
		await _say("escort_start")
		return
	if Quests.available("escort") or Quests.state("escort") == "failed":
		await _say("escort_offer")
		var c: int = await world.ask(["hollis", "neutral", "Will you walk me to Pier Square?"], ["Let's go", "Not right now"])
		if c == 0:
			Quests.start("escort")
			await _say("escort_start")
			room.remove_npc(npc)
			var p: Player = room.player
			var h: NPC = room.spawn_npc("hollis", "hollis", room.clamp_ground(p.position + Vector2(-30, -6)), {"mode": "follow", "escort": true, "hp": 70, "talk": true, "label": "Talk to Mr. Hollis"})
			h.follow_target = p
			world.hint("Lead Mr. Hollis east along the Canal Walk to Pier Square. Enemies will go after him!", 7.0)
		return
	await _shopkeeper(room, npc)

func escort_down(room: Node, n: NPC) -> void:
	if await Chains.escort_down(room, n):
		return
	if not Quests.is_active("escort"):
		return
	Quests.fail("escort")
	await _say("escort_fail")
	if _valid(room) and is_instance_valid(n):
		room.remove_npc(n)

func _escort_arrive(room: Node) -> void:
	if not Quests.is_active("escort"):
		return
	var h: NPC = room.find_npc("hollis")
	if h == null or h.dead:
		return
	busy = true
	await _say("escort_done")
	Quests.complete("escort")
	if _valid(room) and is_instance_valid(h):
		h.mode = "idle"
		await room.walk_to(h, Vector2(200, room.walk_top + 4), 60.0)
		if _valid(room) and is_instance_valid(h):
			room.remove_npc(h)
	busy = false

func _alvarez(room: Node, npc: NPC) -> void:
	if Quests.is_active("dog") and GameState.has_flag("follower_biscuit"):
		await _say("dog_return")
		GameState.set_flag("follower_biscuit", false)
		GameState.take_key("leash")
		Quests.complete("dog")
		var b: NPC = room.find_npc("biscuit")
		if b:
			b.mode = "idle"
			b.follow_target = null
			b.position = npc.position + Vector2(24, 4)
		return
	if Quests.available("dog"):
		await _say("dog_offer")
		Quests.start("dog")
		GameState.give_key("leash")
		return
	await _chat(npc)

func _biscuit(room: Node, npc: NPC) -> void:
	if Quests.is_active("dog") and not GameState.has_flag("dog_found"):
		await _say("dog_found")
		GameState.set_flag("dog_found")
		GameState.set_flag("follower_biscuit")
		Quests.set_step("dog", 1)
		npc.mode = "follow"
		npc.follow_target = room.player
		npc.label_override = "Pet Biscuit"
		return
	Audio.sfx("dog_bark")
	room.float_text(npc.position + Vector2(0, -30), "Arf!", Color.WHITE)

func _teddy(_room: Node, npc: NPC) -> void:
	if Quests.is_active("parcels"):
		if int(GameState.key_items.get("parcel", 0)) >= 3:
			await _say("parcels_return")
			GameState.take_key("parcel", 3)
			Quests.complete("parcels")
		else:
			await _say("parcels_waiting")
		return
	if Quests.available("parcels"):
		await _say("parcels_offer")
		Quests.start("parcels")
		return
	if Courier.unlocked():
		await Courier.talk_teddy()
		return
	await _chat(npc)

func _score_clue(which: String) -> void:
	if not GameState.quests.has("score"):
		return
	var data: Dictionary = GameState.quests.score.get("data", {})
	data[which] = true
	GameState.quests.score["data"] = data
	if data.size() >= 3 and Quests.step("score") == 0:
		Quests.set_step("score", 1)
	elif Quests.step("score") == 0:
		world.toast("Clue noted (%d/3)." % data.size())

func _lacey(_room: Node, npc: NPC) -> void:
	if Quests.available("score"):
		await _say("score_offer")
		Quests.start("score")
		return
	if Quests.is_active("score"):
		if Quests.step("score") < 1:
			await _say("score_ask")
			world.toast("Talk to Pip, Marv and the kid by the back machines first.")
			return
		var c: int = await world.ask(["lacey", "neutral", "Well? Did Pip cheat, or what?"], ["Pip cheated.", "You're lying, Lacey.", "Cabinet 3's joystick is broken. Nobody cheated."])
		if c == 2:
			await _say("score_right")
			GameState.take_key("arcade_log")
			Quests.complete("score")
		else:
			await _say("score_wrong")
			GameState.take_key("arcade_log")
			Quests.complete("score", {"cash": 15, "xp": 30})
		return
	await _chat(npc)

# ---------------------------------------------------------------- Alley Cat Cup
func _bigmo(room: Node, npc: NPC) -> void:
	var go := "cup_go" if room.room_id != "nm_backalley" else "cup_again"      # (in the alley itself there is no door to go through)
	if GameState.has_flag("cup_entry"):
		await _say(go)
		return
	if Quests.available("cup") or Quests.state("cup") == "failed":
		await _say("cup_offer" if Quests.state("cup") != "done" else "bigmo_1")
		var c: int = await world.ask(["bigmo", "happy", "Ten bucks to enter. You in?"], ["I'm in ($10)", "Maybe later"])
		if c == 0:
			if not GameState.spend(10):
				Audio.sfx("deny")
				world.toast("You need $10 for the entry fee.")
				return
			Audio.sfx("purchase")
			if Quests.state("cup") != "done":
				Quests.start("cup")
			GameState.set_flag("cup_entry")
			await _say(go)
		return
	await _chat(npc)

func _cup_start(room: Node) -> void:
	busy = true
	GameState.set_flag("cup_entry", false)
	GameState.set_flag("cup_running")
	room.fired_events.erase("cup_start")      # whoever pays Big Mo again right here plays again right here
	var p: Player = room.player
	if p.held != "":
		held_weapon_for_cup = p.held
		p.held = ""
		p.weapon_spr.visible = false
		world.toast("Big Mo holds onto your %s. No weapons in the Cup!" % Content.weapon(held_weapon_for_cup).get("name", "weapon"))
	room.lock_exits(true, "The Cup is on! No leaving mid-round.")
	Audio.play_music("boss", 0.4)
	for n in ["3", "2", "1", "FIGHT!"]:
		world.hud.set_timer(n)
		Audio.sfx("countdown_tick")
		if not await _wait(room, 0.7):
			return _cup_abort()
	Audio.sfx("crowd_cheer")
	cup_timer = 90.0
	cup_room = room
	var rounds := [
		["saints_brawler", "saints_brawler"],
		["saints_flanker", "saints_flanker", "saints_thrower"],
		["saints_blocker", "saints_brawler", "saints_flanker", "saints_brawler"],
	]
	var won := true
	for i in rounds.size():
		cup_round = i + 1
		world.toast("ROUND %d" % cup_round, UIKit.MUSTARD)
		var list: Array = []
		var k := 0
		for id in rounds[i]:
			list.append(_spawn_from_side(room, id, 1 if k % 2 == 0 else -1, {}))
			k += 1
		while _valid(room) and cup_timer > 0.0:
			var alive := false
			for e in list:
				if is_instance_valid(e) and not e.dead:
					alive = true
			if not alive:
				break
			if not get_tree().paused:
				cup_timer -= get_physics_process_delta_time()
			world.hud.set_timer("%d" % int(ceil(cup_timer)))
			await get_tree().physics_frame
		if not _valid(room):
			return _cup_abort()
		if cup_timer <= 0.0:
			won = false
			for e in list:
				if is_instance_valid(e) and not e.dead:
					room.remove_actor(e)
			break
	world.hud.set_timer("")
	GameState.set_flag("cup_running", false)
	room.lock_exits(false)
	_cup_return_weapon(p)
	if won:
		Audio.sfx("crowd_cheer")
		if int(GameState.quests.get("cup", {}).get("times", 0)) == 0:
			await _say("cup_win")
			Quests.complete("cup")
		else:
			await _say("cup_rematch_win")
			Quests.complete("cup", {"cash": 25, "xp": 40})
	else:
		await _say("cup_lose")
		if Quests.state("cup") != "done":
			Quests.fail("cup")
	Audio.play_music("neon_mile", 1.0)
	busy = false

func _cup_return_weapon(p) -> void:
	if p == null or not is_instance_valid(p):
		held_weapon_for_cup = ""
		return
	if held_weapon_for_cup != "" and is_instance_valid(p):
		p.equip_weapon(held_weapon_for_cup)
	held_weapon_for_cup = ""

func _cup_abort() -> void:
	GameState.set_flag("cup_running", false)
	if world and world.hud:
		world.hud.set_timer("")
	busy = false

# ---------------------------------------------------------------- misc hooks
func on_enemy_defeated(_room: Node, _e: Enemy) -> void:
	pass

func on_prop_event(_e: String, _room: Node) -> void:
	pass

func can_retry_here(room: Node) -> bool:
	if room == null:
		return false
	if room.room_id == "int_records" and GameState.stage == "tess_raid":
		return true
	if Chains.retry_ok(room):
		return true
	return not Content.room(room.room_id).get("safe", false) and room.room_id != "nm_backalley"

func retry_spawn(room: Node) -> String:
	var own: String = Act4.retry_spawn(room)
	if own == "":
		own = After.retry_spawn(room)
	return own if own != "" else GameState.spawn

## `retrying`: Nico gets up where he fell (world.retry_here) rather than at the hub.
func on_defeat_reset(retrying: bool = false) -> void:
	busy = false
	Courier.on_defeat()
	Chains.on_defeat_reset(retrying)
	Act4.on_defeat(world.room if world else null, retrying)
	After.on_defeat(world.room if world else null, retrying)
	if GameState.has_flag("cup_running"):
		GameState.set_flag("cup_running", false)
		if Quests.state("cup") != "done":
			Quests.fail("cup")
		held_weapon_for_cup = ""
		if world and world.hud:
			world.hud.set_timer("")
	if Quests.is_active("escort"):
		Quests.fail("escort")
