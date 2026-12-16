class_name StatusMenu
extends Menu
## Character sheet: Stats (point spending, and where each number comes from), Techniques (control cards),
## Bag (food/key items/gear), Weapons. The list is on the left; the card on the right explains whatever is
## selected. Focusing a stat, a dish, a weapon family or a workbench line shows what it would change, as
## numbers the game itself computes (Preview / PreviewText), against a named reference fighter. Looking never
## changes anything. Built from SheetKit pieces, which reuse the HUD's slanted shapes.

const TABS := ["Stats", "Techniques", "Bag", "Weapons"]
var tab := 0
var body: VBoxContainer
var info_label: Label
var tab_buttons: Array = []
var detail_card: PanelContainer
var detail_title: Label
var detail_extra: VBoxContainer
var detail_hint: Label
var _bars: Array = []
var _opened := false
var _anim_body := true

func build() -> void:
	_bars.clear()
	var vs := get_viewport_rect().size
	var w := clampf(vs.x - 24.0, 560.0, 800.0)
	var h := clampf(vs.y - 16.0, 320.0, 470.0)
	var c := make_frame("", Vector2(w, h))
	dim.color = Color(0.02, 0.012, 0.035, 0.8)
	var sheet := SheetKit.flat(SheetKit.SHEET_BG, 10.0, SheetKit.LINE, 1)
	sheet.shadow_color = Color(0, 0, 0, 0.55)
	sheet.shadow_size = 14
	sheet.shadow_offset = Vector2(0, 4)
	sheet.content_margin_left = 12; sheet.content_margin_right = 12; sheet.content_margin_top = 10; sheet.content_margin_bottom = 10
	root_panel.add_theme_stylebox_override("panel", sheet)
	c.add_theme_constant_override("separation", 6)
	c.add_child(_header())
	c.add_child(SheetKit.accent_rule())
	c.add_child(_tab_bar())
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 10)
	row.size_flags_vertical = Control.SIZE_EXPAND_FILL
	c.add_child(row)
	var sc := ScrollContainer.new()
	sc.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	sc.follow_focus = true
	sc.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	sc.size_flags_vertical = Control.SIZE_EXPAND_FILL
	SheetKit.style_scroll(sc)
	row.add_child(sc)
	var gutter := MarginContainer.new()
	gutter.add_theme_constant_override("margin_right", 8)
	gutter.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	sc.add_child(gutter)
	body = UIKit.vbox(5)
	body.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	gutter.add_child(body)
	row.add_child(_detail_panel(clampf(w * 0.34, 180.0, 250.0)))
	match tab:
		0: _build_stats()
		1: _build_techniques()
		2: _build_bag()
		3: _build_weapons()
	_default_detail()
	first_focus = tab_buttons[tab]
	_animate_in()

func _set_tab(i: int) -> void:
	tab = i
	_anim_body = true
	rebuild()

func _touch() -> bool:
	return InputPrompts.kind == "touch"

