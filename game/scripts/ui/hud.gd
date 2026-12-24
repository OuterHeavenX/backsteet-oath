class_name HUD
extends Control
## In-game HUD: HP/XP/level, cash, held weapon + durability, objective, context prompt,
## boss bar (only during boss fights), toasts and level-up banner. Keeps the playfield clear.

var world: Node
var hp_bar: ColorRect
var hp_back: ColorRect
var hp_label: Label
var xp_bar: ColorRect
var lvl_label: Label
var cash_label: Label
var obj_label: Label
var prompt_label: Label
var boss_box: PanelContainer
var boss_name: Label
var boss_fill: ColorRect
var boss_trail: ColorRect
var boss_hp_text: Label
var bosses: Array = []
var toast_box: VBoxContainer
var caption_box: VBoxContainer
var caption_tw: Tween
var levelup: PanelContainer
var levelup_t := 0.0
var hint_label: Label
var hint_panel: PanelContainer
var hint_t := 0.0
var top_panel: PanelContainer
var timer_label: Label
var timer_sub: Label
var stamps: StampCard
var bulbs: Control              # a row of lamps under the clock that go on one by one
var bulbs_total := 0
var bulbs_lit := 0.0
var bulbs_want := 0.0
var bulbs_out := -1              # one of the lit lamps that has gone out again: a gap in the row
var job: JobHud                  # what a call, a bout or a ride shows, and the plates of the lamps
var trick_sign: TrickSign        # the Big Top: what the house remembers, under the lamps
var bulbs_words := 0.0           # height of the words somebody hangs under the lamps; messages begin below them
var board_to := 0.0              # the timetable of Lamplight Pier hangs this far down, with the words under it (LineFlaps)
var shown_hp := 0.0
var cash_flash := 0.0
var plate: Control
var _shows: Dictionary = {}      # what the plate shows (_plate_now)
var trail_hp := 0.0
var hurt_face_t := 0.0
var last_hp := -1
var boss_draw: Control
var boss_shown := 0.0
var boss_trail_v := 1.0
var boss_frac := 1.0
var boss_title := ""
var bar_top: ColorRect
var bar_bot: ColorRect
var bars := 0.0
var card: Control
var card_t := 0.0
var card_name := ""
var card_sub := ""
var flash_rect: ColorRect
var fps_label: Label
var _fps_upd := 0.0
var lesson_text := ""            # persistent tip from the Tutor ("" = none)
var lesson_done := false         # true while the "got it" acknowledgement is showing
var _panel_mode := ""            # "", "hint" (timed), "tip", "done"
var _tip_style: StyleBox
var _done_style: StyleBox
const BAR_H := 30.0
var boss_w := 340.0              # boss bar width (narrower between the touch stick and buttons on phones)

func _init() -> void:
	set_anchors_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	process_mode = Node.PROCESS_MODE_ALWAYS

