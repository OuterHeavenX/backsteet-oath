extends PartsHost
## AFTER HOURS (docs/AFTER_HOURS.md): what Bellwether does in the evening when a story is over. Night Calls, the Big Top, Line 4 to
## the sea, the hundred lamps they light, and what goes on between Nico and Tess meanwhile. One file per piece; core/parts_host.gd
## says which function gets which call, part.gd what all of them can use. Data and words: game/data/after/<piece>.json.
##
## What the player has done lies in GameState.after (it survives New Game+), see part.gd, book().

const PARTS := ["lamps", "calls", "bigtop", "line", "story"]

## The piece whose call, bout or ride runs at this moment. Meanwhile the streets keep out of it: no patrols, no ambushes, no parcels.
var job: AfterPart = null:
	set(v):
		job = v
		GameState.busy_evening = v != null

func part_names() -> Array:
	return PARTS

func folder() -> String:
	return "res://scripts/after/%s.gd"

## The rooms that belong to these evenings alone.
func owns(room: Node) -> bool:
	return room != null and Content.room(room.room_id).has("after")

func on_room_exit(room: Node) -> void:
	super.on_room_exit(room)

## Somebody is spoken to while a call, a bout or a ride runs: that comes before every story.
func talk_first(room: Node, npc: NPC) -> bool:
	var f := "talk_" + npc.npc_id
	return job != null and job.has_method(f) and await job.call(f, room, npc)

## Nico goes down in the middle of a call, a bout or a ride: it has an end of its own, without the usual menu. True = it has seen to
## him; he stands in a room again when it returns.
func knocked_out(room: Node) -> bool:
	return job != null and await job.knocked_out(room)

## Whatever runs is let go of (a new game, another save, the title screen).
func drop() -> void:
	if job != null:
		job.dropped()
	job = null
