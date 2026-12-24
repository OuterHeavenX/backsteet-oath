class_name MapMenu
extends Menu
## District map with current location. In bus mode, lists unlocked stops for fast travel.

var bus_mode := false
var says: Label                      # the line above the stops
const DISTRICTS := ["old_quarter", "canal_market", "ironworks", "neon_mile", "underline", "floodgate", "warehouse", "uptown", "boardwalk"]
const DEFAULT_POS := {"old_quarter": [98, 111], "canal_market": [165, 152], "ironworks": [235, 98], "neon_mile": [306, 133], "underline": [332, 206], "floodgate": [369, 171], "warehouse": [428, 207], "uptown": [378, 67], "boardwalk": [39, 132]}

func build() -> void:
	var cur_d: String = Content.room(GameState.room).get("district", "old_quarter")
	var c := make_frame("BUS STOP" if bus_mode else "BELLWETHER", Vector2(500, 0))
	head_extra.add_child(SheetKit.chip("%s  ·  %s" % [Content.room(GameState.room).get("name", ""), Content.district_name(cur_d)],
		Color(UIKit.DANGER.r, UIKit.DANGER.g, UIKit.DANGER.b, 0.18), Color(1.0, 0.62, 0.62), 9.5))
	if not bus_mode:
		c.add_child(_map_frame(Vector2(480, 200), cur_d))
		var key := UIKit.hbox(12)
		key.add_child(_key_item(UIKit.DANGER, "You are here"))
		key.add_child(_key_item(UIKit.MUSTARD, "Visited"))
		key.add_child(_key_item(Color(0.45, 0.4, 0.42), "Not yet"))
		c.add_child(key)
		if GameState.has_flag("lamp_list") and After.job == null:
			key.add_child(SheetKit.spacer_h())
			var lamps := SheetKit.button("By night: %d of 100 lamps" % After.lamps.count(), After.lamps.open_map, 180.0, UIKit.MUSTARD)
			lamps.pad.y = 11.0                    # as high as a thumb on a phone
			lamps.fit()
			key.add_child(lamps)
			first_focus = lamps
		var board: Dictionary = After.parts.calls.pause_card() if After.job == null and After.parts.has("calls") else {}
		if not board.is_empty():                 # her show: three calls wait on the board
			var b := SheetKit.button("%s: %s" % [board.text, board.sub], board["do"], 0.0, UIKit.CREAM)
			b.disabled = bool(board.get("off", false))
			c.add_child(b)
		return
	var bus: Dictionary = Content.services.bus
	var row := UIKit.hbox(10)
	c.add_child(row)
	row.add_child(_map_frame(Vector2(260, 170), cur_d))
	var col := UIKit.vbox(5)
	col.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	col.custom_minimum_size = Vector2(220, 0)
	row.add_child(col)
	says = SheetKit.wrap("River Line bus. Stops unlock when you visit them.", 9.5, UIKit.DIM)
	col.add_child(says)
	var stops: Array = bus.stops.keys().filter(func(s): return s != GameState.room and GameState.check(str(bus.get("stops_if", {}).get(s, ""))))
	var list := col
	if stops.size() > 4:                    # more than fit beside the map: the list scrolls, "Stay here" stays put
		var sc := SheetKit.Scroll.new()
		sc.custom_minimum_size = Vector2(220, 128)
		col.add_child(sc)
		list = sc.body
	var first: Control = null
	for stop in stops:
		var unlocked := GameState.bus_stops.has(stop)
		var right: Control = SheetKit.chip("$%d" % host.bus_fare() if host.bus_fare() > 0 else "PASS", Color(UIKit.CASHC.r, UIKit.CASHC.g, UIKit.CASHC.b, 0.16), UIKit.CASHC, 10.0) if unlocked else SheetKit.chip("LOCKED", Color(1, 1, 1, 0.06), UIKit.DIM, 9.0)
		var b := SheetKit.item(("Ride to %s" % bus.stops[stop]) if unlocked else "??? (not visited)", func(): _ride(stop),
			str(bus.stops[stop]) if unlocked else "???", "Ride there now" if unlocked else "Not visited yet", UIKit.DIM, null, right)
		b.disabled = not unlocked
		list.add_child(b)
		if first == null and unlocked:
			first = b
	var cancel := SheetKit.action("Stay here", close)
	col.add_child(cancel)
	first_focus = first if first else cancel

