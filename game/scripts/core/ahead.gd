class_name Ahead
extends RefCounted
## Loads pictures and sounds before they are needed. The browser version runs in one thread: what is loaded, unpacked or decoded in the
## middle of a fight stops everything, a figure sheet for a third of a second on a tablet. So whatever a call, a bout or a stop is going
## to show and play is fetched while the screen is black:
##   Ahead.turn_to(["sfx:surf", "fx:splash", "thing:trunk_b", "foe:rats_weapon", "who:townb", "hat:party", "weapon:tire", "pickup:bill"])
## holds these and lets go of what the piece before this one held; turn_to([]) ends it. "foe:" is a fighter with everything he may have in
## his hands. What a script names lies under its own name in data/after/ahead.json (tools/content/after_ahead.py writes it), see of().
## FIGHT is what every fight in the city needs, and stays for good. HOT=1 before a suite of after_* names whatever comes too late.
const FILE := "res://data/after/ahead.json"

## What every fight in the city needs: the arcs of his blows, sparks, dust, the money, and what is heard with them.
const FIGHT := ["fx:arc_punch", "sfx:whiff", "sfx:punch_light", "fx:hit_light", "sfx:punch_heavy", "fx:hit_heavy", "fx:arc_kick", "sfx:kick_light",
	"fx:hit_kick", "sfx:kick_heavy", "fx:arc_heavy", "fx:block", "sfx:block", "fx:dust_fall", "sfx:fall", "fx:ko_burst", "sfx:tell_heavy",
	"pickup:bill", "pickup:coin", "sfx:cash", "sfx:coin", "fx:dust_step", "fx:dust_slide", "fx:dust_land", "fx:dust_jump", "sfx:land", "sfx:jump",
	"sfx:guard_break", "fx:perfect_block", "sfx:perfect_guard", "sfx:slam", "fx:shockwave", "sfx:throw", "sfx:grab", "fx:spark_streak",
	"fx:arc_swing", "fx:arc_sweep", "fx:arc_rising", "sfx:weapon_swing", "sfx:weapon_hit_blunt", "sfx:weapon_hit_metal", "fx:hit_metal",
	"fx:chip_wood", "fx:hit_wood", "sfx:crate_break", "sfx:pickup", "pickup:heal_bun", "sfx:eat", "sfx:heal", "fx:stars_dizzy", "sfx:tell_unblock",
	"sfx:tell_break", "sfx:cloth", "sfx:level_up", "fx:levelup_burst",
	"sfx:bottle_break", "fx:shard_glass", "fx:hit_glass", "sfx:metal_clang", "fx:bit_metal", "sfx:wood_knock", "fx:hit_stone", "fx:chunk_stone",
	"sfx:weapon_hit_chain", "fx:hit_soft"]

static var _common: Array = FIGHT.duplicate()      # what is still to come of it
static var _held: Dictionary = {}                  # entry -> what was loaded for it

static func turn_to(list: Array) -> void:
	var all: Array = []
	for e in list:
		if str(e).begins_with("foe:"):
			all.append_array(foe(str(e).substr(4)))
		else:
			all.append(str(e))
	for e in _held.keys():
		if not e in all:
			if str(e).begins_with("sfx:"):
				Audio.pack_sfx(str(e).substr(4))
			_held.erase(e)
	for e in all:
		if not _held.has(e) and not e in FIGHT:
			_held[e] = one(e)
	if not all.is_empty():
		fight()

## The rest of FIGHT, now: behind the curtain.
static func fight() -> void:
	while a_little():
		pass

## One thing of FIGHT, a few thousandths of a second. True = there is more to come.
static func a_little() -> bool:
	if not _common.is_empty():
		one(str(_common.pop_front()))
	return not _common.is_empty()

## In the browser more sounds have arrived (packs.gd): what was missing is asked for again.
static func start_over() -> void:
	_common = FIGHT.duplicate()

static func one(e: String) -> Variant:
	var id := e.get_slice(":", 1)
	match e.get_slice(":", 0):
		"sfx": Audio.prepare_sfx(id)
		"fx": return SpriteLib.fx2(id).get("texture")
		"thing": return SpriteLib.thing(id).get("tex")
		"who": return SpriteLib.character(id).get("texture")
		"hat": return SpriteLib.hat(id).get("texture")
		"weapon": return SpriteLib.weapon_info(id).get("texture")
		"pickup": return SpriteLib.pickup(id).get("texture")
		"icon": return SpriteLib.icon(id)
		"prop": return SpriteLib.prop(id)
		"face": return SpriteLib.portrait_info(id).get("texture")
	return null

## A fighter of enemies.json: his figure, and what he carries or throws.
static func foe(id: String) -> Array:
	var b: Dictionary = Content.enemies.bosses.get(id, {})
	if not b.is_empty():
		return ["who:" + str(b.get("sprite", id))] + (["weapon:" + str(b.weapon)] if b.has("weapon") else [])
	var gang: Dictionary = Content.enemies.gangs.get(id.get_slice("_", 0), {})
	var kind: Dictionary = Content.enemies.archetypes.get(id.get_slice("_", 1), {})
	var res: Array = ["who:" + id]
	if kind.get("weapon", false):
		res.append_array(gang.get("weapons", []).map(func(w): return "weapon:" + str(w)))
	if kind.get("ranged", false):
		res.append("weapon:" + str(gang.get("throw", "bottle")))
	return res

## The list of a script ("stop_tide"), or of an object with those of the scripts it extends.
static func of(what: Variant) -> Array:
	var all: Variant = SpriteLib._read_json(FILE)
	if not all is Dictionary:
		return []
	if what is String:
		return all.get(what, [])
	var res: Array = []
	var s: Script = what.get_script()
	while s != null:
		res.append_array(all.get(s.resource_path.get_file().get_basename(), []))
		s = s.get_base_script()
	return res
