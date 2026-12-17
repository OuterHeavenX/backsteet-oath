class_name ShopMenu
extends Menu
## Food / manual / workbench shops. Exact prices and effects shown before buying;
## a short lockout prevents accidental double purchases.
##
## Every price on screen and every charge comes from GameState.price_for(shop_id, list price), so the two can
## never differ; while the shop's discount applies the list price is shown beside it. Focusing a row shows
## what the purchase would change right now (Preview / PreviewText: the game's own numbers, never charged).

var shop_id := ""
var shop: Dictionary = {}
var info: Label
var preview: Label
var cash_chip: PanelContainer
var hp_chip: PanelContainer
var lock_until := 0
var rows: VBoxContainer
var _effects: Dictionary = {}      # item id -> the row's effect label (refreshed after a meal)
var _focused := ""                 # item id of the focused food row

static func effect_text(id: String) -> String:
	var it: Dictionary = Content.item(id)
	var parts: Array = []
	var heal := int(it.get("heal", 0))
	if heal >= 999:
		parts.append("Full HP")
	elif heal > 0:
		parts.append("+%d HP" % heal)
	for s in it.get("bonus", {}):
		var room_left: int = int(Content.food_caps.get(s, 8)) - int(GameState.food.get(s, 0))
		var tag := "" if room_left > 0 else " (maxed)"
		parts.append("%s +%d permanent%s" % [s.to_upper(), int(it.bonus[s]), tag])
	if it.get("revive", false):
		parts.append("Auto-revive once")
	return ", ".join(parts)

## What this shop charges for something with the given list price.
func price_of(base: int) -> int:
	return GameState.price_for(shop_id, base)

func build() -> void:
	shop = Content.shops.get(shop_id, {})
	_effects.clear()
	var keeper := Content.character_name(shop.get("keeper", ""))
	rows = make_sheet(shop.get("name", "Shop"), 0.38)
	cash_chip = SheetKit.chip("", Color(UIKit.CASHC.r, UIKit.CASHC.g, UIKit.CASHC.b, 0.16), UIKit.CASHC, 10.0)
	head_extra.add_child(cash_chip)
	hp_chip = SheetKit.chip("", Color(0.9, 0.26, 0.28, 0.2), Color(1.0, 0.55, 0.55), 10.0)
	head_extra.add_child(hp_chip)
	info = side.body
	preview = side.strong
	var greet := UIKit.vbox(1)
	greet.add_child(SheetKit.caps(keeper, 8.0, UIKit.MUSTARD))
	greet.add_child(SheetKit.wrap("\"%s\"" % shop.get("greet", ""), 10.0, UIKit.CREAM))
	rows.add_child(SheetKit.panel_box(greet))
	var note := PreviewText.discount_note(shop_id)
	if note != "":
		rows.add_child(SheetKit.panel_box(SheetKit.wrap(note, 9.5, UIKit.CASHC), Color(UIKit.CASHC.r, UIKit.CASHC.g, UIKit.CASHC.b, 0.08)))
	var buttons: Array = []
	match shop.get("kind", "food"):
		"food":
			rows.add_child(SheetKit.section("Menu"))
			for id in shop.get("stock", []):
				if GameState.check(str(shop.get("stock_if", {}).get(id, ""))):
					buttons.append(_food_row(id))
		"skills":
			rows.add_child(SheetKit.section("Fighting manuals"))
			for entry in shop.get("stock", []):
				var sid: String = entry[0]
				var req: String = entry[1]
				buttons.append(_skill_row(sid, req))
			if shop_id == "rec":
				rows.add_child(SheetKit.section("Coaching"))
				buttons.append(_respec_row())
		"upgrades":
			rows.add_child(SheetKit.section("Workbench"))
			for line in shop.get("stock", []):
				buttons.append(_upgrade_row(line))
	rows.add_child(UIKit.spacer(2))
	var leave := SheetKit.action("Leave", close, "Back to the street")
	leave.focus_entered.connect(_default_detail)
	rows.add_child(leave)
	buttons.append(leave)
	_refresh_cash()
	_default_detail()
	first_focus = buttons[0] if not buttons.is_empty() else leave
	if not InputPrompts.device_changed.is_connected(_on_device_changed):
		InputPrompts.device_changed.connect(_on_device_changed)