## The district map in a rounded frame, scaled to fit `box`, with a dot per district.
func _map_frame(box: Vector2, cur_d: String) -> Control:
	var frame := PanelContainer.new()
	var fs := SheetKit.flat(Color(0.03, 0.02, 0.05, 0.9), 8.0, SheetKit.LINE, 1)
	fs.content_margin_left = 3; fs.content_margin_right = 3; fs.content_margin_top = 3; fs.content_margin_bottom = 3
	frame.add_theme_stylebox_override("panel", fs)
	frame.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	frame.size_flags_vertical = Control.SIZE_SHRINK_BEGIN
	var map_tex := SpriteLib.ui("map")
	var holder := Control.new()
	holder.clip_contents = true
	var scale_f := box.x / 480.0
	if map_tex:
		scale_f = minf(box.x / map_tex.get_width(), box.y / map_tex.get_height())
	holder.custom_minimum_size = box if map_tex == null else map_tex.get_size() * scale_f
	frame.add_child(holder)
	if map_tex:
		var tr := TextureRect.new()
		tr.texture = map_tex
		tr.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
		tr.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
		tr.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
		holder.add_child(tr)
	else:
		var bg := ColorRect.new()
		bg.color = Color(0.85, 0.78, 0.6)
		bg.size = box
		holder.add_child(bg)
		var river := ColorRect.new()
		river.color = Color(0.35, 0.55, 0.75)
		river.position = Vector2(0, box.y * 0.85)
		river.size = Vector2(box.x, box.y * 0.09)
		holder.add_child(river)
	var big := box.x >= 400.0
	for d in DISTRICTS:
		var p: Array = Content.map_meta.get(d, DEFAULT_POS[d])
		var pos := Vector2(float(p[0]), float(p[1])) * scale_f
		var known := _district_known(d)
		var dot := _Dot.new()
		dot.col = UIKit.DANGER if d == cur_d else (UIKit.MUSTARD if known else Color(0.45, 0.4, 0.42))
		dot.here = d == cur_d
		dot.position = pos - Vector2(6, 6)
		dot.size = Vector2(12, 12)
		holder.add_child(dot)
		if big:
			var l := SheetKit.label(Content.district_name(d) if known else "???", 9.0 if Settings.large_text else 10.0, UIKit.INK if map_tex == null else Color.WHITE)
			l.add_theme_color_override("font_outline_color", UIKit.INK)
			l.add_theme_constant_override("outline_size", 3 if map_tex else 0)
			l.visible = d != "underline" or map_tex == null   # the v2 map art has the Underline label baked in
			holder.add_child(l)
			_under(l, pos, holder.custom_minimum_size.x)
			l.ready.connect(_under.bind(l, pos, holder.custom_minimum_size.x))      # (only then it knows its letters)
	return frame

## A name under its dot, and inside the picture: the west end and the east end lie close to the frame.
static func _under(l: Label, pos: Vector2, wide: float) -> void:
	l.size = Vector2.ZERO
	l.position = Vector2(clampf(pos.x - l.size.x * 0.5, 5.0, maxf(5.0, wide - l.size.x - 5.0)), pos.y + 5.0)

func _key_item(col: Color, text: String) -> HBoxContainer:
	var h := UIKit.hbox(5)
	var d := _Dot.new()
	d.col = col
	d.custom_minimum_size = Vector2(10, 10)
	d.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	h.add_child(d)
	h.add_child(SheetKit.label(text, 9.0, UIKit.DIM))
	return h

## A round map marker; the "you are here" one has a soft pulsing ring.
class _Dot extends Control:
	var col := UIKit.MUSTARD
	var here := false
	var t := 0.0

	func _init() -> void:
		mouse_filter = Control.MOUSE_FILTER_IGNORE

	func _process(delta: float) -> void:
		if here:
			t += delta
			queue_redraw()

	func _draw() -> void:
		var c := size * 0.5
		var r := minf(size.x, size.y) * 0.32
		if here:
			var k := fmod(t, 1.2) / 1.2
			draw_circle(c, r + 2.0 + k * 5.0, Color(col.r, col.g, col.b, 0.5 * (1.0 - k)), false, 1.5, true)
		draw_circle(c, r + 1.0, UIKit.INK, true, -1.0, true)
		draw_circle(c, r, col, true, -1.0, true)

func _district_known(d: String) -> bool:
	for rid in GameState.visited:
		if Content.room(rid).get("district", "") == d:
			return true
	return false

const POOR := "Not enough cash for the fare."

func _ride(stop: String) -> void:
	var price: int = host.bus_fare()
	if not GameState.spend(price):
		Audio.sfx("deny")
		says.text = POOR                     # (what is said on the street lies behind this sheet)
		says.add_theme_color_override("font_color", UIKit.MUSTARD)
		return
	Audio.sfx("bus_horn")
	var w = host
	w.close_all_menus()
	w.ride(stop, "x:%d" % stop_x(stop), price)

static func stop_x(stop: String) -> int:
	for p in Content.room(stop).get("props", []):
		if p.type == "bus_stop":
			return int(p.x) + 30
	return 80
