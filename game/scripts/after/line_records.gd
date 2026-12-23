class_name LineRecords
extends RefCounted
## THE RECORDS OF A SERVICE (docs/AFTER_HOURS.md, Line 4): one at the start, one behind every TELEPHONE; at most three play, the newest
## is the one he hears through the tunnel. The rows (what stands on the label, what it does, which track plays) are own.records.
##
##   var id: String = await line.records.choose("start")     three to choose from; it is on already when this returns, "" = none
##   line.has_record("rain")                                 is it on (and not used up)?
##   line.records.spent["mother"] = true                     works once in a service
##
## The service calls begin_stop(stop), tick(), end_stop() and end_service(), and asks knocked_out() before it lets him lie.
## This is the frame: it knows what plays and lets him choose; what a record does is still to be built.

var line: AfterPart
var on: Array = []                   # ids, the newest last
var spent: Dictionary = {}

func rows() -> Dictionary:
	return line.own().get("records", {})

func has(id: String) -> bool:
	return id in on and not spent.has(id)

func num(id: String, key: String, fallback: float = 0.0) -> float:
	return float(rows().get(id, {}).get("num", {}).get(key, fallback))

## Up to `count` that may lie on the pile now.
func offer(count: int = 3) -> Array:
	return rows().keys().filter(func(id): return not id in on and not spent.has(id) and GameState.check(str(rows()[id].get("req", "")))).slice(0, count)

## `how`: "start" or "phone".
func choose(_how: String) -> String:
	var cards: Array = offer().map(func(id): return {"id": id, "head": rows()[id].shelf, "icon": SpriteLib.icon(rows()[id].disc), "text": rows()[id].does, "note": rows()[id].by})
	var id: String = await CardBoard.ask(line.world, {"title": "Kettle Street After Dark", "sub": Act4Part.short("sx_hint_record"), "cards": cards})
	if id != "":
		put_on(id)
	return id

func put_on(id: String) -> void:
	on.append(id)
	while on.size() > int(line.num("record", "most", 3.0)):
		on.pop_front()

func begin_stop(_stop: LineStop) -> void:
	pass

func tick() -> void:
	pass

func end_stop() -> void:
	pass

func end_service() -> void:
	on = []
	spent = {}

## He has gone down. True = a record has him on his feet again.
func knocked_out() -> bool:
	return false