# ---------------------------------------------------------------- frame
func _header() -> Control:
	var gs := GameState
	var head := PanelContainer.new()
	var hs := SheetKit.flat(SheetKit.HEAD_BG, 8.0, SheetKit.LINE, 1)
	hs.content_margin_left = 8; hs.content_margin_right = 8; hs.content_margin_top = 6; hs.content_margin_bottom = 7
	head.add_theme_stylebox_override("panel", hs)
	head.add_child(SheetKit.Stripes.new())
	var h := UIKit.hbox(10)
	head.add_child(h)
	var por := SheetKit.Portrait.new(SheetKit.fs(40))
	por.level_text = "LV %d" % gs.level
	h.add_child(por)
	var who := UIKit.vbox(3)
	who.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	who.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	h.add_child(who)
	var name_row := UIKit.hbox(6)
	name_row.add_child(SheetKit.label("NICO VALE", 15.0, UIKit.CREAM, UIKit.font_big))
	if gs.ng_cycle > 0:
		name_row.add_child(SheetKit.chip("NG+" if gs.ng_cycle == 1 else "NG+%d" % gs.ng_cycle, UIKit.DANGER, Color.WHITE))
	who.add_child(name_row)
	var chips := UIKit.hbox(5)
	chips.add_child(SheetKit.chip("$%d" % gs.cash, Color(UIKit.CASHC.r, UIKit.CASHC.g, UIKit.CASHC.b, 0.16), UIKit.CASHC, 10.0))
	if gs.points > 0:
		var pc := SheetKit.chip("+%d POINT%s" % [gs.points, "S" if gs.points != 1 else ""], SheetKit.PINK, Color.WHITE, 10.0)
		chips.add_child(pc)
		_pulse(pc)
	who.add_child(chips)
	var bars := UIKit.vbox(2)
	bars.custom_minimum_size = Vector2(SheetKit.fs(150), 0)
	bars.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	bars.add_child(_bar_caption("HP", "%d / %d" % [gs.hp, gs.max_hp()]))
	var hpb := SheetKit.SkewBar.new(SheetKit.fs(7))
	hpb.max_v = float(gs.max_hp())
	var hpf := float(gs.hp) / maxf(1.0, float(gs.max_hp()))
	hpb.segs = [[float(gs.hp), Color(0.9, 0.26, 0.28) if hpf > 0.3 else Color(1.0, 0.55, 0.2)]]
	hpb.back = Color(0.3, 0.07, 0.1, 0.7)
	bars.add_child(hpb)
	_bars.append(hpb)
	var maxed := gs.level >= gs.MAX_LEVEL
	var need := gs.xp_needed(gs.level)
	bars.add_child(_bar_caption("XP", "MAX LEVEL" if maxed else "%d / %d" % [gs.xp, need]))
	var xpb := SheetKit.SkewBar.new(SheetKit.fs(4))
	xpb.max_v = 1.0 if maxed else float(need)
	xpb.segs = [[1.0 if maxed else float(gs.xp), UIKit.XPC]]
	xpb.back = Color(0.06, 0.16, 0.2, 0.8)
	bars.add_child(xpb)
	_bars.append(xpb)
	h.add_child(bars)
	h.add_child(_back())
	return head

func _bar_caption(name: String, value: String) -> HBoxContainer:
	var r := UIKit.hbox(4)
	r.add_child(SheetKit.caps(name, 7.5, UIKit.DIM))
	var sp := Control.new()
	sp.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	r.add_child(sp)
	r.add_child(SheetKit.num(value, 10.0, UIKit.CREAM))
	return r

## Always-visible Back control (touch and mouse), with the key or button that does the same.
func _back() -> Control:
	var b := SheetKit.Card.new()
	b.text = "Back"
	b.hide_text()
	b.focus_mode = Control.FOCUS_NONE
	b.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	b.box.add_child(SheetKit.caps("Back", 9.0, UIKit.CREAM))
	match InputPrompts.kind:
		"keyboard": b.box.add_child(SheetKit.keycap("Esc"))
		"gamepad": b.box.add_child(SheetKit.keycap("", SpriteLib.ui2_half("gp_b")))
	b.fit()
	b.pressed.connect(func():
		if back_allowed:
			Audio.sfx("ui_cancel", -6.0, 0.0)
			close())
	return b

func _tab_bar() -> Control:
	var bar := UIKit.hbox(5)
	var kind := InputPrompts.kind
	if kind == "keyboard":
		bar.add_child(SheetKit.keycap("Q"))
	elif kind == "gamepad":
		bar.add_child(SheetKit.keycap("", SpriteLib.ui2_half("gp_lb")))
	tab_buttons.clear()
	for i in TABS.size():
		var b := SheetKit.tab(TABS[i], i == tab, func(): _set_tab(i))
		if i == 0 and GameState.points > 0:
			SheetKit.badge_on(b, str(GameState.points))
		b.focus_entered.connect(func():
			if i == tab:
				_default_detail())
		bar.add_child(b)
		tab_buttons.append(b)
	if kind == "keyboard":
		bar.add_child(SheetKit.keycap("R"))
	elif kind == "gamepad":
		bar.add_child(SheetKit.keycap("", SpriteLib.ui2_half("gp_rb")))
	return bar

func _detail_panel(dw: float) -> Control:
	detail_card = PanelContainer.new()
	detail_card.custom_minimum_size = Vector2(dw, 0)
	detail_card.size_flags_vertical = Control.SIZE_EXPAND_FILL
	_detail_style(UIKit.MUSTARD)
	var sc := ScrollContainer.new()
	sc.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	SheetKit.style_scroll(sc)
	detail_card.add_child(sc)
	var v := UIKit.vbox(6)
	v.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	sc.add_child(v)
	detail_title = SheetKit.wrap("", 12.0, UIKit.MUSTARD)
	detail_title.add_theme_font_override("font", UIKit.font_big)
	v.add_child(detail_title)
	detail_extra = UIKit.vbox(2)
	v.add_child(detail_extra)
	info_label = SheetKit.wrap("", 10.0, UIKit.DIM)
	v.add_child(info_label)
	detail_hint = SheetKit.wrap("", 8.5, UIKit.DIM)
	v.add_child(detail_hint)
	return detail_card

