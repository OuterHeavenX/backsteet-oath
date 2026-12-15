class_name TouchControls
extends Control
## Touch controls: analog pad (left) + action buttons (right), true multi-touch (each finger is owned
## by one control until it lifts). Buttons dispatch real InputEventActions, so gameplay, menus and
## dialogue all react exactly as they would to a keyboard or controller.
##
## Layouts:
##  - Docked (the default on phones and tablets): the controls live in their own deck under the street, so they
##    never cover the fight. The right thumb gets four buttons in the same diamond as a controller's face
##    buttons (PUNCH left = X, KICK top = Y, JUMP bottom = A, ACTION right = B), each in its own direction so it
##    can be found without looking. GUARD sits by the stick on the left, like a pad's left shoulder: Nico stands
##    still while guarding, so the left thumb is free, and guard + punch / guard + kick become two-thumb moves.
##    There is no RUN button: slide the thumb past the stick's ring to run (a full push still walks).
##  - Overlay (Settings > Touch layout: Over the street): the older cluster over the street's lower corners.
## The ACTION button relabels itself with what it will do: TALK, ENTER, PICK UP, LIFT, GRAB, THROW, BUS.

signal layout_changed

const STICK_R := 40.0
const BTN_R := 26.0               # the button art's own radius; buttons are drawn and hit-tested at their "r"
const RUN_RING := 1.4             # docked: slide this far (times STICK_R) from the stick's centre to run
const LABEL_COL := Color(0.96, 0.9, 0.78)

var world: Node
var active := false
var hidden_for_menu := false
var docked := false
var deck_rect := Rect2()
var stick_home := Vector2.ZERO
var stick_center := Vector2.ZERO
var stick_finger := -1
var stick_vec := Vector2.ZERO
var buttons: Array = []
var fade := 1.0
var blocked := false
var action_label := "ACTION"
var action_live := false
var pulse := 0.0
var labels_below := false
var _last_layout := ""
var rim_run := false              # docked: the thumb is past the run ring
var stick_raw := 0.0              # distance of the stick finger from the stick centre, before clamping

func _init() -> void:
	set_anchors_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	process_mode = Node.PROCESS_MODE_ALWAYS

func _ready() -> void:
	UIKit.apply(self)
	get_viewport().size_changed.connect(_layout)
	Settings.changed.connect(_refresh_active)
	InputPrompts.device_changed.connect(func(_k): _refresh_active())
	_refresh_active()

## Auto mode shows the controls only while touch is the device being used, so hybrid laptops and
## tablets with keyboards switch cleanly. On/Off settings force it.
func _refresh_active() -> void:
	var was := active
	match Settings.touch_controls:
		"on": active = true
		"off": active = false
		_: active = InputPrompts.kind == "touch"
	visible = active and not hidden_for_menu
	if not visible:
		_release_all()
	if was != active or Settings.touch_layout != _last_layout:
		_last_layout = Settings.touch_layout
		_layout()
	queue_redraw()

func visible_for_menus(menu_open: bool) -> void:
	hidden_for_menu = menu_open
	_refresh_active()

