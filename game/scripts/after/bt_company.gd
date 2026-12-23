class_name BtCompany
extends Node
## THE LAST EVENING of the Big Top (docs/after_hours/2_bigtop.md 8.9 and 8.10): Tess fights along, the whole company comes back two by
## two, then Benny, the hand that pulls Nico up, OURS!, and the bow. bigtop.gd has one of these for evening 8 and asks it at the
## moments below; everything else (bouts, pauses, losing, pay, sheet) is an evening like the others.
##
## This is the frame: Birdie alone stands for all of them.

var tent: AfterPart                  # bigtop.gd
var room: Node:
	get: return tent.world.room if tent != null and tent.world != null and is_instance_valid(tent.world) else null

## Every try begins (the first bout, AGAIN, GO ON): Tess stands beside him with her bat, Harold is at the microphone.
func begin() -> void:
	pass

## Once an evening, before the first bell: Harold is wheeled to the desk. False = the evening is over.
func opening(r: int) -> bool:
	return tent.mine(r)

## Bout 0 or 1 begins: what else lies or stands in the ring for it.
func bout(_i: int) -> void:
	pass

## Every tick of a bout and of the main event.
func tick() -> void:
	pass

## All of them, two by two, then Benny. False = this try is over.
func main_event(r: int) -> bool:
	tent.call_guests(["birdie"])
	return await tent.until(room, func(): return not tent.mine(r) or tent.guests.all(func(g): return g.out)) and tent.mine(r)

## Nico has gone down in the main event. True = it is not over, she has given him her hand (once an evening).
func fallen() -> bool:
	return false

## BRAVO. In this evening the house does not throw anything: OURS!
func ours() -> void:
	pass

## Benny has lowered his hands: everybody comes out, and they bow. False = the evening is over.
func bow(r: int) -> bool:
	return tent.mine(r)

## The evening is over, however it ended.
func leave() -> void:
	pass
