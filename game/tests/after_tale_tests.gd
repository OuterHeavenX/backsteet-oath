extends "res://tests/after_base.gd"
## The whole story of the evenings in one piece, from the telephone in the shop to the photograph on the wall, played from a real save of
## a finished game of 1.8.0. Nothing sets the marks of a scene by hand: calls and evenings are won by what they say when they are over,
## stations by what the line says, letters by what it finds. What comes is written down in its order (`came`: the names of the
## conversations), so that a scene that comes twice, too early, never, or on top of another one is seen. LOG=1 tells the whole tale.

const PARTS := ["first", "hurried", "tunnel", "signed", "late", "note", "again", "tent", "pictures"]

var came: Array = []             # the conversations in the order in which they were heard
var _who := {}                   # the text of a box -> the conversation it is from
var _loud := false
var hurry := false                # SKIP at the first box of everything

func s() -> Node:
	return After.parts.story

func o() -> Node:
	return After.parts.opening

func B() -> Dictionary:
	return s().book()

func say(t: String) -> void:
	if _loud:
		print("NOTE ", t)

func from_save(file: String) -> void:
	_loud = OS.get_environment("LOG") != ""
	var d: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://tests/fixtures/saves_1_8_0/save_%s.json" % file))
	if w and is_instance_valid(w):
		w.queue_free()
		await frames(2)
	GameState.reset_new_game()
	GameState.from_dict(d.data)
	Story.busy = false
	came.clear()
	await _world()
	_listen()

func _listen() -> void:
	if _who.is_empty():
		for id in JSON.parse_string(FileAccess.get_file_as_string("res://data/after/story.json")).lines:
			for l in Content.lines(id):
				_who[str(l[2]).left(24)] = _who.get(str(l[2]).left(24), []) + [id]
	w.dialogue.line_shown.connect(func(_n):
		var ids: Array = _who.get(w.dialogue.full_text.left(24), [])
		var id: String = "?" if ids.is_empty() else (came[-1] if not came.is_empty() and came[-1] in ids else ids[0])
		if id != "?" and (came.is_empty() or came[-1] != id):
			came.append(id)
		if hurry and not w.dialogue.choosing:
			w.dialogue.skip_btn.pressed.emit.call_deferred()
		say("   %-16s %s  %s: %s" % [id, room().room_id if room() else "-", w.dialogue.speaker, w.dialogue.full_text]))

## Until he has his hands free, whatever opens meanwhile is put away and whatever is on the button is pressed.
func settle(what: String, secs: float = 150.0) -> void:
	var free := 0
	var i := 0
	var calm := 420 if room() != null and room().room_id == "int_diner" and not GameState.has_flag("act4_welcomed") else 100      # Dot lets him stand there for a while first
	while i < secs * 60 and free < calm:
		await frames(1)
		i += 1
		if w == null or not is_instance_valid(w) or room() == null or nico() == null:
			continue
		var m: Control = w.top_menu()
		if After.job == After.parts.calls and i % 240 == 239 and m == null and not Story.busy:
			After.parts.calls.give_up()              # her four men: the tale does not wait for them
		if m is ResultSheet:
			await press_sheet("stay")
		elif m is CardBoard:
			m._born = -9999
			m._choose("")
		elif m != null:
			m.close()
		for c in w.ui_layer.get_children():
			if c is LetterCard and i % 40 == 0:
				c.turn_over()
			elif c is SignField and i % 40 == 0:
				c.by_himself()
		var idle: bool = After.job == null and not Story.busy and not room().cutscene and not w.dialogue.active and not SceneFlow.is_black() and not w.transitioning and m == null \
				and (After.lamps._marks.is_empty() or i > 1200 or not nico().control_enabled)      # the fiftieth lamp opens the map by itself in a moment (not while he sits)
		free = free + 1 if idle else 0
		var offer: Array = room().offers.map(func(x): return str(x.id))
		if i % 50 == 0 and (not idle or "phone" in offer or "line3" in offer) and not w.dialogue.active and not offer.is_empty():
			if "phone" in offer:
				nico().position = After.parts.callers.VAULT_PHONE + Vector2(10, 10)
				free = 0
			elif "line3" in offer:
				nico().position = After.parts.callers.PHONE + Vector2(6, 6)
				free = 0
			await frames(4)
			await tap("interact", 3)
	if room() != null and room().room_id == "oq_roof" and nico().scripted_anim == "sit":
		await tap("move_down", 6)            # he goes on sitting with her until he wants up
		await frames(20)
	if After.job == o() and B().has("day") and not B().has("opened"):
		return                               # Miss Crane is with him: it goes on in opening_day()
	check(free >= calm, "%s: he has his hands free again (job %s, busy %s, scene %s, menu %s, black %s, room %s)" % [what, After.job.name if After.job else "-", Story.busy, room().cutscene if room() else "-",
		w.top_menu(), SceneFlow.is_black(), room().room_id if room() else "-"])
	check(nico().visible and nico().control_enabled and nico().calm.is_empty(), what + ": and he is himself")

