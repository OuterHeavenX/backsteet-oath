extends Node
## The web version comes in several files: index.pck (the game with the first districts) and later1.pck, later2.pck, ..
## (pictures, music and people of the other districts). They are fetched in the background, one after the other, as soon as
## the title screen stands, so the game starts as fast as before and no file gets too big for its host. The last act is big and
## far away: its file waits until a story (or a saved one) has come near it. Exports for computers are one file; this script then
## does nothing. tools/export_web.py builds the files and writes what is in them to data/web_packs.json.

const LIST := "res://data/web_packs.json"
const RETRY := 4.0

var packs: Array = []        # [{file, size, key, rooms, stage, need, fetch, state: "waiting" | "loading" | "ready", got, pause, wanted}]
var _saved: Array = []       # the stages of the saved games, looked up whenever the title screen comes up
var _screen: CanvasLayer
var _text: Label
var _bar: ColorRect
var _back: ColorRect
var _button: Button
var _t := 0.0
var patience := 8.0          # seconds without a new byte until the way back is offered
var hang := 30.0             # .. and until the request counts as lost: weak wifi may leave one open for ever, without an error
var _waiting := 0            # how many scenes stand still for a file
var _was_paused := false
var _stay := false
var _may_stay := false

func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	set_process(false)
	if not OS.has_feature("web") or not FileAccess.file_exists(LIST):
		return
	var d = JSON.parse_string(FileAccess.get_file_as_string(LIST))
	if typeof(d) != TYPE_DICTIONARY:
		return
	for p in d.get("packs", []):
		packs.append({"file": str(p.file), "size": int(p.get("size", 0)), "key": str(p.get("key", "")), "rooms": p.get("rooms", []),
			"stage": str(p.get("stage", "")), "need": str(p.get("need", "")), "fetch": str(p.get("fetch", "")), "state": "waiting", "got": 0, "pause": 0.0, "wanted": false})

## The file this room cannot do without and that has not arrived yet; {} = the room can be shown. From a file's `stage` on, or as soon as
## its `need` holds (a condition), its people walk about everywhere.
func missing(room_id: String) -> Dictionary:
	for p in packs:
		if p.state != "ready" and (room_id in p.rooms or (p.get("stage", "") != "" and GameState.check("stage>=" + p.stage)) \
				or (p.get("need", "") != "" and GameState.check(p.need))):
			return p
	return {}

## Begins to fetch what is missing, the nearest district first. Called by the title screen; calling it again does no harm.
func start() -> void:
	if packs.is_empty():
		return
	_saved = range(1, SaveService.SLOTS + 1).filter(SaveService.has_save).map(SaveService.slot_info) \
		.map(func(si): return "epilogue" if int(si.get("ng_cycle", 0)) > 0 else str(si.get("stage", "")))      # New Game+ brings everything along
	_next()
	set_process(true)

## Is it time for this file? Those with a `fetch` stage wait until this story or a saved one has come so far.
func due(p: Dictionary) -> bool:
	var from := str(p.get("fetch", ""))
	var now := str(p.get("need", ""))
	return from == "" or GameState.check("stage>=" + from) or (now != "" and GameState.check(now)) or _saved.any(func(s): return GameState.stage_index(s) >= GameState.stage_index(from))

## One file after the other; one that somebody is waiting for does not queue.
func _next() -> void:
	var busy := packs.any(func(p): return p.state == "loading")
	for p in packs:
		if p.state == "waiting" and p.pause <= 0.0 and (p.get("wanted", false) or (not busy and due(p))):
			_fetch(p)
			busy = true

func _fetch(p: Dictionary) -> void:
	p.state = "loading"
	p.got = 0
	p.quiet = 0.0
	# The page reads the file piece by piece (for the bar), then puts it into the engine's file system.
	# The key makes sure that a file of the version before is not taken out of the browser's cache.
	JavaScriptBridge.eval("""(function(f, n, k){
		var S = (window.boPacks = window.boPacks || {}), s = S[f] = {got: 0, state: 'loading', stop: new AbortController()};
		fetch(f + '?' + k, {signal: s.stop.signal}).then(function(r){
			if (!r.ok) throw new Error('status ' + r.status);
			var want = r.headers.get('content-encoding') ? 0 : +r.headers.get('content-length') || 0;
			var b = new Uint8Array(want || n || 1048576), o = 0, d = r.body.getReader();
			return d.read().then(function next(x){
				if (x.done) {
					if (want && o !== want) throw new Error('cut off at ' + o);
					if (b[0] !== 71 || b[1] !== 68 || b[2] !== 80 || b[3] !== 67) throw new Error('not a pack');
					return o === b.length ? b : b.slice(0, o);
				}
				if (o + x.value.length > b.length) { var c = new Uint8Array(Math.max(b.length * 2, o + x.value.length)); c.set(b); b = c; }
				b.set(x.value, o); o += x.value.length; s.got = o;
				return d.read().then(next);
			});
		}).then(function(b){ engine.copyToFS('/tmp/' + f, b.buffer); s.state = 'here'; })
		.catch(function(e){ s.state = 'failed'; s.why = '' + e; });
	})('%s', %d, '%s');""" % [p.file, p.size, p.get("key", "")], true)