func _detail_style(col: Color) -> void:
	var s := SheetKit.flat(Color(0.1, 0.074, 0.135, 0.96), 8.0)
	s.border_color = col
	s.border_width_top = 2
	s.content_margin_left = 10; s.content_margin_right = 8; s.content_margin_top = 9; s.content_margin_bottom = 8
	detail_card.add_theme_stylebox_override("panel", s)

## Fill the detail card: title in the item's colour, optional legend rows, then the text.
func _show(title: String, col: Color, text: String, strong: bool = false, legend: Array = [], hint: String = "") -> void:
	detail_title.text = title
	detail_title.add_theme_color_override("font_color", col)
	_detail_style(col)
	for ch in detail_extra.get_children():
		ch.queue_free()
	for r in legend:
		detail_extra.add_child(r)
	detail_extra.visible = not legend.is_empty()
	detail_hint.text = hint
	detail_hint.visible = hint != ""
	_info(text, strong)

## Text in the detail card. Previews (strong) are set in the brighter colour so the numbers read first.
func _info(text: String, strong: bool = false) -> void:
	info_label.text = text
	info_label.add_theme_color_override("font_color", UIKit.CREAM if strong else UIKit.DIM)

func _legend(name: String, value: String, col: Color) -> HBoxContainer:
	var h := UIKit.hbox(6)
	h.add_child(SheetKit.Pips.new(1, 1, col, SheetKit.fs(6)))
	var l := SheetKit.label(name, 9.5, UIKit.CREAM)
	l.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	h.add_child(l)
	if value != "":
		h.add_child(SheetKit.num(value, 11.0, UIKit.CREAM))
	return h

func _default_detail() -> void:
	match tab:
		0:
			var legend := []
			for src in SheetKit.SOURCES:
				legend.append(_legend(SheetKit.SOURCE_NAME[src] + (" (stat colour)" if src == "level" else ""), "", SheetKit.source_color(src, "atk")))
			var hint := ""
			if GameState.points > 0:
				hint = ("Tap" if _touch() else "Pick") + " a stat to add a point. Each bar shows where the number comes from."
			else:
				hint = ("Tap" if _touch() else "Select") + " a stat to see what a point there would change."
			_show("HOW NICO GROWS", UIKit.MUSTARD, "Each level: +7 HP, +1 ATK, +1 DEF, +0.5 AGI, +0.5 TEC and 1 stat point. Food adds small boosts for good, up to each cap.", false, legend, hint)
		1:
			_show("MOVES & TECHNIQUES", UIKit.MUSTARD, "Basic moves work from the start. Techniques come from fighting manuals sold at Benny's Rec Center and Hollis Books, and work in any fight once learned.", false, [], ("Tap" if _touch() else "Select") + " a technique you know to preview it.")
		2:
			_show("TAKEOUT BAG", UIKit.CASHC, "Eat any time, even mid-fight from this menu. Food heals, and some dishes add a small permanent boost, up to each stat's cap.", false, [], ("Tap a dish to eat it." if _touch() else "Confirm on a dish to eat it."))
		3:
			_show("WEAPONS", UIKit.MUSTARD, "Using a weapon family makes it stronger (mastery, max 5). Mara upgrades families at her workbench in the Quinn Garage.", false, [], ("Tap" if _touch() else "Select") + " a line to see what it changes.")

func _animate_in() -> void:
	if not _opened:
		_opened = true
		root_panel.modulate.a = 0.0
		create_tween().tween_property(root_panel, "modulate:a", 1.0, 0.14)
	if not _anim_body:
		_anim_body = true
		return
	body.modulate.a = 0.0
	create_tween().tween_property(body, "modulate:a", 1.0, 0.16)
	var i := 0
	for b in _bars:
		b.set_fill(0.0)
		create_tween().tween_method(b.set_fill, 0.0, 1.0, 0.38).set_delay(0.03 * i).set_trans(Tween.TRANS_QUART).set_ease(Tween.EASE_OUT)
		i += 1