func _default_detail() -> void:
	var t := {"food": "Exact prices and what each dish does. Some dishes add a small permanent boost, up to each stat's cap.",
		"skills": "Looking at a manual is free: you see the move and what it does before you pay.",
		"upgrades": "Each tier makes a whole weapon family hit harder or last longer."}
	_show(t.get(shop.get("kind", "food"), ""), "", false, str(shop.get("name", "Shop")).to_upper())

## Technique inputs are written for the device in use: redraw them when it changes.
func _on_device_changed(_kind: String) -> void:
	if shop.get("kind", "") == "skills" and is_top() and is_inside_tree():
		rebuild()

func _show(desc: String, what_changes: String, warn: bool = false, title: String = "") -> void:
	side.show_item(title if title != "" else side.title.text, UIKit.MUSTARD, desc, what_changes)
	side.set_strong(what_changes, warn)

## A message after an action (bought, not enough cash...). Shown in the detail card.
func _msg(text: String) -> void:
	info.text = text
	info.visible = text != ""

func _refresh_cash() -> void:
	(cash_chip.get_child(0) as Label).text = "$%d" % GameState.cash
	(hp_chip.get_child(0) as Label).text = "HP %d/%d" % [GameState.hp, GameState.max_hp()]

func _locked() -> bool:
	if Time.get_ticks_msec() < lock_until:
		return true
	lock_until = Time.get_ticks_msec() + 350
	return false

# ---------------------------------------------------------------- food
func _food_row(id: String) -> Button:
	var it: Dictionary = Content.item(id)
	var price := PreviewText.price(shop_id, int(it.get("price", 0)))
	var b := SheetKit.item("%s  %s" % [it.get("name", id), price], func(): _buy_food(id), str(it.get("name", id)), effect_text(id), UIKit.DIM,
		SpriteLib.icon(it.get("icon", id)), _price_chip(price))
	b.focus_entered.connect(func(): _focus_food(id))
	_effects[id] = b.get_meta("sub_label")
	rows.add_child(b)
	return b

## Price on the right of a row: green while affordable, dim when it is out of reach.
func _price_chip(price_text: String, base: int = -1) -> Control:
	var amount := GameState.price_for(shop_id, base) if base >= 0 else int(price_text.get_slice("$", 1).to_int())
	var ok := GameState.cash >= amount
	return SheetKit.chip(price_text, Color(UIKit.CASHC.r, UIKit.CASHC.g, UIKit.CASHC.b, 0.16 if ok else 0.06), UIKit.CASHC if ok else UIKit.DIM, 10.0)

func _tag_chip(text: String, col: Color) -> Control:
	return SheetKit.chip(text, Color(col.r, col.g, col.b, 0.16), col, 9.0)

func _focus_food(id: String) -> void:
	_focused = id
	var it: Dictionary = Content.item(id)
	var p := PreviewText.food(id)
	_show("%s  %s%s" % [it.get("desc", ""), effect_text(id), "  (can take out)" if it.get("takeout", false) else ""], p.text, p.no_effect, str(it.get("name", id)).to_upper())

## After a meal the caps and the HP have moved: bring the row labels and the focused preview up to date.
func _refresh_food() -> void:
	for id in _effects:
		_effects[id].text = effect_text(id)
	if _focused != "":
		var p := PreviewText.food(_focused)
		side.set_strong(p.text, p.no_effect)

