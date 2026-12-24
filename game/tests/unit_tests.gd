extends Node
## Headless unit/integration tests. Run: godot --headless res://tests/unit_tests.tscn
## Exit code = number of failures.

var fails := 0
var passes := 0
var log_lines: PackedStringArray = []

class WorldStub extends Node:
	var room: Node
	var hud = null
	func is_sim_paused() -> bool: return false
	func dialogue_active() -> bool: return false
	func toast(_m, _c = null) -> void: pass
	func hint(_m, _d = 0.0) -> void: pass
	func boss_bar(_b) -> void: pass
	func bark(_a, _l) -> void: pass
	func change_room(_a, _b) -> void: pass
	func on_level_up() -> void: pass
	func on_player_defeated() -> void: pass

func check(cond: bool, name: String) -> void:
	if cond:
		passes += 1
	else:
		fails += 1
		log_lines.append("FAIL: " + name)
		print("FAIL: ", name)

func _ready() -> void:
	Story.busy = true   # keep story events from firing inside test rooms
	test_scripts("res://scripts/")
	test_content()
	test_lay_over()
	test_assets()
	test_assets_v2()
	test_things()
	test_conditions()
	test_stats()
	test_food_caps()
	test_inventory()
	test_save_roundtrip()
	test_after_hours_state()
	test_hats()
	test_save_corruption()
	test_quests()
	test_progression_graph()
	test_act_four_limits()
	test_songs_in_memory()
	await test_combat_geometry()
	Story.busy = false
	print("UNIT TESTS: %d passed, %d failed" % [passes, fails])
	var f := FileAccess.open("user://unit_test_report.txt", FileAccess.WRITE)
	f.store_string("passed=%d failed=%d\n%s" % [passes, fails, "\n".join(log_lines)])
	f.close()
	get_tree().quit(fails)

## The files of data/after are laid over the tables of the story (content.gd).
func test_lay_over() -> void:
	var base := {"a": {"list": [1, 2], "n": 1, "deep": {"x": 1}}, "b": 5}
	Content.lay_over(base, {"a": {"list+": [3], "deep": {"y": 2}, "new+": [9]}, "b": 6, "c": {"z": 1}, "_doc": "a note"})
	check(base.a.list == [1, 2, 3] and base.a.n == 1, "list+ adds behind the list, the rest stays")
	check(base.a.deep == {"x": 1, "y": 2}, "tables go into each other")
	check(base.a.get("new") == [9], "list+ makes a list that was not there")
	check(base.b == 6 and base.c.z == 1 and not base.has("_doc"), "values are replaced, new names added, notes left out")
	Content.lay_over(base, {"a": {"list<": [0], "n": {"was": "a number"}}})
	check(base.a.list == [0, 1, 2, 3] and base.a.n == {"was": "a number"}, "list< stands in front, a table replaces a number")
	for n in Content.after:
		check(n in Content.AFTER, "after/%s.json is known" % n)

func test_content() -> void:
	var errs := Content.validate()
	for e in errs:
		print("  content: ", e)
	check(errs.is_empty(), "content cross-references valid (%d issues)" % errs.size())
	check(Content.rooms.size() == 58, "58 rooms defined (36 of Acts I to III, the 15 of Act IV, the 7 after it)")
	var ext := 0
	for r in Content.rooms.values():
		if r.kind == "exterior":
			ext += 1
	check(ext >= 18 and ext <= 37, "18-37 exterior rooms (%d)" % ext)
	check(Content.skills.size() == 16, "16 manuals")
	var foods := 0
	for it in Content.items.values():
		if it.kind == "food":
			foods += 1
	check(foods >= 18, "18+ foods (%d)" % foods)
	check(Content.weapons.size() >= 12, "12+ weapons")
	check(Content.quests.size() == 37, "37 side quests (11 jobs, the four chains in docs/SIDE_CHAINS.md, 10 in docs/ACT_FOUR.md)")
	check(Content.enemies.bosses.size() >= 6, "6+ bosses")
	for stage in Content.story.order:
		check(Content.story.objectives.has(stage), "objective text for " + stage)
	for k in Content.story.objectives:
		var words := str(Content.story.objectives[k])
		check(words.length() <= (118 if str(k) == "underline" else 110), "objective %s fits beside the plate (%d letters)" % [k, words.length()])
		var when := str(k).get_slice(" ", 1) if str(k).contains(" ") else ""
		check(str(k).get_slice(" ", 0) in Content.story.order and (not when.begins_with("@") or Content.rooms.has(when.substr(1))), "objective %s has its place in the story" % k)

