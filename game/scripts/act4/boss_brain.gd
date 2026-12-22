class_name Act4Boss
extends RefCounted
## The head of an Act IV boss. boss.gd makes one when there is a script res://scripts/act4/boss_<script>.gd for the
## "script" in enemies.json, and asks it at the moments below. What a function does not decide, the ordinary boss does:
## walking up, guarding, tokens, falling. All clocks count physics ticks (60 a second).

var b: Boss                 # the body
var room: Node:
	get: return b.room
var world: Node:
	get: return Story.world
var t := 0                  # ticks since the fight began
var own_end := false        # true: no victory music, no staggering, straight to beaten_<boss>() (a wrecking ball does not faint)

## One sentence of advice at the start of the fight (only with tips on).
func tip() -> String:
	return ""

## Once, when the body is made: health, armour, distance to keep. Its place in the room is not set yet.
func setup() -> void:
	pass

## Once, at the first tick of the fight (after the intro).
func begin() -> void:
	pass

## Every tick while the fight runs, whatever the body is doing. Return false to do everything yourself this tick:
## then the body neither walks nor attacks nor turns.
func tick() -> bool:
	return true

## Only when the body is free to act (standing, walking), about to decide.
func update() -> void:
	pass

## [[attack, weight, from distance, to distance], ..]; empty = the ordinary choice by archetype.
func moves() -> Array:
	return []

## A blow is about to land. Return the raw power that counts (0 = nothing happens but the sound), or -1 for "not now":
## the blow passes as if he were not there.
func hurt(_attacker: Actor, _d: Dictionary, raw: float) -> float:
	return raw

## What a blow does to him besides: return a changed copy of `d` (whoever sits on the floor cannot be knocked over).
func soften(d: Dictionary) -> Dictionary:
	return d

## A blow has landed.
func was_hit(_attacker: Actor, _d: Dictionary) -> void:
	pass

## The throw of an attack with "projectile": true. Return true when the brain has thrown something itself.
func throw(_id: String) -> bool:
	return false

func attack_over(_id: String) -> void:
	pass

## Health is gone (Boss.min_hp keeps it from going). The story takes over from here.
func beaten() -> void:
	pass

# ---------------------------------------------------------------- tools
## tuning.json act4.<group>.<key>; a pair is [normal, relaxed], a triple one value per band.
static func num(group: String, key: String, fallback: float = 0.0) -> float:
	var v = Content.tuning.get("act4", {}).get(group, {}).get(key, fallback)
	if v is Array and v.size() == 2:
		return float(v[1] if Settings.difficulty == "relaxed" else v[0])
	if v is Array and v.size() == 3:
		return float(v[GameState.band()])
	return float(v)

func ng() -> bool:
	return GameState.ng_cycle > 0

func frac() -> float:
	return float(b.hp) / maxf(1.0, float(b.max_hp))

func nico() -> Player:
	return room.player

func say(text: String, secs: float = 1.6, col: Color = Color(0.99, 0.97, 0.90)) -> void:
	room.call_out(b, Story.format_text(text), secs, col)

## One of the BUBBLES of the script, e.g. "birdie_fight": row `i`, or a random one.
func line(id: String, i: int = -1) -> void:
	var rows: Array = Content.bubbles.get(id, [])
	if not rows.is_empty():
		var r: Array = rows[i if i >= 0 else randi() % rows.size()]
		var who: Actor = b if str(r[0]) == b.boss_id else null
		if who == null:
			who = room.player if str(r[0]) == "nico" else room.find_npc(str(r[0]))
		if who != null:
			room.call_out(who, Story.format_text(str(r[1])), 1.8)

## Hurts somebody by a share of his full health, through the ordinary reaction.
func share(who: Actor, part: float, d: Dictionary = {}) -> void:
	who.receive_hit(b, d, maxf(1.0, who.max_hp * part), 1 if who.position.x >= b.position.x else -1)