func _buy_food(id: String) -> void:
	if _locked():
		return
	var it: Dictionary = Content.item(id)
	var price := price_of(int(it.get("price", 0)))
	if GameState.cash < price:
		Audio.sfx("deny")
		_msg("Not enough cash. You need $%d." % price)
		return
	var choice := 0
	if it.get("takeout", false):
		var opts := ["Eat it now", "Take it to go (bag %d/%d)" % [GameState.bag.size(), Content.bag_size], "Never mind"]
		var m := _ChoiceMenu.new()
		m.question = "%s for $%d?" % [it.get("name", id), price]
		m.options = opts
		host.push_menu(m)
		await m.closed
		choice = m.result
		if choice == 2 or choice < 0:
			return
		if choice == 1 and GameState.bag_full():
			Audio.sfx("deny")
			_msg("Your bag is full.")
			return
	if it.get("revive", false):
		choice = 1
		if GameState.bag_full():
			Audio.sfx("deny")
			_msg("Your bag is full.")
			return
	if choice == 0 and Preview.food(id).no_effect:
		# The preview says eating this now changes nothing at all: do not take money for it.
		Audio.sfx("deny")
		_msg("%s would do nothing for you right now, so nothing was charged." % it.get("name", id))
		return
	if GameState.cash < price or not GameState.spend(price):
		Audio.sfx("deny")
		return
	Audio.sfx("purchase")
	if choice == 1:
		GameState.add_to_bag(id)
		_msg("Packed %s to go." % it.get("name", id))
	else:
		var res := GameState.consume(id)
		Audio.sfx("eat" if it.kind == "food" else "heal", -2.0)
		var msg := "Ate %s. +%d HP." % [it.get("name", id), int(res.heal)]
		for s in res.bonus:
			msg += " %s +%d!" % [s.to_upper(), int(res.bonus[s])]
		if not res.capped.is_empty():
			msg += " (Some stats are at their food cap.)"
		_msg(msg)
	_sync_player()
	_refresh_cash()
	_refresh_food()
	SaveService.save_game()

func _sync_player() -> void:
	var w = host
	if w and w.get("room") and w.room and w.room.player:
		w.room.player.refresh_stats()
		w.room.player.hp = GameState.hp

# ---------------------------------------------------------------- manuals
func _skill_row(sid: String, req: String) -> Button:
	var s: Dictionary = Content.skill(sid)
	var owned := GameState.has_skill(sid)
	var available := req == "" or GameState.check(req)
	var need_lv := _level_needed(req) if not available else 0
	var label_t := "%s  %s" % [s.name, PreviewText.price(shop_id, int(s.price))]
	var right := _price_chip(PreviewText.price(shop_id, int(s.price)), int(s.price))
	if _free_lesson(sid):
		label_t = "%s  (free: Benny's lesson)" % s.name
		right = _tag_chip("FREE LESSON", UIKit.MUSTARD)
	if owned:
		label_t = "%s  (learned)" % s.name
		right = _tag_chip("LEARNED", UIKit.XPC)
	elif need_lv > 0:
		label_t = "%s  (needs level %d)" % [s.name, need_lv]
		right = _tag_chip("LV %d" % need_lv, UIKit.DIM)
	elif not available:
		label_t = "???  (come back later)"
		right = _tag_chip("LATER", UIKit.DIM)
	var named := available or owned or need_lv > 0
	var b := SheetKit.item(label_t, func(): _buy_skill(sid, req), str(s.name) if named else "???",
		(PreviewText.technique_how(sid) if available or owned else "Taught from level %d" % need_lv) if named else "Not on the shelf yet", UIKit.DIM,
		SpriteLib.icon(s.get("icon", "skill")) if available or owned else SpriteLib.icon("lock"), right)
	b.focus_entered.connect(func():
		if need_lv > 0 and not owned:
			_show("%s  This manual is for fighters of level %d and up (Nico is level %d)." % [s.desc, need_lv, GameState.level], "Win fights and finish jobs to level up, then come back.", false, str(s.name).to_upper())
		elif available or owned:
			_show("%s  How: %s" % [s.desc, PreviewText.technique_how(sid)], "%s  Confirm to watch the move%s." % [
				" ".join(PreviewText.technique(sid)), "" if owned else " before you decide (looking is free)"], false, str(s.name).to_upper())
		else:
			_show("This manual isn't on the shelf yet. Keep following the story.", "", false, "???"))
	rows.add_child(b)
	return b