func _ready() -> void:
	UIKit.apply(self)
	# cinematic letterbox bars (drawn under the rest of the HUD)
	bar_top = ColorRect.new()
	bar_top.color = Color(0.02, 0.015, 0.03)
	bar_top.mouse_filter = Control.MOUSE_FILTER_IGNORE
	UIKit.place(bar_top, Control.PRESET_TOP_WIDE, 0, -40, 0, 40)
	add_child(bar_top)
	bar_bot = ColorRect.new()
	bar_bot.color = Color(0.02, 0.015, 0.03)
	bar_bot.mouse_filter = Control.MOUSE_FILTER_IGNORE
	UIKit.place(bar_bot, Control.PRESET_BOTTOM_WIDE, 0, 0, 0, 40)
	add_child(bar_bot)
	plate = Control.new()
	plate.mouse_filter = Control.MOUSE_FILTER_IGNORE
	plate.position = Vector2(6, 6)
	plate.size = Vector2(200, 56)
	plate.draw.connect(_draw_plate)
	add_child(plate)
	# Hidden legacy labels keep their text current for tests and tools that read them.
	top_panel = PanelContainer.new()
	top_panel.visible = false
	add_child(top_panel)
	var v := UIKit.vbox(1)
	top_panel.add_child(v)
	lvl_label = UIKit.label("NICO  Lv 1", UIKit.MUSTARD)
	v.add_child(lvl_label)
	cash_label = UIKit.label("$0", UIKit.CASHC)
	v.add_child(cash_label)
	hp_label = UIKit.label("60/60", UIKit.CREAM)
	v.add_child(hp_label)
	hp_back = ColorRect.new()
	v.add_child(hp_back)
	hp_bar = ColorRect.new()
	hp_back.add_child(hp_bar)
	xp_bar = ColorRect.new()
	v.add_child(xp_bar)

	obj_label = UIKit.label("", UIKit.CREAM)
	UIKit.place(obj_label, Control.PRESET_TOP_RIGHT, -264, 6, 258, 24)
	obj_label.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	obj_label.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	obj_label.add_theme_color_override("font_outline_color", UIKit.INK)
	obj_label.add_theme_constant_override("outline_size", 4)
	add_child(obj_label)

	prompt_label = UIKit.label("", Color.WHITE, 0, HORIZONTAL_ALIGNMENT_CENTER)
	UIKit.place(prompt_label, Control.PRESET_CENTER_BOTTOM, -150, -48, 300, 12)
	prompt_label.add_theme_color_override("font_outline_color", UIKit.INK)
	prompt_label.add_theme_constant_override("outline_size", 4)
	add_child(prompt_label)

	hint_panel = PanelContainer.new()
	_tip_style = UIKit.panel_style(Color(0.1, 0.07, 0.12, 0.82), UIKit.MUSTARD, 1)
	_done_style = UIKit.panel_style(Color(0.07, 0.14, 0.09, 0.88), UIKit.CASHC, 1)
	hint_panel.add_theme_stylebox_override("panel", _tip_style)
	UIKit.place(hint_panel, Control.PRESET_CENTER_TOP, -200, 60, 400, 0)
	hint_panel.custom_minimum_size = Vector2(400, 0)
	hint_panel.mouse_filter = Control.MOUSE_FILTER_IGNORE
	hint_panel.visible = false
	add_child(hint_panel)
	hint_label = UIKit.wrap_label("", 384, UIKit.MUSTARD)
	hint_label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	hint_panel.add_child(hint_label)

	boss_box = PanelContainer.new()
	boss_box.add_theme_stylebox_override("panel", StyleBoxEmpty.new())
	UIKit.place(boss_box, Control.PRESET_CENTER_BOTTOM, -170, -40, 340, 34)
	boss_box.visible = false
	boss_box.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(boss_box)
	boss_draw = Control.new()
	boss_draw.mouse_filter = Control.MOUSE_FILTER_IGNORE
	boss_draw.custom_minimum_size = Vector2(340, 34)
	boss_draw.draw.connect(_draw_boss)
	boss_box.add_child(boss_draw)
	boss_name = UIKit.label("BOSS", UIKit.DANGER)
	boss_hp_text = UIKit.label("", UIKit.CREAM)
	boss_trail = ColorRect.new()
	boss_fill = ColorRect.new()

	card = Control.new()
	card.mouse_filter = Control.MOUSE_FILTER_IGNORE
	card.set_anchors_preset(Control.PRESET_FULL_RECT)
	card.draw.connect(_draw_card)
	add_child(card)
	flash_rect = ColorRect.new()
	flash_rect.color = Color(1, 1, 1, 0)
	flash_rect.mouse_filter = Control.MOUSE_FILTER_IGNORE
	flash_rect.set_anchors_preset(Control.PRESET_FULL_RECT)
	add_child(flash_rect)

	fps_label = UIKit.outlined(UIKit.num_label("", UIKit.CREAM, 10), 3)
	UIKit.place(fps_label, Control.PRESET_TOP_LEFT, 8, 79, 220, 12)
	fps_label.mouse_filter = Control.MOUSE_FILTER_IGNORE
	fps_label.visible = false
	add_child(fps_label)

	timer_label = UIKit.heading("", UIKit.MUSTARD)
	UIKit.place(timer_label, Control.PRESET_CENTER_TOP, -60, 8, 120, 16)
	timer_label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	timer_label.grow_horizontal = Control.GROW_DIRECTION_BOTH      # a clock with a long name stays in the middle
	timer_label.add_theme_color_override("font_outline_color", UIKit.INK)
	timer_label.add_theme_constant_override("outline_size", 4)
	add_child(timer_label)

	timer_sub = UIKit.outlined(UIKit.label("", UIKit.CREAM, 10, HORIZONTAL_ALIGNMENT_CENTER), 4)
	UIKit.place(timer_sub, Control.PRESET_CENTER_TOP, -150, 26, 300, 14)
	timer_sub.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(timer_sub)

	stamps = StampCard.new()
	UIKit.place(stamps, Control.PRESET_CENTER_TOP, -152, 52, 304, 44)
	add_child(stamps)

	bulbs = Control.new()
	bulbs.mouse_filter = Control.MOUSE_FILTER_IGNORE
	UIKit.place(bulbs, Control.PRESET_CENTER_TOP, -90, 25, 180, 12)
	bulbs.draw.connect(_draw_bulbs)
	bulbs.visible = false
	add_child(bulbs)

	trick_sign = TrickSign.new()
	UIKit.place(trick_sign, Control.PRESET_CENTER_TOP, -90, 40, 180, 13)
	add_child(trick_sign)

	job = JobHud.new()
	add_child(job)

	toast_box = UIKit.vbox(2)
	UIKit.place(toast_box, Control.PRESET_CENTER_TOP, -160, 34, 320, 0)
	toast_box.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(toast_box)

	levelup = PanelContainer.new()
	levelup.add_theme_stylebox_override("panel", UIKit.panel_style(Color(0.08, 0.16, 0.18, 0.92), UIKit.XPC, 2))
	UIKit.place(levelup, Control.PRESET_CENTER, -90, -70, 180, 0)
	levelup.custom_minimum_size = Vector2(180, 0)
	levelup.visible = false
	levelup.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(levelup)

	GameState.stats_changed.connect(refresh)
	GameState.cash_changed.connect(func(_a, _d): cash_flash = 0.5; refresh())
	GameState.xp_changed.connect(refresh)
	GameState.stage_changed.connect(func(_s): refresh_objective())
	GameState.flag_changed.connect(func(_f): refresh_objective())
	Quests.quest_changed.connect(func(_q): refresh_objective())
	Settings.changed.connect(func():
		UIKit.apply(self)
		_shows = {}
		refresh_objective())
	shown_hp = float(GameState.hp)
	refresh()
	refresh_objective()

func refresh() -> void:
	var mx := GameState.max_hp()
	lvl_label.text = "NICO  Lv %d" % GameState.level
	cash_label.text = "$%d" % GameState.cash
	hp_label.text = "%d/%d" % [GameState.hp, mx]
	hp_bar.color = Color(0.9, 0.3, 0.3) if float(GameState.hp) / mx > 0.3 else Color(1.0, 0.55, 0.2)
	if GameState.points > 0:
		lvl_label.text += "  +%d pt" % GameState.points