func _layout() -> void:
	var vs := get_viewport_rect().size
	var pf_top: float = world.playfield_top() if world and world.has_method("playfield_top") else 0.0
	var deck_h := vs.y - (pf_top + 360.0)
	docked = active and deck_h >= 72.0
	var small := {"small": true}
	if docked:
		deck_rect = Rect2(0, pf_top + 360.0, vs.x, deck_h)
		var cy := deck_rect.position.y + deck_h * 0.5
		labels_below = false
		# Buttons grow with the deck: as large as fits with the diamond's top and bottom inside it.
		var r := clampf(floorf((deck_h * 0.5 - 5.0) * 0.5), 24.0, 34.0)
		# KICK and JUMP (top and bottom) are a little smaller and pushed to the deck's edges, so the four never
		# crowd each other; PUNCH, the most used, is a little larger.
		var rv := r - 2.0
		var dy := minf(deck_h * 0.5 - rv - 3.0, 2.0 * r)
		var dx := 2.0 * r + 8.0
		var margin := maxf(12.0, vs.x * 0.025)
		var dc := Vector2(vs.x - margin - dx - r, cy)            # diamond centre
		buttons = [
			_btn("punch", "PUNCH", dc + Vector2(-dx, 0), "touch_btn_punch_bare", {"r": r + 2.0}),
			_btn("kick", "KICK", dc + Vector2(0, -dy), "touch_btn_kick_bare", {"r": rv}),
			_btn("jump", "JUMP", dc + Vector2(0, dy), "touch_btn_jump_bare", {"r": rv}),
			_btn("interact", "ACTION", dc + Vector2(dx, 0), "touch_btn_grab_bare", {"r": r}),
		]
		stick_home = Vector2(maxf(64.0, vs.x * 0.11), cy)
		# GUARD stays clear of the run ring, so sliding right to run never brushes it
		var guard_x := stick_home.x + STICK_R * RUN_RING + 30.0 + r
		buttons.append(_btn("guard", "GUARD", Vector2(guard_x, cy), "touch_btn_guard_bare", {"r": r + 2.0}))
		# BAG and PAUSE sit in the gap between GUARD and the diamond
		var left_edge := guard_x + r + 14.0
		var right_edge := dc.x - dx - r - 14.0
		var mid := (left_edge + right_edge) * 0.5
		var gap := clampf((right_edge - left_edge) * 0.5, 18.0, 28.0)
		buttons.append(_btn("status", "BAG", Vector2(mid - gap, cy), "touch_btn_status", small))
		buttons.append(_btn("pause", "PAUSE", Vector2(mid + gap, cy), "touch_btn_pause", small))
	else:
		deck_rect = Rect2()
		labels_below = false
		var bottom := pf_top + 360.0
		stick_home = Vector2(70, bottom - 74)
		var bx2 := vs.x - 60.0
		var by := bottom - 64.0
		buttons = [
			_btn("punch", "PUNCH", Vector2(bx2 - 62, by + 4), "touch_btn_punch_bare"),
			_btn("kick", "KICK", Vector2(bx2 - 8, by - 40), "touch_btn_kick_bare"),
			_btn("jump", "JUMP", Vector2(bx2, by + 18), "touch_btn_jump_bare"),
			_btn("guard", "GUARD", Vector2(bx2 - 118, by + 14), "touch_btn_guard_bare"),
			_btn("interact", "ACTION", Vector2(bx2 - 66, by - 52), "touch_btn_grab_bare"),
			_btn("run", "RUN", Vector2(bx2 - 122, by - 40), "touch_btn_run_bare"),
			_btn("pause", "PAUSE", Vector2(vs.x - 22, pf_top + 22), "touch_btn_pause", small),
			_btn("status", "BAG", Vector2(vs.x - 58, pf_top + 22), "touch_btn_status", small),
		]
	if stick_finger == -1:
		stick_center = stick_home
	layout_changed.emit()
	queue_redraw()

func _btn(action: String, label: String, pos: Vector2, icon: String, extra: Dictionary = {}) -> Dictionary:
	var b := {"action": action, "label": label, "pos": pos, "icon": icon, "finger": -1}
	b.merge(extra)
	if not b.has("r"):
		b["r"] = BTN_R * (0.62 if b.get("small", false) else 1.0)
	return b

func _process(delta: float) -> void:
	if not visible:
		return
	pulse += delta
	var now_blocked := _is_blocked()
	if now_blocked and not blocked:
		_release_all()
	blocked = now_blocked
	var target := 1.0
	if blocked:
		target = 0.18 if docked else 0.0
	fade = move_toward(fade, target, delta * 6.0)
	var lbl := "ACTION"
	var live := false
	if world and world.room and world.room.player and not blocked:
		var short: String = world.room.player.context_short()
		if short != "":
			lbl = short
			live = true
	if lbl != action_label or live != action_live:
		action_label = lbl
		action_live = live
	queue_redraw()

func _is_blocked() -> bool:
	if world == null:
		return false
	if world.dialogue_active() or world.transitioning:
		return true
	return world.room != null and world.room.cutscene

