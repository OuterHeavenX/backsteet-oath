extends Node2D
## The forty lamps of the switchboard behind the Atrium's desk, four rows of ten. The calm ones are painted; the story turns
## them red here, one after the other, and then lets them blink in one beat.

const COUNT := 40
const COLS := 10
const STEP := Vector2(9.49, 9.2)          # as tools/scenery/rooms/up_lobby.py sets them (exchange)
const FIRST := Vector2(-42.7, -13.8)
const RED := Color(1.0, 0.20, 0.15)

var red := 0.0                 # so many have turned, from the left
var blink := false
var dead := false              # the room's lights ask these three of whatever they follow
var facing := 1
var z := 0.0
var _per_tick := 0.0
var _t := 0.0

func _init() -> void:
	position = Vector2(670, 182)

func turn_red(secs: float) -> void:
	_per_tick = COUNT / maxf(secs * 60.0, 1.0)

func all_red() -> void:
	red = COUNT
	blink = true

func _physics_process(dt: float) -> void:
	_t += dt
	var was := int(red)
	red = minf(red + _per_tick, COUNT)
	if int(red) != was and int(red) % 4 == 0:
		Audio.sfx("countdown_tick", -12.0)
	queue_redraw()

func _draw() -> void:
	var lit := not blink or fposmod(_t, 1.0) < 0.55
	for i in int(red):
		var at := FIRST + Vector2(float(i / 4), float(i % 4)) * STEP      # column by column
		var c := RED if lit else RED.darkened(0.7)
		draw_circle(at, 1.7, c, true, -1.0, true)
		if lit:
			draw_circle(at, 4.4, Color(c.r, c.g, c.b, 0.22))