func refresh_objective() -> void:
	obj_label.text = "> " + Story.objective_text()

func set_prompt(t: String) -> void:
	if prompt_label.text != t:
		prompt_label.text = t

## What stands in the books of the evenings changes without a signal: while he walks about the line is asked for once a second.
var _asks := 1.0

func _process(delta: float) -> void:
	_asks -= delta
	if _asks <= 0.0:
		_asks = 1.0
		if world != null and is_instance_valid(world) and world.can_open_menu():
			refresh_objective()
	var mx := float(GameState.max_hp())
	shown_hp = lerpf(shown_hp, float(GameState.hp), 0.25)
	if last_hp >= 0 and GameState.hp < last_hp:
		hurt_face_t = 0.6
	last_hp = GameState.hp
	trail_hp = maxf(float(GameState.hp), move_toward(trail_hp, float(GameState.hp), mx * delta * 0.35))
	if hurt_face_t > 0.0:
		hurt_face_t -= delta
	if cash_flash > 0.0:
		cash_flash -= delta
		cash_label.modulate = Color(1.4, 1.4, 1.4) if int(cash_flash * 10) % 2 == 0 else Color.WHITE
	else:
		cash_label.modulate = Color.WHITE
	var shows := _plate_now()
	if shows != _shows:
		_shows = shows
		plate.queue_redraw()
	var p: Player = world.room.player if world and world.room else null
	if p:
		set_prompt(p.current_context_text() if not world.dialogue_active() and InputPrompts.kind != "touch" else "")
	# the action prompt sits above the boss bar while one is showing
	var prompt_y := -64.0 if boss_box.visible else -48.0
	if prompt_label.offset_top != prompt_y:
		prompt_label.offset_top = prompt_y
		prompt_label.offset_bottom = prompt_y + 12.0
	_update_boss()
	_update_cinema(delta)
	fps_label.visible = Settings.show_fps
	if Settings.show_fps:
		_fps_upd -= delta
		if _fps_upd <= 0.0:
			_fps_upd = 0.5
			var f := PerfStats.shown_fps
			fps_label.text = "%d FPS  ·  slowest %d ms" % [int(round(f)), int(round(PerfStats.shown_worst))]
			fps_label.add_theme_color_override("font_color", UIKit.CASHC if f >= 55.0 else (UIKit.MUSTARD if f >= 30.0 else UIKit.DANGER))
	var touch_overlay: bool = world != null and world.touch != null and world.touch.visible and not world.touch.docked
	var right_pad := 84.0 if touch_overlay else 6.0
	if obj_label.offset_right != -right_pad:
		obj_label.offset_right = -right_pad
		obj_label.offset_left = -right_pad - 258.0
	# a clock with many words makes room for his plate where the screen is narrow and the letters are large
	var words := maxf(timer_label.get_minimum_size().x if timer_label.text != "" else 0.0, timer_sub.get_minimum_size().x if timer_sub.text != "" else 0.0)
	var aside := roundf(clampf(plate.position.x + plate.size.x + 8.0 - (size.x - words) * 0.5, 0.0, maxf(0.0, (size.x - words) * 0.5 - 4.0))) if plate.is_visible_in_tree() and plate.modulate.a > 0.1 else 0.0
	if timer_label.offset_left != aside - 60.0:
		timer_label.offset_left = aside - 60.0
		timer_label.offset_right = aside + 60.0
		timer_sub.offset_left = aside - 150.0
		timer_sub.offset_right = aside + 150.0
	# a counter (cup, ladder, shutter, lights) takes the objective's place while it runs, and so does whatever a job puts up
	obj_label.visible = timer_label.text == "" and After.job == null
	# on phones the boss bar fits between the stick and the buttons instead of running under them
	var want_w := 286.0 if touch_overlay else 340.0
	if boss_w != want_w:
		boss_w = want_w
		var bx := -boss_w * 0.5 - (22.0 if touch_overlay else 0.0)
		boss_box.offset_left = bx
		boss_box.offset_right = bx + boss_w
		boss_draw.custom_minimum_size = Vector2(boss_w, 34)
		boss_draw.queue_redraw()
	if levelup.visible:
		levelup_t -= delta
		if levelup_t <= 0.0:
			levelup.visible = false
	var in_scene: bool = world != null and world.room != null and (world.room.cutscene or world.dialogue_active())
	_clock += delta
	_hold_messages(in_scene)
	if hint_t > 0.0:
		hint_t -= delta
		hint_panel.modulate.a = clampf(hint_t, 0.0, 1.0)
		if hint_t <= 0.0 or in_scene:
			# a timed hint never sits over a conversation; it is simply dropped when a scene starts
			hint_t = 0.0
			_set_panel("", "")
	elif lesson_text != "" and not in_scene:
		_set_panel(("GOT IT!  " + lesson_text) if lesson_done else lesson_text, "done" if lesson_done else "tip")
	elif _panel_mode != "":
		_set_panel("", "")
	# toasts stack under the tip panel while it is up, so the two never overlap
	if bulbs.visible and bulbs_lit != bulbs_want:
		bulbs_lit = move_toward(bulbs_lit, bulbs_want, delta * 3.0)
		bulbs.queue_redraw()
	var toast_y := 102.0 if stamps.visible else (bulbs.offset_bottom + 9.0 + bulbs_words + 14.0 * timer_sub.text.count("\n") if bulbs.visible or timer_sub.text != "" else 34.0)
	toast_y = maxf(toast_y, maxf(job.below(), board_to))
	if card_t > 0.0 and toast_y > 34.0:      # above the name card a message stands free; pushed down it would lie on the district's name
		toast_y = maxf(toast_y, card_edge() + 4.0)
	if hint_panel.visible:      # it stands below whatever hangs under the clock: the stamps, the lamps and the words of those who light them
		var hint_y := maxf(60.0, toast_y)
		if hint_panel.position.y != hint_y:
			hint_panel.position.y = hint_y
		toast_y = hint_y + hint_panel.size.y + 3.0
	if toast_box.offset_top != toast_y:
		toast_box.offset_top = toast_y
		toast_box.offset_bottom = toast_y