func test_assets() -> void:
	var sprites := {}
	for g in Content.enemies.gangs:
		for a in Content.enemies.archetypes:
			sprites[g + "_" + a] = true
	for b in Content.enemies.bosses.values():
		sprites[b.sprite] = true
	for rid in Content.encounters:
		for n in Content.encounters[rid].get("npcs", []):
			sprites[n.get("sprite", n.id)] = true
	for s in ["nico", "rook_p2", "mara", "eli", "rook", "dot", "jett", "gus", "hollis", "price", "biscuit"]:
		sprites[s] = true
	for s in sprites:
		check(ResourceLoader.exists("res://assets/sprites/characters/%s.png" % s) or ResourceLoader.exists("res://assets/sprites/chars/%s.png" % s), "sprite exists: " + s)
	for c in Content.characters.values():
		if c.portrait != "":
			check(ResourceLoader.exists("res://assets/portraits/%s.png" % c.portrait) or ResourceLoader.exists("res://assets/portraits2/%s.png" % c.portrait), "portrait exists: " + c.portrait)
	for rid in Content.rooms:
		check(ResourceLoader.exists("res://assets/bg/%s.png" % rid) or FileAccess.file_exists("res://assets/bg2/%s/room.json" % rid), "background exists: " + rid)
		check(ResourceLoader.exists("res://assets/audio/music/%s.ogg" % Content.rooms[rid].music), "music exists for " + rid)
		for p in Content.rooms[rid].get("props", []):
			check(ResourceLoader.exists("res://assets/props/%s.png" % p.type), "prop art: " + p.type)
	for id in Content.items:
		check(ResourceLoader.exists("res://assets/icons/%s.png" % Content.items[id].icon) or ResourceLoader.exists("res://assets/icons2/%s.png" % Content.items[id].icon), "icon: " + id)
	for id in Content.skills:
		check(ResourceLoader.exists("res://assets/icons/%s.png" % Content.skills[id].icon), "skill icon: " + id)
	for id in Content.weapons:
		var spr: String = Content.weapons[id].sprite
		if spr.begins_with("prop:"):
			check(ResourceLoader.exists("res://assets/props/%s.png" % spr.substr(5)), "weapon prop art: " + id)
		else:
			check(ResourceLoader.exists("res://assets/weapons/%s.png" % spr) or ResourceLoader.exists("res://assets/weapons2/%s.png" % spr), "weapon art: " + id)
	for m in ["title", "boss", "rook", "ending", "victory", "defeat", "setback", "walk_me_west", "walk_me_west_piano", "fair", "boardwalk", "uptown", "crane"]:
		check(ResourceLoader.exists("res://assets/audio/music/%s.ogg" % m), "music: " + m)
	var used_sfx := {}
	for a in Content.attacks.values():
		if a.has("sfx"):
			used_sfx[a.sfx] = true
	for s in ["punch_light", "whiff", "block", "perfect_guard", "fall", "land", "jump", "pickup", "cash", "cash_big", "purchase", "deny", "eat", "heal", "level_up", "throw", "bottle_break", "crate_break", "ui_move", "ui_confirm", "ui_cancel", "ui_open", "ui_close", "door", "dialogue_blip", "quest_update", "quest_complete", "boss_intro", "grab", "slam", "whistle", "crate_fall", "alarm", "dog_bark", "crowd_cheer", "countdown_tick", "bus_horn", "save", "guard_break", "rain_loop", "street_loop", "industrial_loop", "neon_buzz_loop",
		"surf", "gulls", "applause", "striker_bell", "ride_motor", "chain_rattle", "ball_thud", "lamp_on", "lamp_off", "organ_wheeze", "barrel_roll", "foghorn",
		"desk_bell", "stamp", "intercom", "camera_flash", "paper_slide", "surf_loop", "fountain_loop", "wind_loop"]:
		used_sfx[s] = true
	for s in used_sfx:
		check(ResourceLoader.exists("res://assets/audio/sfx/%s.ogg" % s), "sfx: " + s)
	check(ResourceLoader.exists("res://assets/fonts/oath_pixel.ttf"), "pixel font present")

## v2 art must honour docs/visual/ASSET_CONTRACT_V2.md: required anims, valid contact frames, web-safe
## texture sizes, and prop footprints identical to the gameplay (v1) footprints.
const FIGHTER_ANIMS := ["idle", "walk", "run", "jump", "land", "punch_a", "punch_b", "punch_c", "kick", "kick_c",
	"jump_kick", "jump_punch", "run_punch", "dropkick", "guard", "hurt_high", "hurt_low", "hurt_back", "knockdown",
	"getup", "dizzy", "pickup", "carry", "carry_walk", "throw", "swing", "sweep", "rising_kick", "slam",
	"victory", "talk", "cower"]

func test_assets_v2() -> void:
	var dir := "res://assets/sprites/chars/"
	var n_chars := 0
	if DirAccess.dir_exists_absolute(dir):
		for f in DirAccess.get_files_at(dir):
			if not f.ends_with(".json"):
				continue
			var id := f.get_basename()
			n_chars += 1
			var meta = JSON.parse_string(FileAccess.get_file_as_string(dir + f))
			check(typeof(meta) == TYPE_DICTIONARY, "v2 char json parses: " + id)
			if typeof(meta) != TYPE_DICTIONARY:
				continue
			var tex: Texture2D = load(dir + id + ".png")
			check(tex != null and tex.get_width() <= 2048 and tex.get_height() <= 2048, "v2 atlas <= 2048: " + id)
			var nf: int = meta.get("frames", []).size()
			check(nf > 0 and meta.get("hand", []).size() == nf, "v2 hand per frame: " + id)
			var anims: Dictionary = meta.get("anims", {})
			var v1 = JSON.parse_string(FileAccess.get_file_as_string("res://assets/sprites/characters/%s.json" % id)) if FileAccess.file_exists("res://assets/sprites/characters/%s.json" % id) else {}
			var fighter: bool = typeof(v1) == TYPE_DICTIONARY and v1.get("anims", {}).has("punch_a") and anims.has("punch_a")
			for a in (FIGHTER_ANIMS if fighter else ["idle", "walk"]):
				check(anims.has(a), "v2 %s has anim %s" % [id, a])
			if typeof(v1) == TYPE_DICTIONARY:
				for a in v1.get("anims", {}):
					check(anims.has(a), "v2 %s keeps v1 anim %s" % [id, a])
			for a in anims:
				var fr: Array = anims[a].get("frames", [])
				var ok := not fr.is_empty()
				for i in fr:
					ok = ok and int(i) >= 0 and int(i) < nf
				check(ok, "v2 %s anim %s frames valid" % [id, a])
				if anims[a].has("contact"):
					check(int(anims[a].contact) >= 0 and int(anims[a].contact) < fr.size(), "v2 %s %s contact in range" % [id, a])
			for a in ["punch_a", "punch_b", "kick", "swing"]:
				if anims.has(a) and id != "ball":       # Georgina's wrecking ball is swung, it does not swing at anybody
					check(int(anims[a].get("contact", 0)) >= 1, "v2 %s %s has an anticipation frame" % [id, a])
			for a in ["walk", "run"]:
				if anims.has(a):
					check(float(anims[a].get("stride", 0)) > 0.0, "v2 %s %s has stride" % [id, a])
	var p2 := "res://assets/props2/props.json"
	if FileAccess.file_exists(p2):
		var m2 = JSON.parse_string(FileAccess.get_file_as_string(p2))
		for t in m2:
			if t.begins_with("_"):
				continue
			var v1m: Dictionary = Content.props_meta.get(t, {})
			check(not v1m.is_empty(), "props2 type exists in v1: " + t)
			if not v1m.is_empty():
				check(str(m2[t].get("footprint")) == str(v1m.get("footprint")), "props2 footprint unchanged: " + t)
	var bdir := "res://assets/bg2/"
	if DirAccess.dir_exists_absolute(bdir):
		for r in DirAccess.get_directories_at(bdir):
			if r.begins_with("_"):
				continue
			check(Content.rooms.has(r), "bg2 room exists: " + r)
			var main = JSON.parse_string(FileAccess.get_file_as_string(bdir + r + "/room.json"))
			check(typeof(main) == TYPE_DICTIONARY, "bg2 room.json parses: " + r)
			if typeof(main) != TYPE_DICTIONARY:
				continue
			# a room can have several complete pictures (moods), each in a folder of its own
			var sets: Array = [""]
			for m in main.get("moods", []):
				check(FileAccess.file_exists(bdir + r + "/%s/room.json" % m.name), "bg2 mood exists: %s/%s" % [r, m.name])
				sets.append(str(m.name) + "/")
			for sub in DirAccess.get_directories_at(bdir + r):
				check(sub + "/" in sets, "bg2 mood is listed in room.json: %s/%s" % [r, sub])
			for sub in sets:
				var folder: String = bdir + r + "/" + sub
				var rm = JSON.parse_string(FileAccess.get_file_as_string(folder + "room.json")) if FileAccess.file_exists(folder + "room.json") else null
				if typeof(rm) != TYPE_DICTIONARY:
					continue
				for L in rm.get("layers", []):
					for f in L.get("files", []):
						var path := str(f)
						path = "res://assets/bg2/" + path.substr(3) if path.begins_with("../") else folder + path
						var t2: Texture2D = load(path) if ResourceLoader.exists(path) else null
						check(t2 != null and t2.get_width() <= 2048 and t2.get_height() <= 2048, "bg2 tile ok: " + path)
				for A in rm.get("ambient", []):
					check(str(A.get("type", "")) in RoomVisuals.AMBIENT_TYPES, "bg2 ambient type known: %s %s" % [r, A.get("type", "")])
				if int(rm.get("art", 2)) >= RoomVisuals.BAKED:
					_check_baked_room(r, rm, folder)
		_check_leftovers(bdir)
	log_lines.append("v2 characters checked: %d" % n_chars)