func _process(delta: float) -> void:
	_t += delta
	if _t < 0.15:
		return
	var dt := _t
	_t = 0.0
	var open := false
	for p in packs:
		if p.state == "waiting":
			p.pause -= dt
		if p.state == "loading":
			var s := str(JavaScriptBridge.eval("(function(s){return s ? s.state + ' ' + s.got + ' ' + (s.why || '') : ''})((window.boPacks || {})['%s'])" % p.file, true)).split(" ")
			var had := int(p.got)
			if s.size() >= 2:
				p.got = int(s[1])
			p.quiet = 0.0 if int(p.got) != had else float(p.get("quiet", 0.0)) + minf(dt, 0.5)      # (a page in the background stands still)
			if s[0] != "here" and p.quiet > hang:
				JavaScriptBridge.eval("(function(s){if (s && s.stop) s.stop.abort();})((window.boPacks || {})['%s'])" % p.file, true)
				s = PackedStringArray(["failed", "", "nothing more came"])
			if s[0] == "here":
				if ProjectSettings.load_resource_pack("/tmp/" + p.file, false):
					p.state = "ready"
					SpriteLib.forget_missing()
					Audio.forget_missing()
					Ahead.start_over()
					LoadMarks.note("pack_ready" if packs.all(func(q): return q.state == "ready" or not due(q)) else "pack_part")
				else:
					s[0] = "failed"
			if s[0] == "failed":
				push_warning("%s did not arrive (%s), trying again" % [p.file, " ".join(s.slice(2))])
				p.state = "waiting"
				p.pause = RETRY
		open = open or p.state != "ready"
	if open:
		_next()
	else:
		set_process(false)

## Call it while the screen is black: returns true at once if the room's pictures are here, otherwise shows how far they are.
## `may_stay`: when nothing has come in for a while, offer to stay where one is. false = the player took the offer, the room
## must not change.
func need(room_id: String, may_stay: bool = false) -> bool:
	if missing(room_id).is_empty():
		return true
	missing(room_id).wanted = true
	start()
	_build_screen()
	_may_stay = may_stay
	if _waiting == 0:
		_was_paused = get_tree().paused       # the room behind the screen stands still: no fighter may hit a player who sees nothing
	_waiting += 1
	_stay = false
	_screen.visible = true
	LoadMarks.note("pack_wait")
	get_tree().paused = true
	var quiet := 0.0
	var had := 0
	while not (missing(room_id).is_empty() or _stay):
		var p := missing(room_id)
		p.wanted = true
		quiet = 0.0 if int(p.got) > had else quiet + get_process_delta_time()
		had = int(p.got)
		_offer(quiet > patience)
		_draw(p)
		await get_tree().process_frame
	_offer(false)
	_waiting -= 1
	if _waiting == 0:
		get_tree().paused = _was_paused
		_screen.visible = false
	if _stay and not may_stay and not missing(room_id).is_empty():
		SceneFlow.to_title()
		await Story.over_for_good        # the scene that was on its way there is left behind with its room
	return missing(room_id).is_empty()

func _offer(on: bool) -> void:
	if _button.visible != on:
		_button.text = "Stay here for now" if _may_stay else "Back to the title"      # in the middle of a scene there is no "here"; the last save is safe
		_button.visible = on
		if on:
			_button.grab_focus()
			LoadMarks.note("pack_offer")

func _build_screen() -> void:
	if _screen:
		return
	_screen = CanvasLayer.new()
	_screen.layer = 121          # over the black of the fade
	add_child(_screen)
	var c := CenterContainer.new()
	c.set_anchors_preset(Control.PRESET_FULL_RECT)
	UIKit.apply(c)
	_screen.add_child(c)
	var v := VBoxContainer.new()
	v.add_theme_constant_override("separation", 8)
	c.add_child(v)
	_text = UIKit.label("", UIKit.CREAM, 0, HORIZONTAL_ALIGNMENT_CENTER)
	v.add_child(_text)
	_back = ColorRect.new()
	_back.color = Color(1, 1, 1, 0.14)
	_back.custom_minimum_size = Vector2(240, 4)
	v.add_child(_back)
	_bar = ColorRect.new()
	_bar.color = UIKit.MUSTARD
	_back.add_child(_bar)
	_button = UIKit.button("Stay here for now", func(): _stay = true)
	_button.alignment = HORIZONTAL_ALIGNMENT_CENTER
	_button.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	_button.visible = false
	v.add_child(_button)

func _draw(p: Dictionary) -> void:
	var k := clampf(float(p.got) / maxf(float(p.size), 1.0), 0.0, 1.0)
	_text.text = "Waiting for the connection…" if p.state == "waiting" else "The next district is on its way: %d%%" % int(k * 100.0)
	_bar.size = Vector2(240.0 * k, 4)