## How far down the clock and the meters under it hang where something `half` wide to both sides of `x` wants to be read (all on the
## screen). 0 = nothing hangs there.
func hangs_to(x: float, half: float) -> float:
	if not is_visible_in_tree():
		return 0.0
	var off := absf(x - global_position.x - size.x * 0.5) - half - 4.0
	var clock := absf(x - timer_label.get_global_rect().get_center().x) - half - 4.0      # (it may have made room for his plate)
	var low := 0.0
	if timer_label.text != "" and clock < timer_label.size.x * 0.5:
		low = timer_label.offset_bottom
	if timer_sub.text != "" and clock < timer_sub.get_minimum_size().x * 0.5:
		low = maxf(low, timer_sub.offset_top + 14.0 * (1 + timer_sub.text.count("\n")))
	if bulbs.visible and off < 91.0:
		low = maxf(low, bulbs.offset_bottom + 1.0 + bulbs_words)
	if job.busy() and off < 114.0:
		low = maxf(low, job.hangs())
	for c in get_tree().get_nodes_in_group("hangs"):         # the clock and the flaps of Lamplight Pier
		if c.is_visible_in_tree() and off < c.size.x * 0.5:
			low = maxf(low, c.get_meta("to", 0.0))
	if obj_label.is_visible_in_tree() and obj_label.modulate.a > 0.1 and obj_label.text != "":
		var words := minf(obj_label.size.x, obj_label.get_theme_font("font").get_string_size(obj_label.text, HORIZONTAL_ALIGNMENT_LEFT, -1, obj_label.get_theme_font_size("font_size")).x)
		if x + half > obj_label.get_global_rect().end.x - words - 4.0:
			low = maxf(low, obj_label.position.y + obj_label.size.y)
	return global_position.y + low if low > 0.0 else 0.0

## The clock at the top of the screen, and a second, smaller line under it.
func set_timer(t: String, sub: String = "") -> void:
	timer_label.text = t
	timer_sub.text = sub

## The four stamps of the plan: `words` are red already, `fresh` comes down now. See StampCard.
func show_stamps(words: Array, fresh: String = "", secs: float = 3.0) -> void:
	stamps.put(words, fresh, secs)

## A row of `total` lamps, the first `lit` of them on, `out` (counted from 0) dark all the same. 0 lamps = none on the screen.
## `lit` may be a fraction (3.6: the fourth glows a little more than half); `at_once` = they do not fade there, they are there.
func set_bulbs(lit: float, total: int = 12, out: int = -1, at_once: bool = false) -> void:
	bulbs_total = total
	bulbs_out = out
	bulbs_want = lit
	if not bulbs.visible or at_once:
		bulbs_lit = lit
	bulbs.visible = total > 0
	bulbs.queue_redraw()

## The two plates under the lamps: the older trick, the last one, and a flower for every BRAVO. `shake` = the last one came again.
## Messages begin below them. no_sign() takes them away.
func set_sign(old: String, last: String, shake: bool = false, flowers: int = 0) -> void:
	trick_sign.put(old, last, shake, flowers)
	bulbs_words = TrickSign.tall(flowers) + 3.0

func no_sign() -> void:
	if trick_sign.visible:
		trick_sign.away()
		bulbs_words = 0.0

func _draw_bulbs() -> void:
	var step := 14.0
	var x0 := bulbs.size.x * 0.5 - step * (bulbs_total - 1) * 0.5
	bulbs.draw_line(Vector2(x0 - 8, 2), Vector2(x0 + step * (bulbs_total - 1) + 8, 2), Color(0.05, 0.03, 0.07, 0.85), 2.0, true)
	var b := Batch.new()
	for i in bulbs_total:
		var on := clampf(bulbs_lit - i, 0.0, 1.0) if i != bulbs_out else 0.0
		var at := Vector2(x0 + step * i, 7.0)
		if on > 0.0:
			b.circle(at, 7.0 + 5.0 * (1.0 - on), Color(1.0, 0.72, 0.28, 0.22 * on))
		b.circle(at, 4.4, Color(0.05, 0.03, 0.07, 0.9))
		b.circle(at, 3.3, Color(0.30, 0.25, 0.30).lerp(Color(1.0, 0.86, 0.48), on))
		b.circle(at + Vector2(-0.9, -1.0), 1.0, Color(1, 1, 1, 0.35 + 0.6 * on))
		b.rect(Rect2(at.x - 1.6, 1.0, 3.2, 3.0), Color(0.45, 0.36, 0.22))
	b.draw(bulbs)

## What is said stands above the bar of a boss, not across it.
func _lift_caption() -> void:
	if caption_box != null:
		var up := 38.0 if boss_box.visible else 0.0
		caption_box.offset_top = -64.0 - up
		caption_box.offset_bottom = -6.0 - up