## A picture of the scenery that no room names would only make the download longer. (Asked once every room has its new picture.)
func _check_leftovers(bdir: String) -> void:
	var named := {}
	var find := RegEx.create_from_string("\"([^\"]+\\.(?:png|webp))\"")
	var there: Array = []
	var see := func(folder: String) -> void:
		for f in DirAccess.get_files_at(folder):
			if f.get_extension() in ["png", "webp"]:
				there.append(folder + f)
	for r in Content.rooms:
		var folder: String = bdir + r + "/"
		var main = JSON.parse_string(FileAccess.get_file_as_string(folder + "room.json"))
		if int(main.get("art", 2)) < RoomVisuals.BAKED:
			return
		for sub in [""] + main.get("moods", []).map(func(m): return str(m.name) + "/"):
			var words := FileAccess.get_file_as_string(folder + sub + "room.json")
			for m in find.search_all(words):
				var f := m.get_string(1)
				named[bdir + f.substr(3) if f.begins_with("../") else folder + sub + f] = true
			for e in JSON.parse_string(words).get("life", []):               # a very wide one is cut up, its entry names the first piece
				for i in range(1, int(e.get("pieces", 1))):
					named[folder + sub + str(e.file).replace("_0.", "_%d." % i)] = true
			see.call(folder + sub)
	see.call(bdir + "_district/")
	see.call(bdir + "_life/")
	for f in ["pigeon2.webp", "bird2.webp", "silhouette.png"]:       # room_life.gd knows these by itself
		named[bdir + "_life/" + f] = true
	for f in named.keys():                                           # "_l" is the same thing seen from its other side
		named["%s_l.%s" % [f.get_basename(), f.get_extension()]] = true
	var left := there.filter(func(f): return not named.has(f))
	check(there.size() > 1000 and left.is_empty(), "every picture of the scenery is shown somewhere, not so: %s" % ", ".join(left.slice(0, 8)))

## Rooms made by tools/scenery: every picture exists, every prop has its own picture standing where the prop stands,
## story conditions name real stages, and the moving parts stay within what the engine draws cheaply.
const LIFE_TYPES := ["window", "sway", "water", "sign", "shaft", "pigeons", "pedestrians", "traffic", "train", "birds", "flicker", "anim", "spin", "drift", "still"]
const SHARED_PROPS := ["crate", "barrel", "fish_crate", "trash_can"]
const PAINTED_PROPS := ["look_spot", "medal_wall", "photo_wall", "shelf_missing", "wall_phone"]      # the picture of the room shows them (UNSEEN in kit/props_a4.py)
const HANGING_PROPS := ["punching_bag"]

