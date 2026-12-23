extends OddCall
## RECEPTION: two people dance to the show by the canal, and there is only crackle. Nico looks for the one place where the song comes
## through, holds the radio over his head there and does not move.

const PLACES := [Vector2(330, 238), Vector2(760, 266), Vector2(1100, 266)]
const NAMES := ["w", "m", "e"]
const SONG := 480

var man: NPC
var wife: NPC
var radio_box: AfterThing
var good := 0
var strokes := 0
var _has := false
var _up := false
var _t := 0
var _level := 99.0
var _follow := false
var _tries := 0                      # how often he has held it up

func dress() -> void:
	good = randi() % 3
	wife = person("nc_dancerw", "townd", Vector2(512, 236), {"facing": -1})
	man = person("nc_dancer", "townb", Vector2(488, 238), {"facing": -1})
	radio_box = AfterThing.put(room, "radio_hanger", Vector2(470, 244), {"size": Vector2(22, 30), "color": Color("b8483a")})

func play() -> bool:
	_sound(-24.0)
	if not await say(row.meet):
		return false
	if await choose([{"word": k.short("odd radio"), "at": radio_box, "reach": Vector2(40, 50)}]) < 0:
		return false
	Audio.sfx("radio", -4.0)
	_has = true
	_follow = true
	var danced := 0
	while alive() and danced < SONG:
		if await choose([{"word": k.short("odd hold"), "at": PLACES[good], "reach": Vector2(30, 200)}]) < 0:
			return false
		danced = await _hold(danced)
	if not alive():
		return false
	_up = false
	still()
	room.pair_end()
	if not await wait(60):
		return false
	return await say(row.after)

## They come after him and dance, as long as he stands still. Returns how long they have danced by now. A thumb that is still on the stick
## when he lifts it is no step, and the third time he stands there until the song is over, whatever the thumb does.
func _hold(from: int) -> int:
	_up = true
	_follow = false
	_tries += 1
	var held := 0
	var loose := false
	still("carry")
	var side := 1.0 if man.position.x > nico.position.x else -1.0
	if nico.position.x < 420.0:
		side = 1.0
	var spot := nico.position + Vector2(side * 66.0, 14.0)
	var here := [false, false]
	var t := from
	while alive():
		await get_tree().physics_frame
		if not alive() or get_tree().paused:
			continue
		if room.couple == null:
			here[0] = trail(man, spot + Vector2(-9, 0), 84.0)
			here[1] = trail(wife, spot + Vector2(9, 0), 84.0)
			if here[0] and here[1]:
				man.facing = 1
				wife.facing = -1
				room.pair_start("nc_dancer", "nc_dancerw", "dance", spot)
				if from == 0:
					radio(row.dance[0], false)
				if room.couple == null:
					return SONG
		else:
			t += 1
			if t >= SONG or (t > 260 and pressed()):
				return SONG
		held += 1
		loose = loose or not steering()
		if steering() and (loose or held > 60) and _tries < 3:
			break
	if not alive():
		return t
	Audio.sfx("radio_static", -2.0)
	room.pair_end()
	_up = false
	calm()
	bub(man, k.short("odd wait"), false)
	return t

func tick() -> void:
	_t += 1
	if not _has:
		if _t % 90 == 0:
			Audio.sfx("radio_static", -12.0)
		return
	radio_box.position = nico.position + (Vector2(0, 1) if _up else Vector2(nico.facing * 11.0, 1.0))
	radio_box.lift = 50.0 if _up else 17.0
	var d: float = absf(nico.position.x - PLACES[good].x)
	strokes = 5 if d <= 30.0 else clampi(ceili((400.0 - d) / 92.0), 0, 4)
	Story.world.hud.job.strip(k.short("odd signal"), strokes / 5.0, UIKit.MUSTARD, [0.2, 0.4, 0.6, 0.8])
	_sound([-24.0, -18.0, -14.0, -10.0, -6.0, 0.0][strokes] if not _up or strokes < 5 else 2.0)
	if strokes < 5 and _t % (60 + strokes * 34) == 0:
		Audio.sfx("radio_static", -6.0 - strokes * 4.0)
	if _follow:
		for p in [[man, 74.0], [wife, 98.0]]:
			var dx: float = p[0].position.x - nico.position.x
			var to := Vector2(nico.position.x + signf(dx) * float(p[1]), nico.position.y - 4.0)
			trail(p[0], to if absf(dx) > float(p[1]) + 26.0 or p[0].scripted_anim == "walk" else p[0].position, 72.0, 3.0)

## How loud the song is under the crackle.
func _sound(db: float) -> void:
	if db != _level:
		_level = db
		Audio._song_db = db
		Audio.duck_music(false)

func finished() -> void:
	super.finished()
	for i in 3:
		GameState.set_flag("nc_odd_reception_" + NAMES[i], i == good)

func after() -> void:
	Story.world.hud.job.strip()

func clear() -> void:
	Audio._song_db = 0.0
	Story.world.hud.job.strip()
	if room.couple != null:
		room.pair_end(true)