func _pulse(n: CanvasItem) -> void:
	var tw := n.create_tween().set_loops()
	tw.tween_property(n, "modulate:a", 0.62, 0.7).set_trans(Tween.TRANS_SINE)
	tw.tween_property(n, "modulate:a", 1.0, 0.7).set_trans(Tween.TRANS_SINE)

## The weapon in Nico's hands right now ("" if none, or when the menu is not hosted by the game world).
func _held() -> String:
	var w = host
	if w and w.get("room") and w.room and w.room.player:
		return str(w.room.player.held)
	return ""

func _unhandled_input(event: InputEvent) -> void:
	if is_top():
		if event.is_action_pressed("ui_page_down") or event.is_action_pressed("status"):
			get_viewport().set_input_as_handled()
			if event.is_action_pressed("status"):
				close()
				return
			_set_tab((tab + 1) % TABS.size())
			return
		if event.is_action_pressed("ui_page_up"):
			get_viewport().set_input_as_handled()
			_set_tab((tab - 1 + TABS.size()) % TABS.size())
			return
	super._unhandled_input(event)

## Plain list row: icon, a bold name and one dim line (cut with "..." when narrow; the card shows it whole).
func _item_card(text: String, icon: Texture2D, name: String, sub: String, sub_col: Color, cb: Callable) -> SheetKit.Card:
	var c := SheetKit.card(text, cb)
	c.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	if icon:
		var ic := UIKit.icon_rect(icon, SheetKit.fs(20))
		ic.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		c.box.add_child(ic)
	var v := UIKit.vbox(0)
	v.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	v.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	v.add_child(_line(name, 10.0, UIKit.CREAM, UIKit.font_bold))
	if sub != "":
		v.add_child(_line(sub, 8.5, sub_col))
	c.box.add_child(v)
	c.fit()
	return c

func _line(text: String, size: float, col: Color, font: Font = null) -> Label:
	var l := SheetKit.label(text, size, col, font)
	l.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	l.clip_text = true
	l.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
	return l

func _grid() -> GridContainer:
	var g := GridContainer.new()
	g.columns = 2
	g.add_theme_constant_override("h_separation", 6)
	g.add_theme_constant_override("v_separation", 6)
	g.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	return g

func _note(text: String) -> Label:
	return SheetKit.wrap(text, 9.5, UIKit.DIM)

# ---------------------------------------------------------------- stats
func _stat_info(s: String) -> String:
	return "%s\n%s" % [GameState.STAT_INFO[s], PreviewText.stat_point(s, _held())]

## A late-game value for the stat (max level, its food cap and a fair share of points): bars fill toward it.
func _stat_ref(s: String) -> float:
	var gs := GameState
	var lv := floorf(float(gs.LEVEL_GAIN[s]) * float(gs.MAX_LEVEL - 1))
	var pts := 5.0 * (gs.POINT_HP if s == "hp" else 1)
	return float(gs.BASE[s]) + lv + float(Content.food_caps.get(s, 8)) + pts

func _build_stats() -> void:
	var gs := GameState
	if gs.points > 0:
		body.add_child(_points_banner(gs.points))
	for s in gs.STATS:
		body.add_child(_stat_row(s))
	body.add_child(UIKit.spacer(2))
	var auto_b := _toggle("Auto-spend level-up points", "Balanced", "I choose", gs.auto_alloc, func(on: bool): gs.auto_alloc = on)
	auto_b.focus_entered.connect(func(): _show("AUTO-SPEND", UIKit.MUSTARD, "Balanced auto-spend cycles ATK, DEF, TEC, AGI, HP. Turn it off to bank points and spend them here."))
	body.add_child(auto_b)
	var guide := SheetKit.card("Build ideas: three ways to grow Nico", func():
		if host and host.has_method("push_menu"):
			host.push_menu(BuildGuideMenu.new()), true)
	guide.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	guide.chevron = true
	guide.fit()
	guide.focus_entered.connect(func(): _show("BUILD IDEAS", UIKit.MUSTARD, "Advice only: which stat, dishes and manuals suit a brawler, a weapon specialist or a counter fighter. Nothing is locked or chosen for you."))
	body.add_child(guide)
	body.add_child(UIKit.spacer(2))
	body.add_child(SheetKit.section("Career"))
	var st: Dictionary = gs.stats
	var tiles := UIKit.hbox(6)
	for pair in [["Defeated", str(int(st.get("defeated", 0)))], ["Knockouts", str(int(st.get("deaths", 0)))], ["Meals", str(int(st.get("food_eaten", 0)))], ["Playtime", UIKit.fmt_time(float(st.get("playtime", 0)))]]:
		var p := PanelContainer.new()
		var ps := SheetKit.flat(Color(1, 1, 1, 0.035), 6.0, SheetKit.LINE, 1)
		ps.content_margin_left = 8; ps.content_margin_right = 6; ps.content_margin_top = 3; ps.content_margin_bottom = 4
		p.add_theme_stylebox_override("panel", ps)
		p.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		var v := UIKit.vbox(0)
		v.add_child(SheetKit.num(pair[1], 13.0, UIKit.CREAM))
		v.add_child(SheetKit.caps(pair[0], 7.0, UIKit.DIM))
		p.add_child(v)
		tiles.add_child(p)
	body.add_child(tiles)