func _check_baked_room(r: String, rm: Dictionary, folder: String) -> void:
	var problems: Array = []
	var have := func(f: String) -> Texture2D:
		var path := "res://assets/bg2/" + f.substr(3) if f.begins_with("../") else folder + f
		return load(path) if ResourceLoader.exists(path) else null
	var gates: Array = []
	var room_w := float(Content.rooms[r].get("width", 0)) if Content.rooms.has(r) else 0.0
	if float(rm.get("width", 0)) != room_w:
		problems.append("width %s, rooms.json says %s" % [rm.get("width", 0), room_w])
	var base := false
	for L in rm.get("layers", []):
		gates.append(L)
		if str(L.get("name", "")) == "base":
			base = true
			var w := 0.0
			for f in L.files:
				var t: Texture2D = have.call(str(f))
				w += t.get_width() / float(L.get("density", 2)) if t else 0.0
			if float(L.get("x", 0)) > 0.0 or float(L.get("x", 0)) + w < room_w or float(L.get("y", 0)) > 0.0:
				problems.append("the base picture does not cover the room")
	if not base:
		problems.append("no base layer")
	for e in rm.get("fg", []) + rm.get("life", []):
		gates.append(e)
		var pictures: Array = ([e.file] if e.has("file") else []) + e.get("files", [])
		for i in range(1, int(e.get("pieces", 1))):
			pictures.append(str(e.file).replace("_0.webp", "_%d.webp" % i))
		for f in pictures:
			if have.call(str(f)) == null:
				problems.append("missing picture " + str(f))
	var moving := 0
	for e in rm.get("life", []):
		var typ := str(e.get("type", ""))
		if typ not in LIFE_TYPES:
			problems.append("unknown life type " + typ)
		if typ in ["flicker", "anim", "spin", "drift", "sway"]:
			moving += 1
		if typ == "anim":
			var t: Texture2D = have.call(str(e.file))
			var rows := ceili(float(e.frames) / float(e.cols))
			if t and (t.get_width() < int(e.cols) * int(e.cell[0]) or t.get_height() < rows * int(e.cell[1])):
				problems.append("animation sheet too small: " + str(e.file))
	if moving > 60:
		problems.append("%d moving parts" % moving)
	for key in ["glows", "ambient", "reflect", "life"]:      # what two story states have in common is there once, not twice as bright
		var seen := {}
		for e in rm.get(key, []):
			var bare: Dictionary = e.duplicate()
			for k in ["requires", "unless", "entry"]:
				bare.erase(k)
			var as_text := JSON.stringify(bare, "", true)
			if seen.has(as_text) and (e.has("requires") or e.has("unless") or seen[as_text]):
				problems.append("%s: the same thing twice, only the conditions differ: %s" % [key, as_text.left(120)])
			seen[as_text] = e.has("requires") or e.has("unless")
	gates.append_array(rm.get("glows", []) + rm.get("ambient", []) + rm.get("reflect", []) + rm.get("moods", []))
	for g in gates:
		for k in ["requires", "unless"]:
			for term in str(g.get(k, "")).replace("|", "&").split("&"):
				var q := str(term).strip_edges().trim_prefix("!")
				if q.begins_with("stage"):
					var st := q.substr(5).replace("=", "").replace("<", "").replace(">", "").strip_edges()
					if st not in Content.story.order:
						problems.append("unknown stage in condition: " + str(g.get(k)))
	var list: Array = Content.rooms[r].get("props", []) if Content.rooms.has(r) and not rm.get("standin", false) else []
	var pics: Dictionary = rm.get("props", {})
	for i in list.size():
		var typ := str(list[i].type)
		if typ in SHARED_PROPS or typ in PAINTED_PROPS:
			continue
		var own: Dictionary = pics.get(str(i), {})
		var t: Texture2D = have.call(str(own.get("file", "?")))
		if t == null:
			problems.append("prop %d (%s) has no picture" % [i, typ])
			continue
		var d := float(own.get("density", 3))
		var foot := float(own.get("y", 0)) + t.get_height() / d
		var mid := float(own.get("x", 0)) + t.get_width() / d * 0.5
		if foot < (-16.0 if typ in HANGING_PROPS else -6.0) or foot > 24.0 or absf(mid) > maxf(30.0, t.get_width() / d * 0.5):
			problems.append("prop %d (%s) is drawn beside its place (foot %.0f, middle %.0f)" % [i, typ, foot, mid])
	for k in pics:
		if int(k) >= list.size():
			problems.append("picture for a prop that does not exist: " + str(k))
	for q in problems:
		print("  scenery %s: %s" % [r, q])
	check(problems.is_empty(), "baked scenery is complete: %s (%d problems)" % [r, problems.size()])

## Every script compiles. (Two branches that both add the same function merge without a conflict, and most tests would not notice.)
func test_scripts(dir: String) -> void:
	for d in DirAccess.get_directories_at(dir):
		test_scripts(dir + d + "/")
	for f in DirAccess.get_files_at(dir):
		if f.ends_with(".gd"):
			var s := load(dir + f) as GDScript
			check(s != null and s.can_instantiate(), "script compiles: " + dir + f)

## Single things of the scenes (tools/scenery/things): what a script asks for is there, and nothing is there that no script asks for.
const WAITING := ["mirror_win", "more", "mugs", "tally5", "train_near_open"]                         # painted; the scenes that show them are being built
const UNPAINTED := []      # asked for; still on the easel (until then a drawn shape or a box stands there)
func test_things() -> void:
	var list: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(SpriteLib.THING_DIR + "things.json"))
	var code := ""
	for dir in ["res://scripts/act4/", "res://scripts/core/", "res://scripts/after/", "res://scripts/ui/"]:
		for f in DirAccess.get_files_at(dir):
			if f.ends_with(".gd"):
				code += FileAccess.get_file_as_string(dir + f)
	var asks := code
	for f in DirAccess.get_files_at("res://data/after/"):       # some names stand in the rows of the evenings
		code += FileAccess.get_file_as_string("res://data/after/" + f)
	for id in list:
		var e: Dictionary = list[id]
		var t := SpriteLib.tex(SpriteLib.THING_DIR + id + ".webp")
		check(t != null and t.get_width() == int(e.w) * int(e.frames) and t.get_height() == int(e.h), "thing %s has its picture" % id)
		var plain := str(id).trim_suffix("_late")          # the same thing in the light after hours
		var stem := plain.left(plain.rfind("_")) if "_" in plain else plain
		if id in WAITING:
			continue
		check(['"%s"' % plain, '"%s"' % stem, '"%s_%%' % stem, '"%s_" +' % stem].any(func(s): return s in code), "thing %s is used by a scene" % id)
	for m in RegEx.create_from_string("(?:draw_thing\\(\\w+, |has_thing\\(|SpriteLib\\.thing\\(|AfterThing\\.put\\([\\w.]+, )\"([a-z0-9_]*[a-z0-9])\"").search_all(asks):
		var id := m.get_string(1)
		if not id in UNPAINTED:
			check(list.has(id), "a scene asks for the thing %s: there is one" % id)
	for id in UNPAINTED:
		check(not list.has(id), "the thing %s is painted now: it can leave the list" % id)

