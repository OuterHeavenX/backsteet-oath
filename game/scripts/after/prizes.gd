extends AfterPart
## What the tickets of the fair buy, and what sits on whose head: thirteen hats, seven records for the streets, seven useful things
## (docs/AFTER_HOURS.md, Prizes). Seventeen more hats are won: they belong to lieutenants, guests and one inspector. The table is
## "prizes" in data/after/lamps.json; what he owns lies in GameState.after.prizes, what he wears in GameState.after.wear.
##
##   GameState.has_prize("thermos")       ask from anywhere
##   After.prizes.give("walrus")          he has won or bought it
##   After.prizes.wear("nico", "cone")    "" = takes it off; "biscuit" once he owns the elastic string

func own() -> Dictionary:
	return Content.after.get("lamps", {})

func table() -> Dictionary:
	return own().get("prizes", {})

func prize(id: String) -> Dictionary:
	return table().get(id, {})

func owned() -> Dictionary:
	return book("prizes")

## The prizes of one page of the counter, in the order of the table.
func of_tab(tab: String) -> Array:
	return table().keys().filter(func(id): return str(table()[id].get("tab", "")) == tab and _exists(id))

## A record whose piece lies in a file that has not been loaded yet is not on offer, nor another turn of the brass key when he has none, or
## enough of them for every lamp it fits.
func _exists(id: String) -> bool:
	if again(id):
		return After.lamps._brass().has("left") and After.lamps.turns_left() < After.lamps.dark_for_key()
	var track := str(prize(id).get("track", ""))
	return track == "" or Audio.has_music(track)

## Bought once more every time, and never owned.
func again(id: String) -> bool:
	return bool(prize(id).get("again", false))

func give(id: String) -> void:
	if not table().has(id):
		push_warning("no such prize: " + id)
		return
	owned()[id] = 1
	_off_the_tree(id, world.room if world != null else null)
	GameState.inventory_changed.emit()

func buy(id: String) -> bool:
	if GameState.has_prize(id) or not prize(id).has("cost") or not _exists(id) or not Pay.spend_tickets(int(prize(id).cost)):
		return false
	if again(id):
		After.lamps.more_turns()
	else:
		give(id)
	return true

# ---------------------------------------------------------------- the thermos
## A wave of a call, a bout, a stop is over: whoever owns the thermos takes a sip. True if it did him good. The jobs call it.
func sip(room: Node) -> bool:
	var p = room.player if room != null and is_instance_valid(room) else null
	if not GameState.has_prize("thermos") or p == null or GameState.hp >= GameState.max_hp() or GameState.hp <= 0:
		return false
	GameState.heal(roundi(GameState.max_hp() * float(own().get("sip", 0.15))))
	p.hp = GameState.hp
	Audio.sfx("drink", -8.0)
	room.float_text(p.position + Vector2(0, -66), short("prize sip"), UIKit.MUSTARD)
	return true

# ---------------------------------------------------------------- on heads and in the street
## A hat that is his no longer hangs on the tree on the Midway: its picture there asks for the flag prize_<id>.
func _off_the_tree(id: String, room: Node) -> void:
	if not has("prize_" + id):
		flag("prize_" + id)
	if room != null and is_instance_valid(room) and room.vis != null:
		room.vis.show_state("hat_" + id, false, true)

## Biscuit comes into a street after Nico: he gets his hat then.
func enter(room: Node) -> void:
	for id in owned():
		_off_the_tree(id, room)
	if not room.cutscene:
		room.dress_player()
	_tree_told(room)

const FIRST_TICKETS := 8                 # what the cheapest hat costs

## He has tickets for the first time, and nobody has said yet what they are for. Once; and once in the third act, when there is no fair yet.
func _tree_told(room: Node) -> void:
	var early: bool = not has("act4_done")
	var told := "ah_tickets_told" if early else "ah_tree_told"
	if has(told) or has("ah_prizes") or has("ah_tree_told") or After.job != null or Pay.have() < (2 if early else FIRST_TICKETS):
		return                           # (in a story told again he knows the tree)
	if not early and not GameState.check("gate:prizes & lamp_list"):
		return
	if await wait(room, 2.5) and After.job == null and not room.cutscene and not Story.busy and not world.dialogue_active() and not has(told) and not has("ah_prizes"):
		if early:
			flag("ah_tickets_told")
		else:
			flag("ah_tree_told")
		world.toast(short("tickets early" if early else "prize tree", Pay.have()), UIKit.MUSTARD)

func wear(who: String, id: String) -> void:
	if id != "" and not GameState.has_prize(id):
		return
	var w := book("wear")
	w[who] = id
	if id != "":              # there is one of each: who gets it takes it from the other
		for other in w.keys():
			if other != who and w[other] == id:
				w[other] = ""
	if world != null and world.room != null and is_instance_valid(world.room) and world.room.player != null:
		world.room.hats_on = true
		world.room.dress_player()
		world.room.hats_on = false
	GameState.inventory_changed.emit()

## The piece this street plays: the record he has chosen, as long as nobody else wants music here. On the evenings of Act IV on which the
## town keeps quiet it keeps its own.
func song(room: Dictionary, plain: String) -> String:
	var id := GameState.worn("song")
	if id == "" or After.job != null or GameState.quiet_streets() or room.get("kind", "") == "interior" or room.has("after"):
		return plain
	var track := str(prize(id).get("track", ""))
	return track if track != "" and Audio.has_music(track) else plain

# ---------------------------------------------------------------- the hat tree on the Midway, the reel machine in the record shop
func use_prizes(room: Node, _prop: Node) -> void:
	if not has("ah_prizes"):
		flag("ah_prizes")
		if not await say(room, "prize_first"):
			return
	var all := of_tab("hats").filter(func(id): return prize(id).has("cost")) + of_tab("records") + of_tab("useful").filter(func(id): return not again(id))
	if all.all(func(id): return GameState.has_prize(id)) and not has("ah_prizes_all"):
		flag("ah_prizes_all")
		if not await say(room, "prize_all"):
			return
	world.push_menu(PrizeMenu.new())

func use_reels(room: Node, _prop: Node) -> void:
	if not of_tab("records").any(func(id): return GameState.has_prize(id)):
		await say(room, "prize_no_records")
		return
	var m := PrizeMenu.new()
	m.tab = "records"
	m.only = true
	world.push_menu(m)
