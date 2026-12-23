extends PartsHost
## Act IV, "WEST": everything the story does between Rook's defeat and the last card. docs/ACT_FOUR.md is the plan,
## tools/content/act4/ holds its data and its words. The scenes are in the parts below, one file per evening; core/parts_host.gd
## says which function gets which call.

const PARTS := ["west", "steps", "birdie", "velvet", "lobby", "records", "tell", "crew", "date", "stalls", "crane", "dawn",
	"jobs_pier", "jobs_town"]

func part_names() -> Array:
	return PARTS

func folder() -> String:
	return "res://scripts/act4/%s.gd"

## Before the end of the third act only west.gd has something to do: it says whether Tess is at home (the flag tess_out).
func needed() -> int:
	return super() if world == null or GameState.ng_cycle > 0 or GameState.check("stage>=dockgate") else 1

## Act IV is being played: from the hammering on Kettle Street to the last step west.
func on() -> bool:
	return GameState.stage.begins_with("a4_")

## The places of this act.
func owns(room: Node) -> bool:
	return room != null and str(room.district) in ["boardwalk", "uptown"]

## What looking at a prop says: dialogue.json "looks": name -> [[condition, text or the name of a conversation], ..].
func look(room: Node, id: String) -> bool:
	for row in Content.looks.get(id, []):
		if GameState.check(str(row[0])):
			if Content.dialogue.has(str(row[1])):
				await Story._say(str(row[1]))
			elif Story.world and room:
				Story.world.toast(str(row[1]), UIKit.CREAM)
			return true
	return false

# ---------------------------------------------------------------- from one act to the next
## The first frame of the act: how strong this save is decides once how hard the act is (tuning.json act4.band).
func begin() -> void:
	if GameState.has_flag("a4_west_seen"):
		return
	GameState.set_flag("a4_west_seen")
	var lv: Array = Content.tuning.get("act4", {}).get("band", {}).get("level", [18, 23])
	if GameState.level >= int(lv[1]):
		GameState.set_flag("a4_band2")
	elif GameState.level >= int(lv[0]):
		GameState.set_flag("a4_band1")
