class_name ConfirmMenu
extends Menu
## Yes/No confirmation. Defaults focus to "No" for destructive actions.

signal answered(yes: bool)
var question := "Are you sure?"
var yes_text := "Yes"
var no_text := "No"
var default_no := true

func build() -> void:
	var c := make_frame("", Vector2(300, 0))
	var q := SheetKit.wrap(question, 11.0, UIKit.CREAM)
	q.custom_minimum_size = Vector2(276, 0)
	c.add_child(q)
	c.add_child(UIKit.spacer(2))
	var row := UIKit.hbox(6)
	var n := SheetKit.button(no_text, func(): _answer(false), 130)
	var y := SheetKit.button(yes_text, func(): _answer(true), 130, UIKit.DANGER if default_no else UIKit.MUSTARD)
	n.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	y.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	row.add_child(n)
	row.add_child(y)
	c.add_child(row)
	first_focus = n if default_no else y

func _answer(v: bool) -> void:
	answered.emit(v)
	close()

func close() -> void:
	if not is_queued_for_deletion():
		super.close()

static func ask(host_node: Node, q: String, destructive: bool = true) -> bool:
	var m := ConfirmMenu.new()
	m.over_parent = true
	m.question = q
	m.default_no = destructive
	var result := [false]
	m.answered.connect(func(v): result[0] = v)
	host_node.push_menu(m)
	await m.closed
	return result[0]
