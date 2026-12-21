class_name ManualPreviewMenu
extends Menu
## A look at a technique before paying for it (or a refresher on one already learned): a small Nico doing
## the move, how to do it on the device in use, what it is for, and what it does against a named fighter.
## Looking is free and changes nothing; the shop charges only if the player presses Buy here.

var skill_id := ""
var shop_id := ""            # the shop selling it; "" = just looking (learned techniques, Status menu)
var wants_to_buy := false
var _how: Label

func build() -> void:
	var s: Dictionary = Content.skill(skill_id)
	var c := make_frame(str(s.get("name", skill_id)), Vector2(480, 0))
	var h := UIKit.hbox(12)
	c.add_child(h)
	var stage := PanelContainer.new()
	var ss := SheetKit.flat(Color(0.03, 0.02, 0.05, 0.9), 8.0, SheetKit.LINE, 1)
	ss.content_margin_left = 4; ss.content_margin_right = 4; ss.content_margin_top = 4; ss.content_margin_bottom = 4
	stage.add_theme_stylebox_override("panel", ss)
	stage.size_flags_vertical = Control.SIZE_SHRINK_BEGIN
	var demo := MoveDemo.new()
	demo.skill_id = skill_id
	demo.custom_minimum_size = Vector2(128, 104)
	stage.add_child(demo)
	h.add_child(stage)
	var v := UIKit.vbox(5)
	v.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	h.add_child(v)
	var how_box := UIKit.vbox(1)
	how_box.add_child(SheetKit.caps("How", 7.5, UIKit.DIM))
	_how = SheetKit.wrap("", 10.5, UIKit.MUSTARD)
	_how.add_theme_font_override("font", UIKit.font_bold)
	_how.custom_minimum_size = Vector2(290, 0)
	how_box.add_child(_how)
	v.add_child(SheetKit.panel_box(how_box, Color(UIKit.MUSTARD.r, UIKit.MUSTARD.g, UIKit.MUSTARD.b, 0.07)))
	_refresh_how()
	v.add_child(SheetKit.wrap(str(s.get("desc", "")), 10.0, UIKit.CREAM))
	for line in PreviewText.technique(skill_id):
		v.add_child(SheetKit.wrap(line, 9.5, UIKit.DIM))
	var buying := shop_id != "" and not GameState.has_skill(skill_id)
	var foot := UIKit.hbox(8)
	if buying:
		var price := GameState.price_for(shop_id, int(s.get("price", 0)))
		var short := price - GameState.cash
		var info := UIKit.vbox(0)
		info.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		info.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		info.add_child(SheetKit.label("Price %s. You have $%d." % [PreviewText.price(shop_id, int(s.get("price", 0))), GameState.cash],
			10.0, UIKit.CASHC if short <= 0 else UIKit.DIM))
		info.add_child(SheetKit.caps("Looking is free", 7.5, UIKit.DIM))
		foot.add_child(info)
		var no := SheetKit.button("Not now", close, 110)
		var buy := SheetKit.button(("Buy for $%d" % price) if short <= 0 else ("Not enough cash ($%d short)" % short), _buy, 150, UIKit.MUSTARD if short <= 0 else Color(0, 0, 0, 0))
		buy.disabled = false
		foot.add_child(no)
		foot.add_child(buy)
		first_focus = buy if short <= 0 else no
	else:
		var sp := SheetKit.spacer_h()
		foot.add_child(sp)
		if GameState.has_skill(skill_id):
			var lc := SheetKit.chip("LEARNED", Color(UIKit.XPC.r, UIKit.XPC.g, UIKit.XPC.b, 0.16), UIKit.XPC, 9.0)
			foot.add_child(lc)
		var ok := SheetKit.button("Close", close, 120)
		foot.add_child(ok)
		first_focus = ok
	c.add_child(foot)
	if not InputPrompts.device_changed.is_connected(_on_device_changed):
		InputPrompts.device_changed.connect(_on_device_changed)

func _refresh_how() -> void:
	_how.text = PreviewText.technique_how(skill_id)

func _on_device_changed(_kind: String) -> void:
	if is_instance_valid(_how):
		_refresh_how()

func _buy() -> void:
	if GameState.cash < GameState.price_for(shop_id, int(Content.skill(skill_id).get("price", 0))):
		Audio.sfx("deny")
		return
	wants_to_buy = true
	close()

## Shows the preview and returns true if the player pressed Buy. Nothing is charged here.
static func ask(host_node: Node, sid: String, shop: String = "") -> bool:
	var m := ManualPreviewMenu.new()
	m.over_parent = true
	m.skill_id = sid
	m.shop_id = shop
	host_node.push_menu(m)
	await m.closed
	return m.wants_to_buy
