class_name AfterPart
extends Act4Part
## What the evenings after the story are made of: the scene helpers of act4/part.gd and what calls, bouts and rides have in common.

# ---------------------------------------------------------------- to be overridden
## Nico has gone down while this piece's job runs. True = it has dealt with it (he is on his feet again, in whatever room).
func knocked_out(_room: Node) -> bool:
	return false

## The job ends without a result: the player has left for the title screen or loaded another save.
func dropped() -> void:
	pass

# ---------------------------------------------------------------- its data and its book
## The table "own" of data/after/<name>.json.
func own() -> Dictionary:
	return Content.after.get(str(name), {})

## What the player has done here: a table in the save that New Game+ keeps.
func book(key: String = "") -> Dictionary:
	var k := key if key != "" else str(name)
	if not GameState.after.get(k) is Dictionary:
		GameState.after[k] = {}
	return GameState.after[k]

## A number of this piece: own.num.<group>.<key>; a pair is [normal, relaxed], as in Act IV.
func num(group: String, key: String, fallback: float = 0.0) -> float:
	var v = own().get("num", {}).get(group, {}).get(key, fallback)
	return LaneHazard.warning(v) if v is Array and v.size() == 2 else float(v)