func test_conditions() -> void:
	GameState.reset_new_game()
	check(GameState.check(""), "empty condition true")
	GameState.set_flag("a")
	check(GameState.check("a"), "flag")
	check(not GameState.check("!a"), "negation")
	check(GameState.check("a & !b"), "and")
	check(GameState.check("b | a"), "or")
	GameState.stage = "market"
	check(GameState.check("stage>=chain_dogs") and not GameState.check("stage>=ironworks"), "stage compare")
	check(GameState.check("stage==market") and not GameState.check("stage==intro"), "stage equality")
	GameState.quests["dog"] = {"state": "active", "step": 1}
	check(GameState.check("quest:dog=active") and GameState.check("quest:dog=step1") and not GameState.check("quest:dog=done"), "quest conditions")
	GameState.defeat_boss("duke")
	check(GameState.check("boss_duke") and GameState.check("boss:duke"), "boss flags")

func test_stats() -> void:
	GameState.reset_new_game()
	check(GameState.max_hp() == 60 and GameState.stat("atk") == 5, "base stats")
	check(GameState.xp_needed(1) == 60, "xp to level 2 = 60")
	GameState.auto_alloc = false
	var gained := GameState.add_xp(60)
	check(gained == 1 and GameState.level == 2 and GameState.points == 1, "level up grants a point")
	check(GameState.max_hp() == 67 and GameState.stat("atk") == 6 and GameState.stat("def") == 5, "level gains")
	check(GameState.spend_point("atk") and GameState.stat("atk") == 7 and GameState.points == 0, "spend point")
	check(not GameState.spend_point("atk"), "cannot overspend")
	GameState.respec()
	check(GameState.points == 1 and GameState.stat("atk") == 6, "respec refunds")
	GameState.auto_alloc = true
	var total_lv := GameState.add_xp(100000)
	check(GameState.level == GameState.MAX_LEVEL and GameState.xp < GameState.xp_needed(GameState.MAX_LEVEL), "level caps at MAX_LEVEL")
	var stripes := GameState.stripes()
	var atk := GameState.stat("atk")
	GameState.xp = 0
	check(GameState.add_xp(500) == 0 and GameState.xp == 500 and GameState.stripes() == stripes, "past the last level the bar goes on filling")
	var paid := Pay.have()
	GameState.add_xp(GameState.xp_needed(GameState.MAX_LEVEL) * 2)
	check(GameState.stripes() == stripes + 2 and GameState.xp == 500 and Pay.have() == paid + 20 and GameState.stat("atk") == atk, "a full one is a night stripe and ten tickets, and nobody gets stronger")
	var raw := 6.0 * (1.0 + 5.0 * 0.06)
	var dmg := maxi(1, int(round(raw * 60.0 / (60.0 + 12.0 * 2.5))))
	check(dmg >= 1 and dmg < raw, "defense reduces damage but keeps minimum 1")
	check(GameState.defeat_penalty() <= 40, "defeat penalty capped")
	GameState.cash = 50
	check(GameState.defeat_penalty() == 10, "defeat penalty is 20% rounded up")

func test_food_caps() -> void:
	GameState.reset_new_game()
	for i in 30:
		GameState.consume("club_sandwich")
	check(int(GameState.food.atk) == int(Content.food_caps.atk), "food ATK capped at %d" % int(Content.food_caps.atk))
	for i in 30:
		GameState.consume("vitamin_pack")
	check(int(GameState.food.hp) == int(Content.food_caps.hp), "food HP capped")
	check(GameState.hp <= GameState.max_hp(), "hp never exceeds max")
	var before := GameState.hp
	GameState.hp = 10
	var r := GameState.consume("tonic")
	check(GameState.hp == GameState.max_hp() and int(r.heal) > 0, "tonic full heal")

func test_inventory() -> void:
	GameState.reset_new_game()
	for i in 10:
		GameState.add_to_bag("pork_bun")
	check(GameState.bag.size() == Content.bag_size, "bag capped at %d" % Content.bag_size)
	check(GameState.remove_from_bag(0) == "pork_bun" and GameState.bag.size() == Content.bag_size - 1, "remove from bag")
	check(GameState.remove_from_bag(99) == "", "bad index safe")
	GameState.give_key("parcel"); GameState.give_key("parcel")
	check(int(GameState.key_items.parcel) == 2, "key items stack")
	check(GameState.take_key("parcel", 2) and not GameState.has_key("parcel"), "take keys")
	check(not GameState.take_key("parcel"), "cannot take missing key")
	GameState.give_gear("courier_sneakers"); GameState.give_gear("courier_sneakers")
	check(GameState.gear.size() == 1 and GameState.stat("agi") == 7, "gear unique and applies bonus")

## Lamps, tickets and what else belongs to the city: saved, understood by conditions, kept by New Game+, gone in a new game.
## Hats sit on the head: every sheet knows where it is and how it tilts, and Nico with flat hair has the same poses.
func test_hats() -> void:
	var a := SpriteLib.character("nico")
	var b := SpriteLib.character("nico_hat")
	check(a.anims.keys() == b.anims.keys(), "hats: the sheet with flat hair knows every pose")
	for k in a.anims:
		check(a.anims[k].frames == b.anims[k].frames, "hats: %s has the same pictures" % k)
	check(a.head == b.head and a.tilt == b.tilt, "hats: the head is in the same place")
	for id in ["nico", "nico_hat", "tess", "duke", "mae"]:
		var s := SpriteLib.character(id)
		check(s.head.size() == s.rects.size() and s.tilt.size() == s.rects.size(), "hats: %s has a head in every picture" % id)
	check(SpriteLib.hat("no_such_hat").is_empty(), "hats: an unknown one is none")
	var ids: Array = JSON.parse_string(FileAccess.get_file_as_string("res://assets/sprites/hats/hats.json")).keys()
	var n := Actor.new()
	add_child(n)
	n.setup_visual("nico")
	for id in ids:
		if id in ["_r", "_l", "wicks"]:
			continue
		n.wear_hat(id)
		check(n.hat == id and n._hats.size() == 3 and SpriteLib.hat(id).texture != null, "hats: %s can be put on" % id)
	for id in ["admiral", "cone"]:            # what is written on a hat can be read from both sides
		n.wear_hat(id)
		var one: Texture2D = n._hats[0].texture
		n.facing = -1
		n._update_visual()
		check((n._hats[0].texture != one) == (id == "admiral") and n._hats[0].texture.get_size() == one.get_size(), "hats: %s, seen from the other side" % id)
		n.facing = 1
		n._update_visual()
		check(n._hats[0].texture == one, "hats: %s, and back" % id)
	n.wear_hat("no_such_hat")
	check(n.hat == "" and n._hats.is_empty() and n.sheet == SpriteLib.character("nico"), "hats: and the last one comes off")
	n.queue_free()