func visit(id: String, spawn: String = "") -> void:
	var from := came.size()
	await w.change_room(id, spawn if spawn != "" else "x:%d" % int(float(Content.room(id).width) * 0.5))
	await settle(id)
	if came.size() > from:
		say(" = %s: %s" % [id, came.slice(from)])
	say(" > %s   (%d lamps, %s)" % [Story.objective_text(), After.lamps.count(), id])

func speak(id: String, stays := true) -> void:
	var n := npc(id)
	check(n != null, "%s is in %s" % [id, room().room_id])
	if n != null:
		var from := came.size()
		check(await ask(id, 0), "%s can be spoken to" % id)       # (letters are turned over in settle)
		await frames(20)
		if stays:
			await settle("talk to " + id)
		else:
			await until(func(): return not w.dialogue.active, 1200)      # (he has work of his own for him: a night run, a lesson)
		say(" = %s: %s   > %s" % [id, came.slice(from), Story.objective_text()])

## So many calls more, each of them as calls.gd ends one.
func calls(n: int) -> void:
	for i in n:
		s().book("calls")["won"] = int(s().book("calls").get("won", 0)) + 1
		After.parts.calls.ended.emit(true)

func evening_won(no: int) -> void:
	await w.change_room("bw_bigtop", "x:700")
	await settle("the tent")
	var b: Dictionary = s().book("bigtop")
	b["done"] = range(1, no + 1)
	b.get_or_add("stars", {})[str(no)] = [1, 0, 0]
	GameState.set_flag("bt_%da" % no)
	After.start(After.parts.bigtop)
	await play(func(): await After.parts.story.after_bout(room()), 20000)
	After.over(After.parts.bigtop)
	await settle("evening %d" % no)
	say(" = evening %d: %s   > %s" % [no, came.slice(-4), Story.objective_text()])

## As many lamps as the player has by then, those first that no scene of the story asks for.
func lamps(n: int) -> void:
	for l in After.lamps.list():
		if After.lamps.count() >= n:
			break
		if not After.lamps.burns(l.id):
			After.lamps.burning()[l.id] = After.lamps.count() + 1
			After.lamps.lit.emit(l.id)

func station(id: String) -> void:
	GameState.set_flag(id + "_seen")
	await w.change_room(id, "x:%d" % int(float(Content.room(id).width) * 0.6))
	await frames(20)
	if id == "sx_kettle":
		await play(func(): await After.on_event(room(), "ah_kettle"))
	elif id == "sx_canal":
		await play(func(): await After.on_event(room(), "ah_canal"))
	elif id == "sx_sea":
		await play(func(): await After.on_event(room(), "ah_arthur"))
	GameState.set_flag(id + "_open")
	await play(func(): await After.parts.callers.station_opened(room(), id), 12000)
	await settle(id)
	say(" = %s: %s   > %s" % [id, came.slice(-6), Story.objective_text()])

func letter(no: int) -> void:
	while no < 12 and not s().letter("found", no) and s().next_letter() in range(1, no + 1):
		o().letter_found()
	var to: Array = o()._where(no)
	await visit(str(to[0]), "x:%d" % (int(to[1]) - 60))
	await speak(str(o()._letter(no).npc), no not in [2, 3])
	if no == 5:
		await visit("cm_pier", "x:150")
		await speak("hollis_sister")

func opening_day() -> void:
	answer = 0
	if After.job != o():
		check(await ask("tess"), "Tess can be asked")
	var i := 0
	while i < 40000 and (After.job == o() or i < 120):
		await frames(1)
		i += 1
		if i % 45 == 0 and not w.dialogue.active:
			await tap("punch", 2)
	check(B().has("opened"), "Opening Day comes to its end")
	await settle("Opening Day")
	say(" = the day   > %s" % Story.objective_text())