func _points_banner(n: int) -> Control:
	var p := PanelContainer.new()
	var pk := SheetKit.PINK
	var s := SheetKit.flat(Color(pk.r, pk.g, pk.b, 0.12), 6.0, Color(pk.r, pk.g, pk.b, 0.7), 1)
	s.content_margin_left = 10; s.content_margin_right = 8; s.content_margin_top = 4; s.content_margin_bottom = 5
	p.add_theme_stylebox_override("panel", s)
	var h := UIKit.hbox(8)
	h.add_child(SheetKit.label("%d POINT%s" % [n, "S" if n != 1 else ""], 11.0, pk, UIKit.font_big))
	var t := SheetKit.wrap(("Tap" if _touch() else "Pick") + " a stat below to add one.", 9.5, UIKit.CREAM)
	t.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	h.add_child(t)
	p.add_child(h)
	_pulse(p)
	return p

func _stat_row(s: String) -> Control:
	var gs := GameState
	var bd: Dictionary = gs.stat_breakdown(s)
	var col: Color = SheetKit.STAT_COL[s]
	var row := SheetKit.card(s.to_upper(), func(): _press_stat(s))
	row.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	var bx := row.box
	bx.add_child(SheetKit.Badge.new(SpriteLib.icon("stat_" + s), col, SheetKit.fs(20)))
	var names := UIKit.vbox(0)
	names.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	names.custom_minimum_size = Vector2(SheetKit.fs(74), 0)
	names.add_child(SheetKit.label(SheetKit.STAT_NAME[s], 10.5, UIKit.CREAM, UIKit.font_bold))
	names.add_child(SheetKit.caps(s, 7.0, col))
	bx.add_child(names)
	var bar := SheetKit.SkewBar.new(SheetKit.fs(7))
	bar.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	bar.max_v = maxf(float(bd.total), _stat_ref(s))
	for src in SheetKit.SOURCES:
		bar.segs.append([float(bd[src]), SheetKit.source_color(src, s)])
	bx.add_child(bar)
	_bars.append(bar)
	var n := SheetKit.num(str(bd.total), 17.0, UIKit.CREAM)
	n.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	n.custom_minimum_size = Vector2(SheetKit.fs(30), 0)
	n.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	bx.add_child(n)
	if gs.points > 0:
		bx.add_child(SheetKit.Plus.new(SheetKit.fs(15)))
	row.focus_entered.connect(func(): _stat_detail(s))
	row.fit()
	return row

func _stat_detail(s: String) -> void:
	var bd: Dictionary = GameState.stat_breakdown(s)
	var legend := []
	for src in SheetKit.SOURCES:
		var v := int(bd[src])
		var txt := ("%d" % v) if src == "base" else ("+%d" % v)
		if src == "food":
			txt += " / %d" % int(Content.food_caps.get(s, 8))
		legend.append(_legend(SheetKit.SOURCE_NAME[src], txt, SheetKit.source_color(src, s)))
	var hint := "No unspent point: you earn one each level."
	if GameState.points > 0:
		hint = ("Tap" if _touch() else "Confirm") + " to add a point here."
	_show("%s  %d" % [String(SheetKit.STAT_NAME[s]).to_upper(), int(bd.total)], SheetKit.STAT_COL[s], _stat_info(s), true, legend, hint)

## Pressing a stat spends a point when there is one; otherwise it only shows the stat (no error buzz on touch).
func _press_stat(s: String) -> void:
	if GameState.points > 0:
		_spend(s)
	else:
		_stat_detail(s)

