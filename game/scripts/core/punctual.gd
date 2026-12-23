class_name Punctual
extends RefCounted
## The minute (docs/AFTER_HOURS.md, The inspectors): Miss Crisp's staff strike on the minute. A round watch hangs over one of them, it
## runs down, and only while its window is open may they attack; floor the one with the watch, and nobody knows what time it is. Whoever
## is down is left alone. It rules through Room.token_gate, so other fighters could be punctual as well.
##
##   var watch := Punctual.new()
##   watch.begin(room, line.part_num)     from now on; everybody who comes later obeys as well
##   watch.tick()                         every tick of the fight
##   watch.no_time(300)                   nobody knows the time for so long
##   watch.end()                          the usual rules
##
## This is the frame: until the watch itself is built they fight like everybody else.

signal strike                        # the window opens
signal floored(keeper: Enemy)        # the one with the watch has gone down

var room: Node
var keeper: Enemy = null
var open := true
var lost := 0                        # ticks without a minute
var rest := false                    # a guardian fights by rules of his own: nobody has a minute then

func begin(r: Node) -> void:
	room = r
	rest = false

func tick() -> void:
	lost = maxi(0, lost - 1)

func no_time(ticks: int) -> void:
	lost = maxi(lost, ticks)

func end() -> void:
	keeper = null
