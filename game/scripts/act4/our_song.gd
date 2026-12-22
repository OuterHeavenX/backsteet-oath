extends RefCounted
## WALK ME WEST as a scene hears it: which second it is, and when a bar begins. The words, the pulse on the floor and the one
## note that was always missing have to come together, so the clock runs in ticks of the game and only leans gently towards
## what is really heard. All seconds belong to assets/audio/music/walk_me_west.ogg (3/4, 44 bars, 94.3 s).

const ID := "walk_me_west"
const BAR := 2.11135
const LINES := [2.82, 11.26, 19.71, 28.15]     # where each line of the words begins to be sung
const WEST := 31.67           # the note that the scratch on their tape has always eaten
const SHORT := 19.0           # the bar before the third line: the short dance begins here
const LAST := 84.79           # the last word ...
const CHORD := 87.26          # ... and the last chord, which has died away at 94.2
const NEAR := 0.35            # this close to the first beat of a bar is on it

var at := 0.0
var bar := -1

func begin(from: float = 0.0, fade: float = 0.15) -> void:
	at = from
	bar = -1
	Audio.play_from(ID, from, fade)

## Once a tick. True when a new bar begins.
func tick() -> bool:
	at += 1.0 / 60.0
	var heard: float = Audio.music_at()
	if heard > 0.0 and absf(heard - at) < 0.35:
		at += (heard - at) * 0.02
	var b := int(at / BAR)
	if b == bar:
		return false
	bar = b
	return true

## Seconds between now and the nearest first beat.
func off_beat() -> float:
	var r := fmod(at, BAR)
	return minf(r, BAR - r)