func once(id: String) -> void:
	check(came.count(id) == 1, "tale: %s is heard once (%d)" % [id, came.count(id)])

func before(a: String, b: String) -> void:
	check(came.find(a) >= 0 and came.find(b) >= 0 and came.find(a) < came.find(b), "tale: %s comes before %s (%d, %d)" % [a, b, came.find(a), came.find(b)])

# ---------------------------------------------------------------- as the objective says
func _first() -> void:
	await tale()
	for id in ["ah_calls_booth", "ah_tent", "ah_card", "ah_phone_1", "ah_salt", "ah_canal", "ah_kettle", "ah_hatch_1", "ah_arthur", "ah_arthur_after_1", "ah_plaque_1", "ah_price", "ah_ask_tess", "ah_day",
			"ah_open1", "ah_open2_1", "ah_open3", "ah_open5", "ah_open6", "ah_cap", "ah_phone_after", "ah_reply1", "ah_reply2_1", "ah_m25_1", "ah_m50", "ah_m75", "ah_l12_a", "ah_roof_1", "ah_roof_3", "ah_drum1",
			"ah_drum2", "ah_drum3", "ah_drum5_1", "ah_drum6_1", "ah_drum6_tell", "ah_drum7_1", "ah_drum8_1", "ah_off1", "ah_off2", "ah_off3", "ah_off9"]:
		once(id)
	for row in [["ah_list_1", "ah_tent"], ["ah_phone_1", "ah_salt"], ["ah_hatch_1", "ah_arthur"], ["ah_arthur", "ah_plaque_1"], ["ah_price", "ah_ask_tess"], ["ah_ask_tess", "ah_open1"], ["ah_cap", "ah_reply1"],
			["ah_drum3", "ah_drum5_1"], ["ah_drum6_tell", "ah_drum7_1"], ["ah_drum7_1", "ah_drum8_1"], ["ah_drum8_1", "ah_roof_1"], ["ah_m75", "ah_roof_1"], ["ah_off10", "ah_roof_1"]]:
		before(row[0], row[1])
	_all_done()

func _hurried() -> void:
	hurry = true
	await tale()
	hurry = false
	_all_done()

func _all_done() -> void:
	var b := B()
	check(int(b.get("wed", 0)) == 1 and int(b.drum) == 8 and int(b.off) == 10 and int(b.reply) == 2 and int(b.phone) == 2 and int(b.get("plaque", 0)) == 1, "tale: everything has happened (%s)" % b)
	check(int(b.given) == 4095, "tale: twelve letters are delivered (%d)" % int(b.given))
	check("A hundred lamps, and one" in Story.objective_text(), "tale: and nothing is left to do: %s" % Story.objective_text())
	for r in ["int_records", "int_diner", "oq_roof", "oq_kettle", "ul_vault", "bw_steps"]:
		check(s().due(r) == "", "tale: nothing more is due in %s (%s)" % [r, s().due(r)])

## Down the tunnel first, Opening Day with one letter in the bag, and the tent at the very end.
func _tunnel() -> void:
	await from_save("finished_all")
	await settle("the save")
	await visit("int_diner")
	GameState.quests["train4"] = {"state": "done", "step": 0}
	GameState.quests["harold3"] = {"state": "done", "step": 0}
	await visit("ul_station", "x:300")
	await speak("otis")
	await visit("ul_vault", "x:380")
	for id in ["sx_salt", "sx_canal", "sx_kettle", "sx_sea"]:
		await station(id)
	await visit("int_diner")
	await speak("price")
	await visit("int_records")
	await settle("the board")
	await speak("tess")
	await speak("tess")
	if not B().has("opened"):
		await opening_day()
	check(not has_said("ah_drum3") and not has_said("ah_reply1"), "tunnel: nobody runs ahead (%s)" % [came])
	await visit("int_records")
	await visit("bw_carousel", "x:900")
	await speak("birdie")
	for no in 7:
		await evening_won(no + 1)
		await visit("int_records")
		await visit("oq_kettle", "x:300")
		await visit("int_records")
	for row in [["ah_drum1", "ah_drum2"], ["ah_drum2", "ah_drum3"], ["ah_drum3", "ah_drum5_1"], ["ah_drum5_1", "ah_drum6_1"]]:
		before(row[0], row[1])
	check(int(B().drum) == 7 and B().has("opened"), "tunnel: the drummer has seen her, and the line is open (%s)" % B())
	say("came: %s" % [came])
	say("book: %s" % [B()])