func _spend(s: String) -> void:
	if GameState.spend_point(s):
		Audio.sfx("level_up", -8.0)
		_anim_body = false
		rebuild()
	else:
		Audio.sfx("deny", -6.0)
		_info("No unspent points. You earn one every level.")

## Card with an on/off switch. Confirm, tap, left or right flips it.
func _toggle(label_text: String, on_text: String, off_text: String, value: bool, on_change: Callable) -> SheetKit.Card:
	var c := SheetKit.Card.new()
	c.text = label_text
	c.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	var sp := Control.new()
	sp.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	sp.mouse_filter = Control.MOUSE_FILTER_IGNORE
	c.box.add_child(sp)
	var state := SheetKit.caps(on_text if value else off_text, 8.0, UIKit.MUSTARD if value else UIKit.DIM)
	state.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	c.box.add_child(state)
	var sw := SheetKit.Switch.new()
	sw.on = value
	c.box.add_child(sw)
	c.fit()
	var flip := func(v: bool):
		sw.on = v
		sw.queue_redraw()
		state.text = (on_text if v else off_text).to_upper()
		state.add_theme_color_override("font_color", UIKit.MUSTARD if v else UIKit.DIM)
		Audio.sfx("ui_move", -8.0, 0.0)
		on_change.call(v)
	c.pressed.connect(func(): flip.call(not sw.on))
	c.gui_input.connect(func(ev: InputEvent):
		if ev.is_action_pressed("ui_left") or ev.is_action_pressed("ui_right"):
			flip.call(not sw.on)
			c.accept_event())
	c.focus_entered.connect(func(): Audio.sfx("ui_move", -10.0, 0.0))
	return c

# ---------------------------------------------------------------- techniques
func _build_techniques() -> void:
	body.add_child(SheetKit.section("Basic moves"))
	var t := InputPrompts
	var run_how := "Hold %s or double-tap left/right" % t.tag("run")
	if _touch() and Settings.touch_layout == "deck":
		run_how = "Slide past the pad's ring, or double-tap left/right"
	var basics := [
		["Punch combo", "%s %s %s" % [t.tag("punch"), t.tag("punch"), t.tag("punch")]],
		["Heavy finisher", "%s %s %s  (or Punch, Punch, Kick)" % [t.tag("punch"), t.tag("punch"), t.tag("kick")]],
		["Kick", t.tag("kick")],
		["Jump / jump kick", "%s then %s or %s" % [t.tag("jump"), t.tag("kick"), t.tag("punch")]],
		["Run", run_how],
		["Running punch / dropkick", "While running: %s / %s" % [t.tag("punch"), t.tag("kick")]],
		["Guard / perfect guard", "Hold %s. Press it just before a hit for a PERFECT guard." % t.tag("guard")],
		["Grab / pick up / throw", "%s near a weapon, crate, or a dizzy or downed foe" % t.tag("interact")],
		["Drop held item", "Hold %s + press %s" % [t.tag("guard"), t.tag("interact")]],
	]
	var moves := UIKit.vbox(0)
	for i in basics.size():
		var r := PanelContainer.new()
		var rs := SheetKit.flat(Color(1, 1, 1, 0.035) if i % 2 == 0 else Color(0, 0, 0, 0), 4.0)
		rs.content_margin_left = 8; rs.content_margin_right = 6; rs.content_margin_top = 2; rs.content_margin_bottom = 3
		r.add_theme_stylebox_override("panel", rs)
		var h := UIKit.hbox(8)
		var nl := SheetKit.label(basics[i][0], 9.5, UIKit.CREAM, UIKit.font_bold)
		nl.custom_minimum_size = Vector2(SheetKit.fs(120), 0)
		h.add_child(nl)
		h.add_child(SheetKit.wrap(basics[i][1], 9.5, UIKit.MUSTARD.lerp(UIKit.CREAM, 0.4)))
		r.add_child(h)
		moves.add_child(r)
	body.add_child(moves)
	body.add_child(UIKit.spacer(3))
	body.add_child(SheetKit.section("Techniques", "%d / %d" % [GameState.skills.size(), Content.skills.size()]))
	var grid := _grid()
	for sid in Content.skills:
		var s: Dictionary = Content.skills[sid]
		var owned := GameState.has_skill(sid)
		var how := PreviewText.technique_how(sid)
		var icon: Texture2D = SpriteLib.icon(s.get("icon", "skill")) if owned else SpriteLib.icon("lock")
		var c := _item_card(s.name if owned else "??? (not learned)", icon, s.name if owned else "Not learned yet", how if owned else "Find the manual in a shop", UIKit.DIM, func():
			if owned and host:
				ManualPreviewMenu.ask(host, sid))
		if not owned:
			c.modulate = Color(1, 1, 1, 0.6)
		c.focus_entered.connect(func():
			if owned:
				_show(String(s.name).to_upper(), UIKit.MUSTARD, "%s  %s\n%s" % [how, s.desc, " ".join(PreviewText.technique(sid))], true, [], ("Tap" if _touch() else "Confirm") + " to watch it.")
			else:
				_show("???", UIKit.DIM, "Find this manual in a shop."))
		grid.add_child(c)
	body.add_child(grid)

