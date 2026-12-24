extends Node
## Music with crossfade, pooled SFX with per-sound voice limits, ambient loops, bus volumes.
## Browser note: audio only starts after the first user gesture (title screen waits for a press).

const WebSound := preload("res://scripts/core/web_sound.gd")
const MUSIC_DIR := "res://assets/audio/music/"
const SFX_DIR := "res://assets/audio/sfx/"
const POOL := 18
const MAX_SAME := 3
const MIN_GAP_MS := 35

var _music_a: AudioStreamPlayer
var _music_b: AudioStreamPlayer
var _active_music: AudioStreamPlayer
var _current_music := ""
var _ambient: AudioStreamPlayer
var _current_ambient := ""
var _ambient_tween: Tween
var _pool: Array[AudioStreamPlayer] = []
var _cache: Dictionary = {}
var _last_play: Dictionary = {}
var _tween: Tween
var unlocked := false   # becomes true after first user input (browser autoplay policy)
var _pending_music := ""

func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	_setup_buses()
	_music_a = _make_player("Music", Node.PROCESS_MODE_ALWAYS)
	_music_b = _make_player("Music", Node.PROCESS_MODE_ALWAYS)
	_ambient = _make_player("SFX", Node.PROCESS_MODE_PAUSABLE)
	_active_music = _music_a
	for i in POOL:
		_pool.append(_make_player("SFX", Node.PROCESS_MODE_PAUSABLE))
	Settings.changed.connect(apply_volumes)
	apply_volumes()
	if not OS.has_feature("web"):
		unlocked = true
	else:
		WebSound.repair()

func _input(event: InputEvent) -> void:
	if not unlocked and (event is InputEventKey or event is InputEventMouseButton or event is InputEventScreenTouch or event is InputEventJoypadButton) and event.is_pressed():
		unlocked = true
		if _pending_music != "":
			var m := _pending_music
			_pending_music = ""
			play_music(m, 0.4)

func _setup_buses() -> void:
	for bus_name in ["Music", "SFX"]:
		if AudioServer.get_bus_index(bus_name) == -1:
			var idx := AudioServer.bus_count
			AudioServer.add_bus(idx)
			AudioServer.set_bus_name(idx, bus_name)
			AudioServer.set_bus_send(idx, "Master")

func _make_player(bus: String, mode: int) -> AudioStreamPlayer:
	var p := AudioStreamPlayer.new()
	p.bus = bus
	p.process_mode = mode
	add_child(p)
	return p

func apply_volumes() -> void:
	_set_bus("Master", Settings.master_volume)
	_set_bus("Music", Settings.music_volume)
	_set_bus("SFX", Settings.sfx_volume)

func _set_bus(bus_name: String, v: float) -> void:
	var i := AudioServer.get_bus_index(bus_name)
	if i < 0:
		return
	AudioServer.set_bus_mute(i, v <= 0.001)
	AudioServer.set_bus_volume_db(i, linear_to_db(maxf(v, 0.001)))

func _stream(path: String) -> AudioStream:
	if _cache.has(path):
		return _cache[path]
	var s: AudioStream = null
	if ResourceLoader.exists(path):
		s = load(path)
	_cache[path] = s
	return s

## The web version gets its sounds bit by bit (packs.gd): what was not there may be there now.
func forget_missing() -> void:
	for k in _cache.keys():
		if _cache[k] == null:
			_cache.erase(k)

func play_music(id: String, fade: float = 0.8) -> void:
	if id == _current_music and _active_music.playing:
		return
	if not unlocked:
		_pending_music = id
		_current_music = ""
		return
	var stream := _stream(MUSIC_DIR + id + ".ogg")
	if stream:
		_make_room_for(id)
	_current_music = id
	var old := _active_music
	var new_p := _music_b if old == _music_a else _music_a
	if _tween and _tween.is_valid():
		_tween.kill()
	if stream == null and not old.playing:
		_active_music = new_p
		return
	_tween = create_tween().set_parallel(true)
	if stream:
		if stream is AudioStreamOggVorbis:
			stream.loop = not id in JINGLES
		new_p.stream = stream
		new_p.volume_db = -40.0
		new_p.pitch_scale = 1.0
		var t := Time.get_ticks_msec()
		new_p.play()
		if Time.get_ticks_msec() - t > 30:
			LoadMarks.note("song_%s_began_in_%d" % [id, Time.get_ticks_msec() - t])
		_tween.tween_property(new_p, "volume_db", _song_db, fade)
	if old.playing:
		_tween.tween_property(old, "volume_db", -40.0, fade)
		_tween.chain().tween_callback(old.stop)
	_active_music = new_p