## Shoulder Charge is Benny's free first lesson while that offer stands.
func _free_lesson(sid: String) -> bool:
	return sid == "shoulder" and shop_id == "rec" and not GameState.has_skill(sid) and Story._benny_lesson_due()

## Pressing a manual opens its preview (the move, its input on this device, what it does). The preview is
## free; the charge below happens only if the player presses Buy there.
func _buy_skill(sid: String, req: String) -> void:
	if _locked():
		return
	if not GameState.has_skill(sid) and req != "" and not GameState.check(req):
		Audio.sfx("deny")
		if _level_needed(req) > 0:
			_msg("Too advanced for now. Come back at level %d (Nico is level %d)." % [_level_needed(req), GameState.level])
		return
	var s: Dictionary = Content.skill(sid)
	if _free_lesson(sid):
		# never sell what Benny is still offering to teach for nothing
		Audio.sfx("deny")
		_show("Benny teaches this one for free. Close the shop, talk to him again and take the lesson.", "")
		return
	var yes: bool = await ManualPreviewMenu.ask(host, sid, shop_id)
	var price := price_of(int(s.price))
	if not yes or GameState.has_skill(sid) or GameState.cash < price or not GameState.spend(price):
		return
	GameState.learn(sid)
	# the tips director reminds the player of a new move at the start of later fights until it is used once
	var tutor = host.get("tutor") if host else null
	if tutor:
		tutor.arm_skill(sid)
	Audio.sfx("purchase")
	Audio.sfx("quest_complete", -4.0)
	SaveService.save_game()
	rebuild()
	await get_tree().process_frame
	_msg("Learned %s! %s" % [s.name, PreviewText.technique_how(sid)])

func _respec_row() -> Button:
	var r: Dictionary = Content.services.get("respec", {})
	var avail := GameState.check(r.get("requires", ""))
	var price := PreviewText.price(shop_id, int(r.price))
	var b := SheetKit.item(("Refund stat points  %s" % price) if avail else "Refund stat points  (later)", _respec, "Refund stat points",
		"Spend them again your way" if avail else "Later in the story", UIKit.DIM, null, _price_chip(price, int(r.price)) if avail else _tag_chip("LATER", UIKit.DIM))
	b.focus_entered.connect(func(): _show("Benny resets the stat points you've spent so you can redistribute them. Food and level gains are kept.", "", false, "REFUND POINTS"))
	b.disabled = not avail
	rows.add_child(b)
	return b

func _respec() -> void:
	if _locked():
		return
	var price := price_of(int(Content.services.respec.price))
	var spent := 0
	for s in GameState.alloc:
		spent += int(GameState.alloc[s])
	if spent == 0:
		_msg("You haven't spent any points yet.")
		return
	if GameState.cash < price:
		Audio.sfx("deny")
		_msg("Not enough cash.")
		return
	var yes: bool = await ConfirmMenu.ask(host, "Refund %d stat points for $%d? Auto-spend will be turned off." % [spent, price], false)
	if yes and GameState.cash >= price and GameState.spend(price):
		GameState.respec()
		GameState.auto_alloc = false
		Audio.sfx("purchase")
		_sync_player()
		_refresh_cash()
		_msg("Points refunded. Spend them in Status.")