# ---------------------------------------------------------------- bag
func _build_bag() -> void:
	var gs := GameState
	body.add_child(SheetKit.section("Takeout bag", "%d / %d" % [gs.bag.size(), Content.bag_size]))
	var grid := _grid()
	for i in Content.bag_size:
		if i < gs.bag.size():
			grid.add_child(_food_card(i))
		else:
			grid.add_child(_empty_slot())
	body.add_child(grid)
	if gs.bag.is_empty():
		body.add_child(_note("Empty. Shops let you take some food to go."))
	body.add_child(UIKit.spacer(3))
	body.add_child(SheetKit.section("Key items", str(gs.key_items.size()) if not gs.key_items.is_empty() else ""))
	if gs.key_items.is_empty():
		body.add_child(_note("None."))
	for k in gs.key_items:
		var it2: Dictionary = Content.item(k)
		var n := int(gs.key_items[k])
		var nm: String = it2.get("name", k) + (" x%d" % n if n > 1 else "")
		var c2 := _item_card(nm, SpriteLib.icon(it2.get("icon", k)), nm, it2.get("desc", ""), UIKit.DIM, func(): pass)
		c2.focus_entered.connect(func(): _show(nm.to_upper(), UIKit.CREAM, it2.get("desc", "")))
		body.add_child(c2)
	body.add_child(UIKit.spacer(3))
	body.add_child(SheetKit.section("Gear", "always active"))
	if gs.gear.is_empty():
		body.add_child(_note("None yet. Some side jobs reward gear."))
	for g in gs.gear:
		var it3: Dictionary = Content.item(g)
		var c3 := _item_card(it3.get("name", g), SpriteLib.icon(it3.get("icon", g)), it3.get("name", g), it3.get("desc", ""), UIKit.DIM, func(): pass)
		c3.box.add_child(SheetKit.chip("ACTIVE", Color(UIKit.CASHC.r, UIKit.CASHC.g, UIKit.CASHC.b, 0.18), UIKit.CASHC, 8.5))
		c3.fit()
		c3.focus_entered.connect(func(): _show(String(it3.get("name", g)).to_upper(), UIKit.XPC, it3.get("desc", "")))
		body.add_child(c3)

func _food_card(i: int) -> Control:
	var id: String = GameState.bag[i]
	var it: Dictionary = Content.item(id)
	var eff := ShopMenu.effect_text(id)
	var c := _item_card("Use %s" % it.get("name", id), SpriteLib.icon(it.get("icon", id)), it.get("name", id), eff, UIKit.CASHC, func(): _use(i))
	var hint := "Works by itself when you're knocked out." if it.get("revive", false) else ("Tap" if _touch() else "Confirm") + " to eat it."
	c.focus_entered.connect(func(): _show(String(it.get("name", id)).to_upper(), UIKit.CASHC, "%s  %s\n%s" % [it.get("desc", ""), eff, PreviewText.food(id).text], true, [], hint))
	return c

func _empty_slot() -> Control:
	var p := PanelContainer.new()
	var s := SheetKit.flat(Color(0, 0, 0, 0), 6.0, Color(1, 1, 1, 0.09), 1)
	s.content_margin_left = 9; s.content_margin_top = 2; s.content_margin_bottom = 2
	p.add_theme_stylebox_override("panel", s)
	p.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	p.custom_minimum_size = Vector2(0, SheetKit.fs(22) + (12.0 if _touch() else 8.0))
	var l := SheetKit.caps("Empty", 8.0, Color(1, 1, 1, 0.22))
	l.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	p.add_child(l)
	return p