## Words that turn by themselves while the game goes on: a radio, a loudspeaker, a song. One at a time, low on the screen.
func caption(who: String, text: String, secs: float) -> void:
	if caption_box == null:
		caption_box = UIKit.vbox(-1)
		caption_box.mouse_filter = Control.MOUSE_FILTER_IGNORE
		caption_box.alignment = BoxContainer.ALIGNMENT_END
		UIKit.place(caption_box, Control.PRESET_CENTER_BOTTOM, -190, -64, 380, 58)
		add_child(caption_box)
	_lift_caption()
	for c in caption_box.get_children():
		c.queue_free()
		caption_box.remove_child(c)
	if text == "":
		return
	if who != "":
		caption_box.add_child(UIKit.outlined(UIKit.label(who, UIKit.MUSTARD, 10, HORIZONTAL_ALIGNMENT_CENTER), 5))
	var l := UIKit.outlined(UIKit.wrap_label(text, 380, UIKit.CREAM), 6)
	l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	caption_box.add_child(l)
	caption_box.modulate.a = 0.0
	if caption_tw:
		caption_tw.kill()
	caption_tw = caption_box.create_tween()
	caption_tw.tween_property(caption_box, "modulate:a", 1.0, 0.18)
	caption_tw.tween_interval(maxf(0.1, secs - 0.4))
	caption_tw.tween_property(caption_box, "modulate:a", 0.0, 0.22)

func show_hint(t: String, dur: float = 6.0) -> void:
	if not Settings.show_hints:
		return
	_set_panel(t, "hint")
	hint_t = dur

## Persistent tip from the Tutor. It stays until the Tutor clears it; a timed hint may cover it briefly.
func set_lesson(t: String, done: bool) -> void:
	lesson_text = t
	lesson_done = done

func _set_panel(t: String, mode: String) -> void:
	if mode == "":
		hint_label.text = ""
		hint_panel.visible = false
		_panel_mode = ""
		return
	if hint_label.text != t or _panel_mode != mode:
		hint_label.text = t
		hint_panel.add_theme_stylebox_override("panel", _done_style if mode == "done" else _tip_style)
		hint_label.add_theme_color_override("font_color", UIKit.CASHC if mode == "done" else UIKit.MUSTARD)
		hint_panel.size = Vector2(400, 0)
		_panel_mode = mode
	hint_panel.visible = true
	hint_panel.modulate.a = 1.0

func set_bosses(list: Array) -> void:
	bosses = list.duplicate() if list else []
	boss_box.visible = not bosses.is_empty()
	_lift_caption()
	if not bosses.is_empty():
		var names: Array = []
		for b in bosses:
			if names.find(b.display_name) < 0:
				names.append(b.display_name)
		boss_name.text = " & ".join(names)
		boss_title = boss_name.text.to_upper()
		boss_trail_v = 1.0
		boss_frac = 1.0

func _update_boss() -> void:
	if bosses.is_empty():
		return
	var hp := 0
	var mx := 0
	for b in bosses:
		if is_instance_valid(b):
			hp += maxi(b.hp, 0)
			mx += b.max_hp
	if mx <= 0:
		return
	boss_frac = float(hp) / float(mx)
	boss_trail_v = maxf(boss_frac, lerpf(boss_trail_v, boss_frac, 0.04))
	boss_hp_text.text = "%d%%" % int(ceil(100.0 * boss_frac))
	boss_draw.queue_redraw()

## Messages do not talk over people: what comes up while a text box is open, or just before one opens, waits until Nico can move
## again. So does the LEVEL UP card, for the whole of a scene.
const FRESH := 1.2               # seconds: whatever has stood there for less has not been read yet
var _later: Array = []           # [words, colour, seconds] of the messages that wait
var _level_later: Array = []     # [level, gains]
var _talk_was := false
var _clock := 0.0

func _hold_messages(in_scene: bool) -> void:
	var talk: bool = world != null and world.dialogue_active()
	if talk and not _talk_was:
		for p in toast_box.get_children():
			if p.has_meta("said") and _clock - float(p.get_meta("born")) < FRESH:
				_later.append(p.get_meta("said"))
			toast_box.remove_child(p)
			p.queue_free()
	_talk_was = talk
	if in_scene and levelup.visible:
		if LEVEL_SECS - levelup_t < FRESH:
			_level_later = levelup.get_meta("said")
		levelup.visible = false
	if in_scene or talk or After.paying:
		return
	if not _level_later.is_empty():
		var l := _level_later
		_level_later = []
		show_level_up(l[0], l[1])
	while not _later.is_empty() and toast_box.get_child_count() < 3:      # more than three push each other out unread
		var m: Array = _later.pop_front()
		toast(m[0], m[1], m[2])

func toast(msg: String, col: Color = UIKit.CREAM, dur: float = 2.6) -> void:
	if world != null and world.dialogue_active():
		_later.append([msg, col, dur])
		return
	var p := PanelContainer.new()
	p.set_meta("said", [msg, col, dur])
	p.set_meta("born", _clock)
	p.add_theme_stylebox_override("panel", UIKit.panel_style(Color(0.1, 0.07, 0.12, 0.88), Color(0.9, 0.85, 0.7, 0.6), 1))
	p.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var l := UIKit.wrap_label(msg, 300, col)
	l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	p.add_child(l)
	toast_box.add_child(p)
	while toast_box.get_child_count() > 3:
		toast_box.get_child(0).queue_free()
		toast_box.remove_child(toast_box.get_child(0))
	var tw := p.create_tween()
	tw.tween_interval(dur)
	tw.tween_property(p, "modulate:a", 0.0, 0.4)
	tw.tween_callback(p.queue_free)