func has_said(id: String) -> bool:
	return id in came

func tale() -> void:
	await from_save("finished")
	await settle("the save")
	say(" > %s" % Story.objective_text())
	await visit("int_diner")
	await visit("int_diner")
	await visit("int_records")
	calls(1)
	await visit("int_records")
	calls(1)
	await visit("int_records")
	await visit("bw_carousel", "x:900")
	await speak("birdie")
	GameState.set_flag("bt_open")
	calls(1)
	await visit("int_records")
	await visit("ul_station", "x:300")
	await speak("otis", false)
	for q in ["train4", "escort", "velvet3"]:
		GameState.quests[q] = {"state": "done", "step": 0}
	await visit("ul_station", "x:300")
	await speak("otis")
	await visit("ul_vault", "x:380")
	calls(3)
	await visit("int_records")
	await visit("int_records")
	await w.change_room("sx_landing", "x:400")
	await settle("landing")
	await play(func(): await After.on_event(room(), "ah_salt"))
	await station("sx_salt")
	lamps(26)
	await visit("int_records")
	await visit("oq_roof", "x:200")
	calls(3)
	await visit("int_records")
	await visit("int_records")
	await station("sx_canal")
	for no in [2, 3]:
		await letter(no)
	await visit("int_diner", "x:200")
	await speak("dot")
	for no in [1, 2, 3]:
		await evening_won(no)
	await visit("int_records")
	await station("sx_kettle")
	calls(4)
	await visit("int_records")
	await visit("int_records")
	await station("sx_sea")
	await visit("int_diner")
	await speak("price")
	await visit("int_records")
	await speak("tess")
	for no in [4, 5]:
		await evening_won(no)
	await visit("int_records")
	await speak("tess")
	lamps(52)
	await opening_day()
	await visit("int_diner")
	await visit("int_diner")
	await visit("int_diner")
	await visit("sx_sea", "x:600")
	await speak("arthur")
	await visit("ul_vault", "x:380")
	for no in [4, 5, 6, 7, 8, 9, 10]:
		await letter(no)
	await visit("oq_kettle", "x:300")
	o().letter_found()
	check(s().letter("found", 11), "tale: the eleventh letter is in the bag")
	await visit("sx_sea", "x:600")
	await speak("arthur")
	await visit("bw_carousel", "x:900")
	await speak("birdie")
	await visit("bw_steps", "x:300")
	for no in [6, 7]:
		await evening_won(no)
	lamps(80)
	for i in 12:
		calls(5)
		await visit("int_records")
	await visit("int_diner")
	await visit("int_diner")
	await visit("oq_kettle", "x:960")
	nico().position = Vector2(1030, 232)
	await frames(10)
	await tap("interact", 3)
	await settle("letter 12")
	await evening_won(8)
	lamps(100)
	for i in 3:
		calls(2)
		await visit("int_records")
	await visit("oq_roof", "x:200")
	await visit("int_records")
	calls(2)
	await visit("int_records")
	await visit("int_diner")
	say("came: %s" % [came])
	say("book: %s" % [B()])

# ---------------------------------------------------------------- what the usual order hides
const EVERYTHING := {"list": 1, "fresh": 1, "tent": 1, "card": 1, "phone": 2, "salt": 2, "canal": 1, "kettle": 1, "hatch": 2, "arthur": 2, "plaque": 1, "price": 1, "asked": 1, "day": 7, "opened": 5,
	"reply": 2, "drum": 8, "home": 6, "kid": 1, "abel": 2, "bench": 1, "l11a": 1, "found": 4095, "given": 4095, "off": 9, "off_at": -1, "m25": 1, "m50": 1, "m75": 1}