# ---- a browser plays a piece from memory, unpacked: 25 to 36 MB each, all 21 together half a gigabyte. The engine (4.7) never lets
# go of one, and scripts cannot ask it to; its own store can be reached though (web_sound.gd).
const SONGS_IN_MEMORY := 3
const JINGLES := ["victory", "defeat", "polka"]      # four to eight seconds each, played once: they stay
var _songs: Array[String] = []        # the pieces in memory, the last heard at the end

func _make_room_for(id: String) -> void:
	if not OS.has_feature("web") or id in JINGLES:
		return
	_songs.erase(id)
	for old in oldest_songs(_songs, SONGS_IN_MEMORY - 1):
		var s: AudioStream = _cache.get(MUSIC_DIR + old + ".ogg")
		if s == null or _music_a.stream == s or _music_b.stream == s:
			continue
		_songs.erase(old)
		WebSound.forget(s)
	_songs.append(id)

## The names in front of the last `keep` of them.
static func oldest_songs(songs: Array[String], keep: int) -> Array[String]:
	return songs.slice(0, maxi(songs.size() - keep, 0))

## Unpacks a piece that is going to be needed (a boss's), while the screen is black: in a browser this takes a good part of a second.
func prepare_music(id: String) -> void:
	if not OS.has_feature("web") or not unlocked or id == "" or id in _songs:
		return
	var s := _stream(MUSIC_DIR + id + ".ogg")
	if s and s.can_be_sampled() and not AudioServer.is_stream_registered_as_sample(s):
		_make_room_for(id)
		if s is AudioStreamOggVorbis:
			s.loop = not id in JINGLES
		var t := Time.get_ticks_msec()
		AudioServer.register_stream_as_sample(s)
		LoadMarks.note("song_%s_unpacked_in_%d" % [id, Time.get_ticks_msec() - t])

## Loads a sound that is going to be needed in a fight, and in a browser unpacks it as well (ahead.gd).
func prepare_sfx(id: String) -> void:
	var s := _stream(SFX_DIR + id + ".ogg")
	if s != null and OS.has_feature("web") and unlocked and s.can_be_sampled() and not AudioServer.is_stream_registered_as_sample(s):
		AudioServer.register_stream_as_sample(s)

## Lets go of the unpacked form of such a sound, unless it is heard at this moment.
func pack_sfx(id: String) -> void:
	var s: AudioStream = _cache.get(SFX_DIR + id + ".ogg")
	if s != null and OS.has_feature("web") and _ambient.stream != s and not _pool.any(func(p): return p.playing and p.stream == s):
		WebSound.forget(s)

## For the browser tests (world.gd): "sounds held unpacked / MB".
func in_memory() -> String:
	return WebSound.in_memory() if OS.has_feature("web") else "-"

func stop_music(fade: float = 0.6) -> void:
	_current_music = ""
	_pending_music = ""
	if _tween and _tween.is_valid():
		_tween.kill()
	if not _music_a.playing and not _music_b.playing:
		return
	_tween = create_tween().set_parallel(true)
	for p in [_music_a, _music_b]:
		if p.playing:
			_tween.tween_property(p, "volume_db", -40.0, fade)
	_tween.chain().tween_callback(func():
		_music_a.stop()
		_music_b.stop())

## The piece that is playing goes on from `secs` before its end: a scene that needs the last line of a song cuts to it.
func cut_to_end(secs: float) -> void:
	if _active_music and _active_music.playing and _active_music.stream:
		_active_music.seek(maxf(0.0, _active_music.stream.get_length() - secs))

func current_music() -> String:
	return _current_music

func duck_music(on: bool) -> void:
	var target := _song_db - 8.0 if on else _song_db
	if _active_music.playing:
		create_tween().tween_property(_active_music, "volume_db", target, 0.25)

## The music comes out of a loudspeaker in the wall: another pitch, quieter, and over it the air of the place (`air`, an ambient loop). An
## effect on a bus would be lost in a browser, which plays every sound as a sample; pitch and loudness are not. It ends with the room.
var _song_db := 0.0
func loudspeaker(id: String, pitch: float = 0.97, db: float = -6.0, air: String = "tunnel_radio") -> void:
	_song_db = db
	play_music(id, 0.4)
	music_speed(pitch)
	if air != "":
		play_ambient(air)

## How fast the present piece is played, 1 = as written (a pianist in a hurry, Act IV). The next piece begins at 1 again.
func music_speed(x: float) -> void:
	_active_music.pitch_scale = maxf(x, 0.1)

## What a scene did to the music (its pace, standing still, playing low) ends with the room, also when the scene was cut short.
func settle() -> void:
	hold_music(false)
	_song_db = 0.0
	if _current_music != "":
		_active_music.pitch_scale = 1.0
		if not (_tween and _tween.is_running()):      # it is neither coming nor going
			duck_music(false)