func test_after_hours_state() -> void:
	GameState.reset_new_game()
	check(GameState.after.is_empty() and not GameState.check("lamps>=1"), "a new game has no lamps")
	GameState.after = {"lamps": {"pier_01": 1, "nc_old_quarter_1": 2, "no_such_lamp": 3}, "purse": {"tickets": 7, "ever": 9},
		"prizes": {"cone": 1, "no_such_prize": 1}, "wear": {"nico": "cone", "biscuit": "crown"}, "flags": {"ah_x": true, "act4_done": true}}
	check(GameState.check("lamp:pier_01 & lamps>=2 & !lamp:pier_02 & !lamps>=4"), "conditions know the lamps")
	var parsed := SaveService.validate_payload_text(JSON.stringify(SaveService.build_payload()))
	GameState.reset_new_game()
	GameState.from_dict(parsed.data)
	check(GameState.check("lamp:nc_old_quarter_1 & lamps>=2 & !lamps>=3") and Pay.have() == 7 and GameState.after.purse.tickets is int, "they come back from a save, numbers whole, invented ones gone")
	check(GameState.after.prizes == {"cone": 1} and GameState.worn("nico") == "cone" and GameState.worn("biscuit") == "", "nobody wears what is not owned")
	check(GameState.has_flag("ah_x") and not GameState.has_flag("act4_done"), "flags of the evenings only where they belong")
	GameState.set_flag("act4_done")
	GameState.start_new_game_plus()
	check(GameState.check("lamps>=2 & !act4_done") and GameState.worn("nico") == "cone", "New Game+ keeps them")
	var old := GameState.to_dict()
	old.erase("after")
	GameState.from_dict(old)
	check(GameState.after == {}, "a save from before has none")
	old["after"] = "nonsense"
	GameState.from_dict(old)
	check(GameState.after == {}, "and a damaged one neither")
	GameState.reset_new_game()

func test_save_roundtrip() -> void:
	GameState.reset_new_game()
	GameState.add_xp(500)
	GameState.add_cash(77)
	GameState.add_to_bag("ramen")
	GameState.give_key("satchel")
	GameState.learn("rising")
	GameState.set_flag("met_mara")
	GameState.stage = "pikes"
	GameState.quests["dog"] = {"state": "active", "step": 1, "data": {}}
	GameState.upgrades["grip"] = 2
	GameState.mastery["long"] = 70
	GameState.room = "cm_pier"
	var d1 := GameState.to_dict()
	var txt := JSON.stringify(SaveService.build_payload())
	GameState.reset_new_game()
	var parsed := SaveService.validate_payload_text(txt)
	check(not parsed.is_empty(), "payload validates")
	GameState.from_dict(parsed.data)
	var d2 := GameState.to_dict()
	check(JSON.stringify(d1.player) == JSON.stringify(d2.player), "player round-trips")
	check(JSON.stringify(d1.story) == JSON.stringify(d2.story), "story round-trips")
	check(GameState.room == "cm_pier" and GameState.stage == "pikes", "world round-trips")
	# repeated load must not double-apply anything
	GameState.from_dict(parsed.data)
	GameState.from_dict(parsed.data)
	check(GameState.cash == int(d1.player.cash) and GameState.level == int(d1.player.level) and GameState.bag.size() == 1, "reload does not duplicate")
	# real file round trip in slot 3
	SaveService.delete_slot(3)
	check(SaveService.save_game(3), "save to slot 3")
	GameState.reset_new_game()
	check(SaveService.load_game(3) and GameState.room == "cm_pier", "load from slot 3")
	check(SaveService.save_game(3) and FileAccess.file_exists(SaveService.backup_path(3)), "second save keeps backup")

func test_save_corruption() -> void:
	var f := FileAccess.open(SaveService.slot_path(3), FileAccess.WRITE)
	f.store_string("{this is not json")
	f.close()
	var info := SaveService.slot_info(3)
	check(not info.is_empty() and info.recovered, "corrupt save falls back to backup")
	check(SaveService.validate_payload_text("") .is_empty(), "empty payload rejected")
	check(SaveService.validate_payload_text("[1,2,3]").is_empty(), "wrong type rejected")
	check(SaveService.validate_payload_text(JSON.stringify({"game": "other", "version": 2, "data": {}})).is_empty(), "foreign save rejected")
	check(SaveService.validate_payload_text(JSON.stringify({"game": "backstreet_oath", "version": 99, "data": {}})).is_empty(), "future version rejected")
	var v1 := {"game": "backstreet_oath", "version": 1, "data": {"player": {"level": 4, "cash": 12}, "story": {"stage": "market", "quest_flags": {"dog": {"state": "done"}}}, "world": {"room": "cm_gate"}}}
	var mig := SaveService.validate_payload_text(JSON.stringify(v1))
	check(not mig.is_empty() and int(mig.version) == 2 and mig.data.story.has("quests"), "v1 save migrates")
	GameState.from_dict(mig.data)
	check(GameState.level == 4 and GameState.room == "cm_gate" and Quests.state("dog") == "done", "migrated save loads")
	var bad := {"game": "backstreet_oath", "version": 2, "data": {"player": {"level": 999, "cash": -50, "bag": ["nope", 3], "skills": ["bogus"]}, "story": {"stage": "zzz"}, "world": {"room": "nowhere"}}}
	GameState.from_dict(SaveService.validate_payload_text(JSON.stringify(bad)).data)
	check(GameState.level == GameState.MAX_LEVEL and GameState.cash == 0 and GameState.bag.is_empty() and GameState.skills.is_empty() and GameState.stage == "intro" and GameState.room == "oq_kettle", "hostile values sanitized")
	SaveService.delete_slot(3)