func _input(event: InputEvent) -> void:
	if not (event is InputEventScreenTouch or event is InputEventScreenDrag):
		return
	if not visible or blocked:
		return
	var pos: Vector2 = event.position   # already in viewport coordinates
	if event is InputEventScreenTouch:
		if event.pressed:
			if _try_press(event.index, pos):
				get_viewport().set_input_as_handled()
		elif _release(event.index):
			get_viewport().set_input_as_handled()
	elif event.index == stick_finger:
		_update_stick(pos)
		get_viewport().set_input_as_handled()

func _hit_radius(b: Dictionary) -> float:
	return float(b.r) + 7.0

func _try_press(finger: int, pos: Vector2) -> bool:
	var best: Dictionary = {}
	var best_d := INF
	for b in buttons:
		var d: float = pos.distance_to(b.pos)
		if d <= _hit_radius(b) and b.finger == -1 and d < best_d:
			best_d = d
			best = b
	if not best.is_empty():
		best.finger = finger
		_send(best.action, true)
		if best.action in ["punch", "kick", "jump"]:
			Input.vibrate_handheld(12)
		queue_redraw()
		return true
	var vs := get_viewport_rect().size
	# docked: the stick starts anywhere in the deck's left part, or just above it (a thumb resting on the edge)
	var in_zone := pos.x < vs.x * 0.42 and (docked and deck_rect.grow_side(SIDE_TOP, 28.0).has_point(pos) or (not docked and pos.y > vs.y * 0.35))
	if in_zone and stick_finger == -1:
		stick_finger = finger
		stick_center = pos if not docked else Vector2(clampf(pos.x, 40.0, vs.x * 0.4), clampf(pos.y, deck_rect.position.y + 20.0, deck_rect.end.y - 20.0))
		_update_stick(pos)
		return true
	return false

func _release(finger: int) -> bool:
	var handled := false
	if finger == stick_finger:
		stick_finger = -1
		stick_vec = Vector2.ZERO
		stick_raw = 0.0
		_apply_stick()
		stick_center = stick_home
		handled = true
	for b in buttons:
		if b.finger == finger:
			b.finger = -1
			_send(b.action, false)
			handled = true
	queue_redraw()
	return handled

func _update_stick(pos: Vector2) -> void:
	var d := pos - stick_center
	stick_raw = d.length()
	if d.length() > STICK_R:
		d = d.normalized() * STICK_R
	stick_vec = d / STICK_R
	_apply_stick()
	queue_redraw()

func _apply_stick() -> void:
	var v := stick_vec
	if v.length() < 0.22:
		v = Vector2.ZERO
	for pair in [["move_left", maxf(-v.x, 0.0)], ["move_right", maxf(v.x, 0.0)], ["move_up", maxf(-v.y, 0.0)], ["move_down", maxf(v.y, 0.0)]]:
		if pair[1] > 0.0:
			_send(pair[0], true, clampf(pair[1] * 1.25, 0.0, 1.0))
		elif Input.is_action_pressed(pair[0]):
			_send(pair[0], false)
	# docked: no RUN button. Sliding past the ring (mostly sideways) holds run; coming back inside lets go.
	var want_run := docked and stick_finger != -1 and stick_raw >= STICK_R * RUN_RING and absf(stick_vec.x) >= 0.5
	if want_run != rim_run:
		rim_run = want_run
		_send("run", want_run)

## Dispatches a real InputEventAction so both polling (gameplay) and event handlers (menus, dialogue) see it.
func _send(action: String, pressed: bool, strength: float = 1.0) -> void:
	var ev := InputEventAction.new()
	ev.action = action
	ev.pressed = pressed
	ev.strength = strength if pressed else 0.0
	Input.parse_input_event(ev)

func _release_all() -> void:
	if stick_finger != -1 or stick_vec != Vector2.ZERO or rim_run:
		stick_finger = -1
		stick_vec = Vector2.ZERO
		stick_raw = 0.0
		_apply_stick()
		stick_center = stick_home
	for b in buttons:
		if b.finger != -1:
			b.finger = -1
			_send(b.action, false)

func f_ok() -> bool:
	return UIKit.font_small != null

func _notification(what: int) -> void:
	if what == NOTIFICATION_APPLICATION_FOCUS_OUT:
		_release_all()