## `db`: how loud it is here (less behind a door). "" ends it, over `fade` seconds.
func play_ambient(id: String, db: float = -10.0, fade: float = 0.0, pitch: float = 1.0) -> void:
	if _ambient_tween and _ambient_tween.is_valid():
		_ambient_tween.kill()
	if _hush and _hush.is_valid():
		_hush.kill()          # the last scene went quiet; this place has a sound of its own
	if id != "":
		_ambient_db = db
		_ambient.volume_db = db
		_ambient.pitch_scale = pitch
	if id == _current_ambient and (id == "" or _ambient.playing):
		return
	_current_ambient = id
	if id == "":
		if fade > 0.0:
			_ambient_tween = create_tween()
			_ambient_tween.tween_property(_ambient, "volume_db", -50.0, fade)
			_ambient_tween.tween_callback(_ambient.stop)
		else:
			_ambient.stop()
		return
	var s := _stream(SFX_DIR + id + ".ogg")
	if s == null:
		_ambient.stop()
		return
	if s is AudioStreamOggVorbis:
		s.loop = true
	_ambient.stream = s
	_ambient.play()

var _hush: Tween
var _ambient_db := -10.0      # as loud as this place wants it

## The sound of the place goes down to nothing, or comes back: for a scene in which one pair of slippers is all there is to hear.
func hush_ambient(on: bool, secs: float = 1.5) -> void:
	if _hush and _hush.is_valid():
		_hush.kill()
	var db := -60.0 if on else _ambient_db
	if secs <= 0.0:
		_ambient.volume_db = db
		return
	_hush = create_tween()
	_hush.tween_property(_ambient, "volume_db", db, secs)

func has_music(id: String) -> bool:
	return ResourceLoader.exists(MUSIC_DIR + id + ".ogg")

func has_sfx(id: String) -> bool:
	return ResourceLoader.exists(SFX_DIR + id + ".ogg")

## Plays a one-shot. Limits repeats of the same sound so crowds of hits never clip or stack.
## `pitch`: the same sound lower or higher (a tin that is a note).
func sfx(id: String, volume_db: float = 0.0, pitch_var: float = 0.06, pitch: float = 1.0) -> void:
	if id == "" or not unlocked:
		return
	var now := Time.get_ticks_msec()
	if now - int(_last_play.get(id, -1000)) < MIN_GAP_MS:
		return
	var s := _stream(SFX_DIR + id + ".ogg")
	if s == null:
		return
	var same := 0
	var free_p: AudioStreamPlayer = null
	var oldest: AudioStreamPlayer = null
	for p in _pool:
		if p.playing:
			if p.get_meta("id", "") == id:
				same += 1
				if oldest == null:
					oldest = p
		elif free_p == null:
			free_p = p
	if same >= MAX_SAME and oldest:
		free_p = oldest
	if free_p == null:
		return
	_last_play[id] = now
	free_p.stop()
	free_p.stream = s
	free_p.set_meta("id", id)
	free_p.volume_db = volume_db
	free_p.pitch_scale = pitch + randf_range(-pitch_var, pitch_var)
	free_p.play()

func stop_all_sfx() -> void:
	for p in _pool:
		p.stop()

# ---------------------------------------------------------------- a song that a scene follows bar by bar
## Plays a piece from second `from`; when it is playing already, this take melts into the one from there.
func play_from(id: String, from: float, fade: float = 0.15) -> void:
	_current_music = ""
	play_music(id, fade)
	if _current_music == id and _active_music.playing:
		var long := _active_music.stream.get_length()
		_active_music.play(fmod(from, long) if long > 0.0 else 0.0)

## The second of the piece that is heard now (-1: nothing plays).
func music_at() -> float:
	return _active_music.get_playback_position() if _active_music.playing else -1.0

## The same piece in another take, from the same beat on (the tent with its drummer and without him). Nothing if something else is playing.
func other_take(from: String, to: String, fade: float = 1.6) -> void:
	if _current_music != from or not _active_music.playing or not has_music(to):
		return
	var at := music_at()
	play_music(to, fade)
	if _active_music.playing and at > 0.0:
		_active_music.seek(fmod(at, maxf(1.0, _active_music.stream.get_length())))

## The piece runs down like a clock that nobody winds: slower, lower, out.
func run_down(secs: float = 2.5) -> void:
	_current_music = ""
	_pending_music = ""
	if _tween and _tween.is_valid():
		_tween.kill()
	var p := _active_music
	(_music_b if p == _music_a else _music_a).stop()
	if not p.playing:
		return
	_tween = create_tween().set_parallel(true)
	_tween.tween_property(p, "pitch_scale", 0.4, secs).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
	_tween.tween_property(p, "volume_db", -36.0, secs).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_IN)
	_tween.chain().tween_callback(p.stop)

## Stands still with the game while it is paused, so that people do not lose the bar they are dancing to.
func hold_music(on: bool) -> void:
	if on == _held:
		return          # in a browser "go on" to a song that is playing would begin it again
	_held = on
	for p in [_music_a, _music_b]:
		p.stream_paused = on

var _held := false