func _use(i: int) -> void:
	if i >= GameState.bag.size():
		return
	var id: String = GameState.bag[i]
	var it: Dictionary = Content.item(id)
	if it.get("revive", false):
		_info("Smelling salts work automatically when you're knocked out. Keep them in the bag.")
		Audio.sfx("deny", -6.0)
		return
	if GameState.hp >= GameState.max_hp() and it.get("bonus", {}).is_empty():
		_info("You're already at full HP.")
		Audio.sfx("deny", -6.0)
		return
	GameState.remove_from_bag(i)
	var res := GameState.consume(id)
	Audio.sfx("eat")
	var w = host
	if w and w.get("room") and w.room and w.room.player:
		w.room.player.hp = GameState.hp
	_info("Ate %s: +%d HP." % [it.get("name", id), int(res.heal)])
	_anim_body = false
	rebuild()

# ---------------------------------------------------------------- weapons
func _build_weapons() -> void:
	body.add_child(SheetKit.section("Weapon mastery", "max 5"))
	for fam in Content.weapon_families:
		var f: Dictionary = Content.weapon_families[fam]
		var lv := GameState.mastery_level(fam)
		var c := SheetKit.card(f.name, func(): pass)
		c.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		var nl := SheetKit.label(f.name, 10.0, UIKit.CREAM, UIKit.font_bold)
		nl.custom_minimum_size = Vector2(SheetKit.fs(110), 0)
		nl.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		c.box.add_child(nl)
		c.box.add_child(SheetKit.Pips.new(5, lv, UIKit.MUSTARD, SheetKit.fs(7)))
		var sp := Control.new()
		sp.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		c.box.add_child(sp)
		var lvl := SheetKit.num("LV %d" % lv, 11.0, UIKit.MUSTARD if lv > 0 else UIKit.DIM)
		lvl.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		c.box.add_child(lvl)
		c.fit()
		c.focus_entered.connect(func(): _show(String(f.name).to_upper(), UIKit.MUSTARD, "%s\n%s" % [f.desc, PreviewText.mastery(fam, _held())], true))
		body.add_child(c)
	body.add_child(UIKit.spacer(3))
	body.add_child(SheetKit.section("Mara's workbench", "", UIKit.XPC))
	for line in Content.upgrades:
		var u: Dictionary = Content.upgrades[line]
		var tier := GameState.upgrade_tier(line)
		var c2 := SheetKit.card(u.name, func(): pass)
		c2.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		var nl2 := SheetKit.label(u.name, 10.0, UIKit.CREAM, UIKit.font_bold)
		nl2.custom_minimum_size = Vector2(SheetKit.fs(110), 0)
		nl2.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		c2.box.add_child(nl2)
		c2.box.add_child(SheetKit.Pips.new(u.tiers.size(), tier, UIKit.XPC, SheetKit.fs(7)))
		var sp2 := Control.new()
		sp2.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		c2.box.add_child(sp2)
		var tl := SheetKit.num("TIER %d / %d" % [tier, u.tiers.size()], 11.0, UIKit.XPC if tier > 0 else UIKit.DIM)
		tl.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		c2.box.add_child(tl)
		c2.fit()
		c2.focus_entered.connect(func(): _show(String(u.name).to_upper(), UIKit.XPC, "%s  Mara upgrades these at her workbench in the Quinn Garage.\n%s" % [u.desc, PreviewText.workbench(line)], true))
		body.add_child(c2)
	body.add_child(UIKit.spacer(3))
	body.add_child(SheetKit.section("Weapon guide", str(Content.weapons.size())))
	var grid := _grid()
	for wid in Content.weapons:
		var w: Dictionary = Content.weapons[wid]
		var fam_name: String = Content.weapon_families[w.family].name
		var pw := int(w.get("power", 0)) if w.get("attack", "") != "" else int(w.get("throw_power", 0))
		var uses := int(w.get("durability", 1))
		var c3 := _item_card(w.name, SpriteLib.icon(w.get("icon", "w_" + wid)), w.name, "Power %d  ·  %d uses" % [pw, uses], UIKit.DIM, func(): pass)
		c3.focus_entered.connect(func(): _show(String(w.name).to_upper(), UIKit.MUSTARD, "%s weapon. Power %d, %d uses before it breaks.\n%s" % [fam_name, pw, uses, Content.weapon_families[w.family].get("desc", "")]))
		grid.add_child(c3)
	body.add_child(grid)