func _draw() -> void:
	if not visible:
		return
	if docked:
		# a dedicated control deck below the street
		draw_rect(deck_rect, Color(0.07, 0.05, 0.09, 1.0))
		draw_rect(Rect2(deck_rect.position, Vector2(deck_rect.size.x, 2)), Color(0.91, 0.85, 0.69, 0.55))
	if fade <= 0.01:
		return
	var a := fade
	if docked:
		# the run ring: faint while the stick is held, bright while running
		var ring_r := STICK_R * RUN_RING
		if rim_run:
			draw_arc(stick_center, ring_r, 0, TAU, 48, Color(0.95, 0.72, 0.23, 0.9 * a), 3.0)
		elif stick_finger != -1:
			draw_arc(stick_center, ring_r, 0, TAU, 48, Color(0.95, 0.88, 0.72, 0.22 * a), 1.5)
		if f_ok() and (rim_run or stick_finger != -1):
			var fr := UIKit.font_small
			var rw: float = fr.get_string_size("RUN", HORIZONTAL_ALIGNMENT_LEFT, -1, 8).x
			var rp := stick_center + Vector2(-rw * 0.5, -ring_r + 9.0)
			draw_string_outline(fr, rp, "RUN", HORIZONTAL_ALIGNMENT_LEFT, -1, 8, 3, Color(0.07, 0.05, 0.09, a))
			draw_string(fr, rp, "RUN", HORIZONTAL_ALIGNMENT_LEFT, -1, 8, Color(0.95, 0.72, 0.23, a) if rim_run else Color(0.95, 0.88, 0.72, 0.5 * a))
	var base := SpriteLib.ui("touch_stick_base")
	var knob := SpriteLib.ui("touch_stick_knob")
	if base:
		draw_texture(base, stick_center - base.get_size() / 2.0, Color(1, 1, 1, 0.65 * a))
	else:
		draw_arc(stick_center, STICK_R, 0, TAU, 32, Color(1, 1, 1, 0.4 * a), 2.0)
	var kp := stick_center + stick_vec * STICK_R
	if knob:
		draw_texture(knob, kp - knob.get_size() / 2.0, Color(1, 1, 1, 0.85 * a))
	else:
		draw_circle(kp, 16, Color(1, 1, 1, 0.4 * a))
	var f := UIKit.font_small
	for b in buttons:
		var pressed: bool = b.finger != -1
		var tex := SpriteLib.ui(b.icon)
		if tex == null:
			tex = SpriteLib.ui(b.icon.replace("_bare", ""))
		var small: bool = b.get("small", false)
		var alpha := (0.95 if pressed else 0.72) * a
		var tint := Color(1.25, 1.15, 0.8, alpha) if pressed else Color(1, 1, 1, alpha)
		var is_action: bool = b.action == "interact"
		var br: float = float(b.r)
		# a pressed button swells a little, so the thumb's hit is confirmed at a glance
		var k := br / (BTN_R * (0.62 if small else 1.0)) * (1.08 if pressed else 1.0)
		if is_action and action_live:
			var glow := 0.5 + 0.5 * sin(pulse * 6.0)
			draw_arc(b.pos, br * (1.08 if pressed else 1.0) + 3.0, 0, TAU, 40, Color(0.94, 0.75, 0.25, (0.45 + 0.4 * glow) * a), 2.0)
		if tex:
			var sz: Vector2 = tex.get_size() * k
			draw_texture_rect(tex, Rect2(b.pos - sz / 2.0, sz), false, tint)
		if small or f == null:
			continue
		var text: String = action_label if is_action else str(b.label)
		var col := Color(0.94, 0.75, 0.25, a) if is_action and action_live else Color(LABEL_COL.r, LABEL_COL.g, LABEL_COL.b, a)
		var fs := 8 if br < 29.0 else 9
		var w: float = f.get_string_size(text, HORIZONTAL_ALIGNMENT_LEFT, -1, fs).x
		var tp: Vector2 = b.pos + Vector2(-w / 2.0, (br + 9.0) if labels_below else br * 0.58)
		draw_string_outline(f, tp, text, HORIZONTAL_ALIGNMENT_LEFT, -1, fs, 3, Color(0.07, 0.05, 0.09, a))
		draw_string(f, tp, text, HORIZONTAL_ALIGNMENT_LEFT, -1, fs, col)