## Night stripes, the way a sleeve wears them: up to four slanted bars, from the fifth on one bar and the number.
static func _stripes(c: Control, at: Vector2, n: int, h: float = 7.0) -> void:
	for i in (n if n <= 4 else 1):
		c.draw_colored_polygon(_skew_rect(Rect2(at + Vector2(i * h * 0.6, 0), Vector2(h * 0.34, h)), h * 0.3), UIKit.XPC)
	if n > 4:
		c.draw_string(UIKit.font_num, at + Vector2(h * 0.75, h), str(n), HORIZONTAL_ALIGNMENT_LEFT, -1, int(h * 1.3), UIKit.XPC)

const LEVEL_SECS := 3.2
func show_level_up(level: int, gains: Dictionary) -> void:
	if world != null and world.room != null and (world.room.cutscene or world.dialogue_active() or After.paying):
		_level_later = [level, gains]
		return
	if world != null and world.has_method("cheer_level"):
		world.cheer_level()
	levelup.set_meta("said", [level, gains])
	for c in levelup.get_children():
		c.queue_free()
	var v := UIKit.vbox(1)
	levelup.add_child(v)
	if gains.has("stripe"):          # past the last level: nothing to learn, tickets for the fair
		v.add_child(UIKit.heading(Act4Part.short("stripe", int(gains.stripe)), UIKit.XPC))
		v.add_child(UIKit.wrap_label(Act4Part.short("stripe sub" if GameState.check("gate:prizes") else "stripe early", int(gains.tickets)), 170, UIKit.CREAM))
		levelup.visible = true
		levelup_t = LEVEL_SECS
		return
	v.add_child(UIKit.heading("LEVEL UP!  Lv %d" % level, UIKit.XPC))
	var parts: Array = []
	for s in ["hp", "atk", "def", "agi", "tec"]:
		if int(gains.get(s, 0)) > 0:
			parts.append("%s +%d" % [s.to_upper(), int(gains[s])])
	v.add_child(UIKit.wrap_label("  ".join(parts), 170, UIKit.CREAM))
	if str(gains.get("auto", "")) != "":
		v.add_child(UIKit.wrap_label("Point auto-spent on %s (change in Status)." % str(gains.auto).to_upper(), 170, UIKit.DIM))
	elif GameState.points > 0:
		v.add_child(UIKit.wrap_label("+1 stat point! Spend it in Status %s. Build ideas are there too." % InputPrompts.tag("status"), 170, UIKit.MUSTARD))
	levelup.visible = true
	levelup_t = LEVEL_SECS

# ---------------------------------------------------------------- custom-drawn HUD pieces
static func _skew_rect(r: Rect2, sk: float) -> PackedVector2Array:
	return PackedVector2Array([Vector2(r.position.x + sk, r.position.y), Vector2(r.end.x + sk, r.position.y),
		Vector2(r.end.x, r.end.y), Vector2(r.position.x, r.end.y)])

func _skew_bar(c: Control, r: Rect2, frac: float, trail: float, fill: Color, back: Color, sk: float) -> void:
	c.draw_colored_polygon(_skew_rect(r.grow(1.0), sk), Color(0.04, 0.03, 0.06, 0.9))
	c.draw_colored_polygon(_skew_rect(r, sk), back)
	if trail > frac:
		var tr := Rect2(r.position, Vector2(r.size.x * clampf(trail, 0.0, 1.0), r.size.y))
		c.draw_colored_polygon(_skew_rect(tr, sk), Color(1.0, 0.93, 0.8, 0.9))
	if frac > 0.0:
		var fr := Rect2(r.position, Vector2(maxf(r.size.x * clampf(frac, 0.0, 1.0), sk + 1.0), r.size.y))
		c.draw_colored_polygon(_skew_rect(fr, sk), fill)
		var hl := Rect2(fr.position, Vector2(fr.size.x, maxf(1.0, r.size.y * 0.35)))
		c.draw_colored_polygon(_skew_rect(hl, sk * 0.35), Color(1, 1, 1, 0.22))

## All that the plate is made of. It is drawn again only when something of this has changed (thirty shapes and texts are too much for every
## tick), so _draw_plate may use nothing else that moves. Its two pictures stay loaded for as long as they are in here.
func _plate_now() -> Dictionary:
	var r: Room = world.room if world else null
	var p: Player = r.player if r else null
	var mx := float(GameState.max_hp())
	var hpf := clampf(float(GameState.hp) / mx, 0.0, 1.0)
	var face := 0
	if hurt_face_t > 0.0:
		face = 3
	elif hpf < 0.3:
		face = 4
	elif r and r.combat_active():
		face = 2
	var s := {"hp": GameState.hp, "full": hpf, "trail": trail_hp / mx, "face": face, "photo": SpriteLib.portrait_info("nico").texture,
		"level": GameState.level, "points": GameState.points, "stripes": GameState.stripes(), "ng": GameState.ng_cycle, "cash": GameState.cash,
		"flash": cash_flash > 0.0 and int(cash_flash * 10) % 2 == 0, "xp": float(GameState.xp) / float(GameState.xp_needed(GameState.level)),
		"arm": "", "pips": -1}
	if p and p.held != "":
		var w := Content.weapon(p.held)
		s.arm = str(w.get("name", p.held))
		s.icon = SpriteLib.icon(w.get("icon", "w_" + p.held))
		if int(w.get("durability", 1)) > 1:
			s.pips = int(ceil(10.0 * float(p.held_dur) / float(maxi(p.held_max, 1))))
	else:
		s.icon = SpriteLib.icon("stat_atk")
	return s