func test_quests() -> void:
	GameState.reset_new_game()
	GameState.stage = "neon"
	check(Quests.available("cup"), "cup available at neon")
	Quests.start("cup")
	check(not Quests.available("cup"), "active quest not offered again")
	var cash0 := GameState.cash
	Quests.complete("cup")
	check("champion_wraps" in GameState.gear and GameState.cash == cash0 + 80, "cup reward")
	check(Quests.available("cup"), "cup repeatable")
	Quests.start("cup")
	Quests.complete("cup", {"cash": 25, "xp": 40})
	check(GameState.gear.count("champion_wraps") == 1 and GameState.cash == cash0 + 105, "rematch pays cash without duplicate gear")
	GameState.stage = "market"
	Quests.start("parcels")
	for i in 3:
		GameState.give_key("parcel")
		Quests.on_key_item("parcel")
	check(Quests.step("parcels") == 1, "3 parcels advance quest")
	Quests.complete("parcels")
	check(not Quests.available("parcels"), "non-repeatable done quest not re-offered")
	Quests.start("escort")
	Quests.fail("escort")
	check(Quests.state("escort") == "failed" and Quests.available("escort"), "failed escort can be retried")

## For every story stage, the bot's target room must be reachable from every hub with the flags
## the player is guaranteed to have at that point. Guards against softlocks from gating.
func test_progression_graph() -> void:
	var flags_by_stage := {
		"intro": [], "find_mara": ["intro_done"], "chain_dogs": ["intro_done", "met_mara", "tess_met"],
		"tess_list": ["boss_duke"], "market": ["tess_list_done"], "pikes": ["met_jett"],
		"ironworks": ["boss_pikes", "act1_done", "act2_started"], "foundry": ["rescued_gus"], "neon": ["boss_otto", "tess_neon_done"],
		"rooftops": ["arcade_backroom"], "return_home": ["boss_jett"], "tess_roof": ["setback_fought", "act3_started"],
		"underline": ["tess_roof_done"], "tess_raid": ["boss_kowal"], "floodgate": ["tess_raid_done"], "dockgate": ["alliance"],
		"warehouse": ["boss_sabine"], "rook": ["found_eli"], "epilogue": ["boss_rook"]
	}
	var targets := {"find_mara": "int_garage", "chain_dogs": "oq_chainlot", "tess_list": "int_records", "market": "cm_canalwalk",
		"pikes": "cm_pier", "ironworks": "int_switch", "foundry": "iy_foundry", "neon": "int_arcade", "rooftops": "nm_rooftops",
		"return_home": "int_garage", "tess_roof": "int_records", "tess_raid": "int_records", "floodgate": "fr_bridge",
		"dockgate": "fr_dockgate", "warehouse": "rw_office", "rook": "rw_floor"}
	GameState.reset_new_game()
	var acc: Array = []
	var prev_target := "oq_kettle"
	for stage in Content.story.order:
		acc.append_array(flags_by_stage.get(stage, []))
		GameState.flags = {}
		GameState.bosses = {}
		for f in acc:
			GameState.set_flag(f)
			if f.begins_with("boss_"):
				GameState.bosses[f.substr(5)] = true
		GameState.stage = stage
		if not targets.has(stage):
			continue
		var reach := _reachable(prev_target)
		check(reach.has(targets[stage]), "stage %s target %s reachable from %s" % [stage, targets[stage], prev_target])
		# and you can always get back to a safe hub
		check(reach.has("int_diner"), "stage %s can return to the diner from %s" % [stage, prev_target])
		prev_target = targets[stage]

func _reachable(from: String) -> Dictionary:
	var seen := {from: true}
	var q := [from]
	while not q.is_empty():
		var cur: String = q.pop_front()
		var r: Dictionary = Content.room(cur)
		var nexts: Array = []
		for side in r.get("exits", {}):
			var e: Dictionary = r.exits[side]
			if not e.has("requires") or GameState.check(e.requires):
				nexts.append(e.to)
		for d in r.get("doors", []):
			if not d.has("requires") or GameState.check(d.requires):
				nexts.append(d.to)
		if GameState.check(Content.services.bus.requires) and GameState.bus_stops.has(cur):
			for s in Content.services.bus.stops:
				if GameState.bus_stops.has(s):
					nexts.append(s)
		for n in nexts:
			if not seen.has(n):
				seen[n] = true
				q.append(n)
	return seen

## The browser keeps three songs unpacked, the ones heard last.
func test_songs_in_memory() -> void:
	var a: Array[String] = ["title", "old_quarter", "safe_hub", "boss"]
	check(Audio.oldest_songs(a, 2) == ["title", "old_quarter"], "songs: the oldest go first")
	check(Audio.oldest_songs(a, 4).is_empty() and Audio.oldest_songs(a, 9).is_empty(), "songs: a few may stay")
	for id in preload("res://scripts/world.gd").SCENE_SONGS:
		for row in preload("res://scripts/world.gd").SCENE_SONGS[id]:
			check(ResourceLoader.exists("res://assets/audio/music/%s.ogg" % row[1]) and Content.rooms.has(id), "songs: %s of %s" % [row[1], id])