func finished(id: String, more: Dictionary = {}, n: int = 100, without: Array = []) -> void:
	var b := EVERYTHING.duplicate()
	b.merge(more, true)
	if int(b.drum) < 7:
		without = without + ["home", "kid"]
	for k in without:
		b.erase(k)
	await evening("int_canteen", "x:300", {"lamps": n, "after": {"story": b, "calls": {"won": 60}, "bigtop": {"done": range(1, 9)}}})
	for f in ["act4_welcomed", "postgame_welcomed", "calls_told", "bt_open", "bt_met", "tess_roof_done", "sx_lift", "sx_salt_open", "sx_canal_open", "sx_kettle_open", "sx_sea_open", "sx_hatch", "sx_day",
			"ah_drum_on"] + range(1, 13).map(func(i): return "ah_letter_%d" % i):
		GameState.set_flag(f)
	for q in ["train4", "harold3", "harold4", "velvet3", "velvet4"]:
		GameState.quests[q] = {"state": "done", "step": 0}
	came.clear()
	_listen()
	_loud = OS.get_environment("LOG") != ""
	if id != "":
		await w.change_room(id, "x:%d" % int(float(Content.room(id).width) * 0.5))

## He has signed, and the browser closes before the photograph.
func _signed() -> void:
	await finished("oq_roof")
	check(await until(func(): return int(B().get("roof", 0)) == 1 or w.ui_layer.get_children().any(func(c): return c is SignField), 6000), "signed: the clipboard")
	for c in w.ui_layer.get_children():
		if c is SignField:
			c.by_himself()
	check(await until(func(): return "ah_roof_3" in came, 3000), "signed: he has signed")
	await close_and_load()
	_listen()
	await settle("signed", 200.0)
	await visit("int_records")
	await visit("oq_roof", "x:200")
	check(came.count("ah_roof_1") == 1, "signed: nobody asks twice")
	check(int(B().get("wed", 0)) == 1, "signed: they marry all the same")
	check(int(B().off) == 10, "signed: whoever has asked does not practise any more")
	check("A hundred lamps, and one" in Story.objective_text(), "signed: and nothing is left to do (%s)" % Story.objective_text())

## Whoever has not been to the diner or the shop for a long time: what was said before the question is not said after the wedding.
func _late() -> void:
	await finished("", {"roof": 1, "wed": 1, "wed_file": 1}, 100, ["m25", "m75"])
	check(After.parts.story.due("int_diner") == "", "late: nobody hides a wedding that was last week (%s)" % After.parts.story.due("int_diner"))
	check(After.parts.story.due("oq_roof") == "", "late: she does not count the lamps again (%s)" % After.parts.story.due("oq_roof"))
	check(After.parts.story.due("int_records") == "", "late: she does not practise her question (%s)" % After.parts.story.due("int_records"))
	await finished("int_records", {"roof": 1, "wed": 1, "wed_file": 1})
	await settle("late")
	check(not "ah_off10" in came, "late: nor before the microphone")

	await finished("", {"off": 7, "drum": 4}, 70)
	check(After.parts.story.due("int_records") == "ah_off9", "late: nobody argues about a window that has been mended (%s)" % After.parts.story.due("int_records"))
	for i in range(1, 13):
		GameState.city_flags().erase("ah_letter_%d" % i)
	check(After.parts.story.due("int_records") == "ah_off8", "late: before the twelfth letter they do (%s)" % After.parts.story.due("int_records"))

	# whoever went down the tunnel before he has seen Eli is told where that story goes on, not to turn back in the middle of it
	for row in [[["phone", "arthur", "price", "asked", "day", "opened"], "winding house"], [["price", "asked", "day", "opened"], "Ticket No. 1"], [["opened"], "Miss Crane"]]:
		await finished("", {"card": 1, "arthur": 2, "day": 3}, 10, ["list"] + row[0])
		check(str(row[1]) in After.parts.story.objective(), "late: without the list, %s (%s)" % [row[1], After.parts.story.objective()])
	await finished("", {}, 10, ["list"])
	check("Lucky Spoon" in After.parts.story.objective(), "late: and otherwise where Eli is (%s)" % After.parts.story.objective())
	# he has signed, and the game was closed: she is still on the roof, not in the shop as well
	await finished("int_records", {"roof": 1, "off": 10}, 100, ["wed"])
	check(npc("tess") == null and After.parts.story.due("oq_roof") == "ah_wed", "late: until the photograph she is up there")
	# on one evening he sits on the pier, on the next he stands at his board again
	await finished("sx_sea", {"bench": 1, "bench_n": 1, "reply": 2})
	check(npc("arthur") == null, "late: Arthur has gone to eat a sandwich")
	await visit("oq_kettle")
	await visit("sx_sea")
	check(npc("arthur") != null, "late: and the next time he is back")
	# what one game had still to announce is not announced in the next
	After.lamps._plates = ["bt_1a", "bt_2a"]
	After.lamps._marks = [25]
	After.drop()
	check(After.lamps.untold().is_empty() and After.lamps._marks.is_empty(), "late: another game does not hear of these lamps")