func _draw_plate() -> void:
	if _shows.is_empty():
		_shows = _plate_now()
	var c := plate
	var s := _shows
	# backing plate with a slanted right edge
	c.draw_colored_polygon(PackedVector2Array([Vector2(-6, -6), Vector2(196, -6), Vector2(182, 50), Vector2(-6, 50)]), Color(0.05, 0.035, 0.07, 0.62))
	c.draw_line(Vector2(-6, 50), Vector2(182, 50), Color(0.95, 0.72, 0.23, 0.55), 1.0)
	# portrait medallion
	var med := Rect2(0, 0, 34, 34)
	var sb := StyleBoxFlat.new()
	sb.bg_color = Color(0.16, 0.11, 0.18)
	sb.border_color = UIKit.MUSTARD
	sb.set_border_width_all(1)
	sb.set_corner_radius_all(5)
	sb.anti_aliasing = true
	c.draw_style_box(sb, med)
	if s.photo:
		var ps := float(s.photo.get_height())
		c.draw_texture_rect_region(s.photo, med.grow(-1.5), Rect2(s.face * ps, 0, ps, ps))
	# name + level badge + cash
	var fb := UIKit.font_big
	var fn := UIKit.font_num
	c.draw_string_outline(fb, Vector2(40, 10), "NICO", HORIZONTAL_ALIGNMENT_LEFT, -1, 10, 3, Color(0.05, 0.03, 0.07))
	c.draw_string(fb, Vector2(40, 10), "NICO", HORIZONTAL_ALIGNMENT_LEFT, -1, 10, UIKit.CREAM)
	var badge := Rect2(80, 1, 26, 10)
	c.draw_colored_polygon(_skew_rect(badge, 2.0), UIKit.MUSTARD)
	c.draw_string(fn, Vector2(84, 9.5), "LV %d" % s.level, HORIZONTAL_ALIGNMENT_LEFT, -1, 9, UIKit.INK)
	if s.points > 0:
		c.draw_string(fn, Vector2(110, 9.5), "+%d" % s.points, HORIZONTAL_ALIGNMENT_LEFT, -1, 9, UIKit.XPC)
	elif s.stripes > 0:
		_stripes(c, Vector2(111, 2.5), s.stripes)
	if s.ng > 0:
		var ng := "NG+" if s.ng == 1 else "NG+%d" % s.ng
		c.draw_string_outline(fn, Vector2(0, 45), ng, HORIZONTAL_ALIGNMENT_CENTER, 34, 9, 3, Color(0.05, 0.03, 0.07))
		c.draw_string(fn, Vector2(0, 45), ng, HORIZONTAL_ALIGNMENT_CENTER, 34, 9, UIKit.DANGER.lightened(0.2))
	var cash_col := UIKit.CASHC.lightened(0.5) if s.flash else UIKit.CASHC
	c.draw_string_outline(fn, Vector2(124, 10), "$%d" % s.cash, HORIZONTAL_ALIGNMENT_RIGHT, 52, 11, 3, Color(0.05, 0.03, 0.07))
	c.draw_string(fn, Vector2(124, 10), "$%d" % s.cash, HORIZONTAL_ALIGNMENT_RIGHT, 52, 11, cash_col)
	# HP + XP
	var hp_col := Color(0.9, 0.26, 0.28) if s.full > 0.3 else Color(1.0, 0.55, 0.2)
	_skew_bar(c, Rect2(40, 15, 112, 8), s.full, s.trail, hp_col, Color(0.25, 0.07, 0.1), 3.0)
	c.draw_string_outline(fn, Vector2(156, 23), "%d" % s.hp, HORIZONTAL_ALIGNMENT_LEFT, -1, 10, 3, Color(0.05, 0.03, 0.07))
	c.draw_string(fn, Vector2(156, 23), "%d" % s.hp, HORIZONTAL_ALIGNMENT_LEFT, -1, 10, UIKit.CREAM)
	_skew_bar(c, Rect2(40, 26, 104, 3), s.xp, 0.0, UIKit.XPC, Color(0.06, 0.16, 0.2), 1.5)
	# weapon row
	var what: String = s.arm if s.arm != "" else "Fists"
	if s.icon:
		c.draw_texture_rect(s.icon, Rect2(40, 33, 12, 12), false)
	c.draw_string_outline(UIKit.font_small, Vector2(55, 43), what, HORIZONTAL_ALIGNMENT_LEFT, -1, 9, 3, Color(0.05, 0.03, 0.07))
	c.draw_string(UIKit.font_small, Vector2(55, 43), what, HORIZONTAL_ALIGNMENT_LEFT, -1, 9, UIKit.CREAM if s.arm != "" else UIKit.DIM)
	if s.pips >= 0:
		for i in 10:
			c.draw_rect(Rect2(124 + i * 5, 37, 3.5, 5), UIKit.MUSTARD if i < s.pips else Color(0.3, 0.25, 0.3, 0.8))

