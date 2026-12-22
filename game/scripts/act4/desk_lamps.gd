extends Node2D
## The forty lamps of the switchboard behind the Atrium's desk, two rows over x 560 to 780. They are drawn here because the story
## turns them red one after the other and then lets them blink in one beat; the room's picture leaves the strip dark.

const COUNT := 40
const WIDE := 208.0
const CALM := Color(1.0, 0.90, 0.66)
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
	for i in COUNT:
		var at := Vector2(-WIDE * 0.5 + WIDE * (i >> 1) / (COUNT * 0.5 - 1.0), -4.0 if i % 2 == 0 else 4.0)
		var on := i < int(red)
		var c := RED if on else CALM
		if on and not lit:
			c = c.darkened(0.7)
		draw_circle(at, 2.0, c)
		if on and lit:
			draw_circle(at, 4.6, Color(c.r, c.g, c.b, 0.22))