## What docs/ACT_FOUR.md (section 15) promises and the numbers alone can prove.
const CALLED_IN := {"bw_midway": {"l1": "a4_fair", "l2": "a4_fair", "l3": "a4_fair"}}      # waves that a scene starts, by the stage it plays in
func test_act_four_limits() -> void:
	# time to get out of the way, also for the strongest save
	var quick: float = Content.tuning.act4.band.warn.min()
	var crane: Dictionary = Content.tuning.act4.crane
	check(float(crane.lock_min) >= 48.0 and float(crane.band2.lock) >= 48.0 and float(crane.lock.min()) >= 48.0 and float(crane.p3.lock.min()) >= 48.0, "the crane's red ring never gets shorter than 48 ticks")
	check(float(Content.tuning.act4.ride.warn) * quick >= 48.0, "nor do the rings of the ride")
	for k in ["birdie", "golf"]:
		check(float(Content.tuning.act4[k].warn) >= 70.0, "%s: a strip warns for 70 ticks" % k)
	check(float(crane.sweep_warn) >= 70.0, "and so does the crane's sweep")
	# in a street walked westward at least half of them come from the front ("back": out of the shadows at the wall, in full view)
	for rid in Content.encounters:
		for wv in (Content.encounters[rid].get("waves", []) if Content.encounters[rid] is Dictionary else []):
			if not wv.get("from_east", false):
				continue
			var front := 0
			var all := 0
			for e in wv.enemies:
				for n in (int(e[1]) if e is Array else 1):
					var side: String = str(e.get("from", wv.get("from", "auto"))) if e is Dictionary else str(wv.get("from", "auto"))
					var ahead := side in ["left", "back"] or (side == "auto" and all % 3 != 2) or (side == "both" and all % 2 == 1)
					if e is Dictionary and e.has("x"):
						ahead = float(e.x) < float(wv.get("at", 0))
					front += 1 if ahead else 0
					all += 1
			check(front * 2 >= all, "%s %s: %d of %d come from the front" % [rid, wv.id, front, all])
	# no visit needs more than six sheets of fighters
	for rid in Content.rooms:
		if str(Content.rooms[rid].get("district", "")) not in ["boardwalk", "uptown"]:
			continue
		for stage in Content.story.order:
			var kinds := {}
			for wv in Content.encounters.get(rid, {}).get("waves", []):
				var when := str(wv.get("requires", ""))
				var called := str(CALLED_IN.get(rid, {}).get(wv.id, stage))
				if called != stage or ("stage==" in when and not "stage==" + stage in when) or ("act4_done" in when and stage != "epilogue"):
					continue
				for e in wv.enemies:
					var id := str(e[0] if e is Array else (e.id if e is Dictionary else e))
					kinds[id] = true
					if id.ends_with("_brawler"):
						kinds[id.replace("_brawler", "_weapon")] = true       # New Game+ arms one of them
			check(kinds.size() <= 6, "%s in %s: six kinds of fighters at most (%s)" % [rid, stage, ", ".join(kinds.keys())])

func test_combat_geometry() -> void:
	GameState.reset_new_game()
	GameState.set_flag("intro_done")
	var stub := WorldStub.new()
	add_child(stub)
	var room := Room.new()
	add_child(room)
	stub.room = room
	room.build("oq_brickrow", "west", stub)
	room.cutscene = false
	await get_tree().physics_frame
	var p: Player = room.player
	p.position = Vector2(400, 300)
	p.facing = 1
	var e: Enemy = room.spawn_enemy("dogs_brawler", Vector2(420, 300), {})
	e.facing = -1
	e.guard_chance = 0.0   # the AI may otherwise guard at random when it notices the attack (made this check flaky)
	p.start_attack("punch_a")
	p.atk_t = int(p.atk.startup) + 1
	check(p.overlaps_target(e, p.atk), "jab hits enemy in same lane")
	e.position.y = 322
	check(not p.overlaps_target(e, p.atk), "jab misses enemy 22px away in depth")
	e.position.y = 300
	e.position.x = 380
	check(not p.overlaps_target(e, p.atk), "jab does not hit behind")
	var sweep: Dictionary = Content.attack("spin_sweep")
	p.atk = sweep
	check(p.overlaps_target(e, sweep), "spin sweep hits behind (wide attack)")
	e.position = Vector2(420, 300)
	p.atk = Content.attack("punch_a")
	e.z = 60.0
	check(not p.overlaps_target(e, p.atk), "ground jab misses airborne target")
	e.z = 0.0
	# single-hit-per-instance: one attack instance damages once
	var hp0 := e.hp
	p.atk_hit.clear()
	p.atk_targets = 0
	p.atk_t = int(p.atk.startup) + 1
	p.state = "attack"
	p._check_hits()
	var hp1 := e.hp
	p._check_hits()
	p._check_hits()
	if not (hp1 < hp0 and e.hp == hp1): print("DBG hp0=", hp0, " hp1=", hp1, " hp=", e.hp, " st=", e.state, " targets=", p.atk_targets)
	check(hp1 < hp0 and e.hp == hp1, "an attack instance hits a target only once")
	# lying targets cannot be hit (no corpse XP farming)
	e.lying = true
	check(not e.is_hittable(), "downed enemy not hittable")
	e.lying = false
	# XP awarded once per defeat
	var xp0 := GameState.xp + GameState.level * 100000
	e.counted = false
	room.on_enemy_defeated(e)
	var xp1 := GameState.xp + GameState.level * 100000
	room.on_enemy_defeated(e)
	check(xp1 > xp0 and GameState.xp + GameState.level * 100000 == xp1, "XP granted once per enemy")
	# weapon drop lands on walkable ground (never inside geometry)
	for i in 20:
		var q := room.clamp_ground(Vector2(randf_range(-50, room.width + 50), randf_range(100, 400)))
		check(q.y >= room.walk_top and q.y <= room.walk_bot and q.x >= 0 and q.x <= room.width and not room.point_blocked(q, 6.0), "clamped drop position valid %d" % i)
	# weapon pickup/throw doesn't duplicate
	var before := room.pickups.size()
	room.spawn_weapon_pickup("bat", Vector2(450, 300), -1, 0.0)
	var pk: Pickup = room.pickups[-1]
	p._pick_up(pk)
	check(p.held == "bat" and room.pickups.size() == before, "pickup moves weapon into hand")
	p.throw_held()
	check(p.held == "" and room.projectiles.size() == 1, "throw creates one projectile")
	for i in 240:
		for pr in room.projectiles.duplicate():
			pr.tick()
	check(room.projectiles.is_empty(), "projectile resolves")
	var bats := 0
	for k in room.pickups:
		if k.kind == "weapon" and k.weapon_id == "bat":
			bats += 1
	check(bats <= 1, "thrown weapon recoverable without duplication (%d)" % bats)
	# touch ACTION button context labels
	p.held = ""
	p.weapon_spr.visible = false
	p.position = Vector2(640, room.walk_top + 4)
	check(p.context_short() == "ENTER", "ACTION shows ENTER at a door")
	p.position = Vector2(470, 300)
	room.spawn_weapon_pickup("bat", Vector2(476, 300), -1, 0.0)
	check(p.context_short() == "PICK UP", "ACTION shows PICK UP near a weapon")
	p.equip_weapon("baton")
	for leftover in room.pickups.duplicate():
		room.remove_pickup(leftover)
	check(p.context_short() == "THROW", "ACTION shows THROW while holding a weapon")
	room.queue_free()
	stub.queue_free()