func _draw_boss() -> void:
	var c := boss_draw
	var fb := UIKit.font_big
	var bw := boss_w
	c.draw_colored_polygon(PackedVector2Array([Vector2(0, 2), Vector2(bw, 2), Vector2(bw - 8, 33), Vector2(-8, 33)]), Color(0.05, 0.03, 0.07, 0.72))
	c.draw_string_outline(fb, Vector2(6, 15), boss_title, HORIZONTAL_ALIGNMENT_LEFT, bw - 60, 11, 3, Color(0.05, 0.03, 0.07))
	c.draw_string(fb, Vector2(6, 15), boss_title, HORIZONTAL_ALIGNMENT_LEFT, bw - 60, 11, Color(1.0, 0.86, 0.8))
	c.draw_string(UIKit.font_num, Vector2(bw - 74, 15), boss_hp_text.text, HORIZONTAL_ALIGNMENT_RIGHT, 64, 10, UIKit.CREAM)
	_skew_bar(c, Rect2(4, 20, bw - 16, 8), boss_frac, boss_trail_v, UIKit.DANGER, Color(0.22, 0.05, 0.08), 4.0)

# ---------------------------------------------------------------- cinematics
var hush := false            # a scene that wants nothing on the screen but itself

## How much of the street the lower black bar covers at this moment.
func bar_h() -> float:
	return BAR_H * bars * bars * (3.0 - 2.0 * bars) if bar_bot.visible else 0.0

func _update_cinema(delta: float) -> void:
	var want := 1.0 if world and world.room and world.room.cutscene and Settings.cinematic_bars else 0.0
	bars = move_toward(bars, want, delta * 3.2)
	var e := bars * bars * (3.0 - 2.0 * bars)
	# on a screen higher than the street (4:3 without the touch deck) the bars come from the edge of the screen, or the street would go on behind them
	var over := maxf(position.y, 0.0)
	var under := get_viewport_rect().size.y - position.y - size.y if over > 0.0 else 0.0
	bar_top.offset_top = -over - 2.0
	bar_top.offset_bottom = lerpf(-over, BAR_H, e)
	bar_bot.offset_top = lerpf(under, -BAR_H, e)
	bar_bot.offset_bottom = under + 2.0
	bar_top.visible = bars > 0.0
	# the clock and its second line stand inside the bar, not across its edge
	timer_label.offset_top = lerpf(8.0, 1.0, e)
	timer_label.offset_bottom = timer_label.offset_top + 16.0
	timer_sub.offset_top = lerpf(26.0, 15.0, e)
	timer_sub.offset_bottom = timer_sub.offset_top + 14.0
	# phone deck: the deck already frames the bottom, and a second bar there would cut across the street
	bar_bot.visible = bars > 0.0 and not (world and world.playfield_top() < 0.0)
	var hud_a := 0.0 if hush else 1.0 - e
	plate.modulate.a = hud_a
	obj_label.modulate.a = hud_a
	job.modulate.a = hud_a
	trick_sign.modulate.a = hud_a
	bulbs.modulate.a = hud_a if trick_sign.visible else 1.0          # applause is not counted in a scene; other lamps have something to say there
	if card_t > 0.0:
		card_t -= delta
		card.queue_redraw()
	elif card.visible:
		card.visible = false
	if flash_rect.color.a > 0.0:
		flash_rect.color.a = maxf(0.0, flash_rect.color.a - delta * 2.5)

## Boss name card: slides in, holds, slides out (about 2.6 s). Purely visual.
var card_accent := UIKit.DANGER

func show_card(title: String, sub: String, accent: Color = UIKit.DANGER) -> void:
	card_accent = accent
	card_name = title.to_upper()
	card_sub = sub
	card_t = 2.6
	card.visible = true
	card.queue_redraw()

func screen_flash(strength: float = 0.7) -> void:
	flash_rect.color = Color(1, 0.96, 0.9, clampf(strength * Settings.flash, 0.0, 0.85))

## How far down and how far to the right the card reaches when it is out.
func card_edge() -> float:
	return card.size.y * 0.36 + 25.0

func card_right() -> float:
	return card.get_global_rect().position.x + card.size.x * 0.62 + 30.0

func _draw_card() -> void:
	if card_t <= 0.0:
		return
	var t := 2.6 - card_t
	var inn := clampf(t / 0.35, 0.0, 1.0)
	var out := clampf(card_t / 0.4, 0.0, 1.0)
	var k := minf(inn * inn * (3.0 - 2.0 * inn), out)
	var w := card.size.x
	var y := card.size.y * 0.36
	var slide := (1.0 - k) * -w * 0.5
	var band := PackedVector2Array([Vector2(slide - 20, y - 26), Vector2(slide + w * 0.62 + 30, y - 26),
		Vector2(slide + w * 0.62, y + 22), Vector2(slide - 20, y + 22)])
	card.draw_colored_polygon(band, Color(0.05, 0.03, 0.07, 0.86 * k))
	card.draw_colored_polygon(PackedVector2Array([Vector2(slide - 20, y + 22), Vector2(slide + w * 0.62, y + 22),
		Vector2(slide + w * 0.62 - 1.5, y + 25), Vector2(slide - 20, y + 25)]), Color(card_accent, k))
	var fb := UIKit.font_big
	var tx := 28.0 + slide + (1.0 - inn) * 40.0
	card.draw_string_outline(fb, Vector2(tx, y + 4), card_name, HORIZONTAL_ALIGNMENT_LEFT, -1, 24, 4, Color(0.05, 0.03, 0.07, k))
	card.draw_string(fb, Vector2(tx, y + 4), card_name, HORIZONTAL_ALIGNMENT_LEFT, -1, 24, Color(1.0, 0.9, 0.82, k))
	card.draw_string(UIKit.font_bold, Vector2(tx + 2, y + 17), card_sub.to_upper(), HORIZONTAL_ALIGNMENT_LEFT, -1, 10, Color(UIKit.MUSTARD, k))