# ---------------------------------------------------------------- workbench
func _upgrade_row(line: String) -> Button:
	var u: Dictionary = Content.upgrades[line]
	var tier := GameState.upgrade_tier(line)
	var tiers: Array = u.tiers
	var text := "%s  (maxed)" % u.name
	var next: Dictionary = {}
	var avail := false
	var right := HBoxContainer.new()
	right.add_theme_constant_override("separation", 6)
	right.mouse_filter = Control.MOUSE_FILTER_IGNORE
	right.add_child(SheetKit.Pips.new(tiers.size(), tier, UIKit.MUSTARD, SheetKit.fs(7)))
	var sub := "All %d tiers done" % tiers.size()
	if tier < tiers.size():
		next = tiers[tier]
		avail = GameState.check(next.get("requires", ""))
		var price := PreviewText.price(shop_id, int(next.price))
		var need_lv := _level_needed(str(next.get("requires", "")))
		text = ("%s  Tier %d  %s" % [u.name, tier + 1, price]) if avail else ("%s  Tier %d  (%s)" % [u.name, tier + 1, ("needs level %d" % need_lv) if need_lv > 0 else "later"])
		sub = "Next: tier %d of %d" % [tier + 1, tiers.size()]
		right.add_child(_price_chip(price, int(next.price)) if avail else _tag_chip(("LV %d" % need_lv) if need_lv > 0 else "LATER", UIKit.DIM))
	else:
		right.add_child(_tag_chip("MAXED", UIKit.MUSTARD))
	var b := SheetKit.item(text, func(): _buy_upgrade(line), str(u.name), sub, UIKit.DIM, null, right)
	b.disabled = tier >= tiers.size()
	b.focus_entered.connect(func():
		var t: String = u.desc
		if not next.is_empty() and not avail:
			var lv := _level_needed(str(next.get("requires", "")))
			t += ("  Tier %d takes a stronger arm: come back at level %d." % [tier + 1, lv]) if lv > 0 else "  Mara needs better parts for the next tier. Keep going."
		_show(t, PreviewText.workbench(line), false, str(u.name).to_upper()))
	rows.add_child(b)
	return b

## The level a requirement asks for ("level>=18" -> 18), or 0 when it is a story condition.
static func _level_needed(req: String) -> int:
	for part in req.split("&"):
		var t := part.strip_edges()
		if t.begins_with("level>="):
			return int(t.substr(7))
	return 0

func _buy_upgrade(line: String) -> void:
	if _locked():
		return
	var u: Dictionary = Content.upgrades[line]
	var tier := GameState.upgrade_tier(line)
	if tier >= u.tiers.size():
		return
	var next: Dictionary = u.tiers[tier]
	if not GameState.check(next.get("requires", "")):
		Audio.sfx("deny")
		var lv := _level_needed(str(next.get("requires", "")))
		_msg(("Mara: \"This tier takes a stronger arm than yours. Come back at level %d.\"" % lv) if lv > 0 else "Mara: \"I need parts I don't have yet. Ask me again later.\"")
		return
	var price := price_of(int(next.price))
	if GameState.cash < price:
		Audio.sfx("deny")
		_msg("Not enough cash. You need $%d." % price)
		return
	var yes: bool = await ConfirmMenu.ask(host, "Upgrade %s to tier %d for $%d?" % [u.name, tier + 1, price], false)
	if yes and GameState.upgrade_tier(line) == tier and GameState.cash >= price and GameState.spend(price):
		Preview.upgrade(line)
		Audio.sfx("purchase")
		Audio.sfx("weapon_hit_metal", -6.0)
		SaveService.save_game()
		rebuild()

## Simple multiple-choice popup.
class _ChoiceMenu extends Menu:
	var question := ""
	var options: Array = []
	var result := -1
	func build() -> void:
		var c := make_frame("", Vector2(280, 0))
		c.add_child(SheetKit.wrap(question, 11.0, UIKit.CREAM))
		c.add_child(UIKit.spacer(2))
		for i in options.size():
			var b := SheetKit.button(options[i], func(): result = i; close(), 260, UIKit.MUSTARD if i == 0 else Color(0, 0, 0, 0))
			c.add_child(b)
			if i == 0:
				first_focus = b