## While the note hangs on the booth nobody sits in it.
func _note() -> void:
	for off in [3, 9]:
		await finished("int_records", {"off": off})
		await settle("note")
		if npc("tess") != null:
			check("ah_off10" in came, "note %d: she only stays to practise (%s)" % [off, came])
			await visit("oq_kettle")
			calls(1)
			await visit("int_records")
		check(npc("tess") == null and room().offers.any(func(x): return x.id == "roof_note"), "note %d: she is on the roof, and the note says so (%s)" % [off, came])

## New Game+ in the middle of the drummer: until the second ending the city keeps quiet about it.
func _again() -> void:
	for d in [{"drum": 4, "since4": 5}, {"drum": 8, "since8": 20}]:
		await finished("", d, 60)
		GameState.set_flag("act4_done", false)
		check(After.parts.story.line3() == "", "again: nobody is on line three in the first act (%s)" % After.parts.story.line3())
	await finished("", {"day": 3, "asked": 1}, 60, ["opened"])
	GameState.flags.erase("sx_day")
	GameState.set_flag("act4_done", false)
	await w.change_room("oq_kettle", "x:300")
	GameState.set_flag("act4_done")
	await w.change_room("int_records", "x:380")
	await until(func(): return After.job == o(), 300)
	check(After.job == o() or not "train" in Story.objective_text(), "again: a Saturday that was broken off goes on after the second ending (%s)" % Story.objective_text())
	if After.job != null:
		o().dropped()
		After.job = null

## A hundred lamps, and the drummer has not come yet: the line at the top says where he waits.
func _tent() -> void:
	for row in [[0, "ine three"], [1, "ine three"], [2, "tent"], [4, "ine three"], [5, "tent"], [6, "tent"], [7, "Rosie"]]:
		await finished("", {"drum": row[0]})
		check(str(row[1]) in Story.objective_text(), "tent: step %d of the drummer: %s" % [row[0], Story.objective_text()])

## Photographs of what is painted and drawn in the shop, moment by moment.
func still(n: String, box: int = -1) -> void:
	if box >= 0:
		await until(func(): return w.dialogue.active and w.dialogue.idx >= box, 2400)
	auto_dialogue = false
	await frames(50)
	await snap(n)
	auto_dialogue = true

func _pictures() -> void:
	await finished("int_records", {"drum": 5}, 90)
	await still("mic", 1)
	await settle("off10")
	await still("mic_after")
	await finished("int_records", {"drum": 5, "asked": 1}, 60, ["day", "opened"])
	RoomVisuals.asked = o().ASKED.duplicate()
	await settle("day")
	After.start(o())
	B()["day"] = 2
	o()._day()
	await until(func(): return room().find_npc("georgina") != null and not SceneFlow.is_black(), 1200)
	await frames(80)
	await snap("day_hatch_shut")
	await until(func(): return npc("tess") != null and npc("tess").scripted_anim == "pickup", 6000)
	await snap("day_hatch_opens")
	await frames(45)
	await snap("day_hatch_open")
	o().dropped()
	After.drop()
	await finished("int_records", {"drum": 5, "off": 2}, 90)
	await still("bag_talk", 1)
	await until(func(): return nico().position.x > 260.0 and not w.dialogue.active, 2400)
	await snap("bag_walk")
	await settle("off3")
	await w.change_room("int_records", "x:520")
	await still("bag_hook")
	await finished("int_records", {"drum": 5, "off": 7}, 90)
	await until(func(): return int(B().off) == 8 and not w.dialogue.active and nico().scripted_anim == "look_up" and npc("tess") != null and npc("tess").scripted_anim == "look_up", 4000)
	await snap("feather_falls")
	await settle("off8")
	await still("feather_after")
	await finished("int_records", {"roof": 1, "wed": 1, "wed_file": 1, "off": 10})
	await settle("wall")
	nico().position = Vector2(470, 280)
	await still("wall")
	await finished("oq_kettle", {"roof": 1, "wed": 1, "wed_file": 1, "off": 10})
	await w.change_room("oq_kettle", "x:1000")
	await still("home")
	await w.change_room("bw_steps", "x:540")
	await still("steps_1")
	await w.change_room("bw_steps", "x:540")
	await still("steps_2")
