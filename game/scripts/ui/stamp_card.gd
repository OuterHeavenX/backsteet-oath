class_name StampCard
extends Control
## The plan of Act IV on a paper card: the pier must be licensed, open, lit and have patrons. Every time one of the four
## comes true the card shows for three seconds and a red stamp thumps down on it. HUD.show_stamps() puts it up. A fresh word
## that is none of the four ("NOTED") comes down across all of them, and hits harder.

const WORDS := ["LICENSED", "OPEN", "LIT", "PATRONS"]
const TILT := [-0.10, 0.07, -0.05, 0.09]
const RED := Color(0.78, 0.16, 0.14)

var have: Array = []           # the words that are stamped
var fresh := ""                # the one that comes down right now
var t := 0.0
var secs := 3.0
var struck := false

func _init() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	visible = false

func put(words: Array, new_one: String = "", for_secs: float = 3.0) -> void:
	have = words.duplicate()
	fresh = new_one
	secs = for_secs
	t = 0.0
	struck = new_one == ""
	visible = true
	queue_redraw()

func _process(delta: float) -> void:
	if not visible:
		return
	t += delta
	if not struck and t >= 0.55:
		struck = true
		Audio.sfx("stamp" if Audio.has_sfx("stamp") else "slam", -4.0 if fresh in WORDS else 2.0, 0.0)
	if t >= secs:
		visible = false
	queue_redraw()

func _draw() -> void:
	var a := clampf(minf(t / 0.2, (secs - t) / 0.35), 0.0, 1.0)
	var c := size * 0.5
	var across := fresh != "" and not fresh in WORDS
	var jolt := (3.5 if across else 1.5) * maxf(0.0, 1.0 - absf(t - 0.6) / 0.1) if fresh != "" else 0.0
	draw_set_transform(c + Vector2(0, jolt - 10.0 * (1.0 - a)), -0.012)
	var w := size.x
	var h := size.y
	draw_rect(Rect2(-w * 0.5 + 2, -h * 0.5 + 3, w, h), Color(0, 0, 0, 0.35 * a))
	draw_rect(Rect2(-w * 0.5, -h * 0.5, w, h), Color(0.95, 0.90, 0.78, a))
	for i in 4:
		draw_line(Vector2(-w * 0.5 + 8, -h * 0.5 + 9 + i * 9.0), Vector2(w * 0.5 - 8, -h * 0.5 + 9 + i * 9.0), Color(0.35, 0.45, 0.6, 0.16 * a), 1.0)
	draw_rect(Rect2(-w * 0.5, -h * 0.5, w, h), Color(0.45, 0.35, 0.22, 0.5 * a), false, 1.0)
	var step := (w - 16.0) / 4.0
	for i in 4:
		var on: bool = WORDS[i] in have
		var k := 1.0
		if WORDS[i] == fresh:
			on = t >= 0.45
			k = lerpf(1.9, 1.0, clampf((t - 0.45) / 0.12, 0.0, 1.0))
		_stamp(c + Vector2(-w * 0.5 + 8.0 + step * (i + 0.5), jolt - 10.0 * (1.0 - a)), WORDS[i], TILT[i], k, on, a, step)
	if across and t >= 0.45:
		_stamp(c + Vector2(0, jolt - 10.0 * (1.0 - a)), fresh, -0.13, lerpf(2.2, 1.0, clampf((t - 0.45) / 0.12, 0.0, 1.0)), true, a, w * 0.86, 27)

func _stamp(at: Vector2, word: String, tilt: float, k: float, on: bool, a: float, step: float, px: int = 9) -> void:
	var f: Font = UIKit.font_big
	var u := px / 9.0
	var tw := f.get_string_size(word, HORIZONTAL_ALIGNMENT_LEFT, -1, px).x
	var bw := minf(tw + 10.0 * u, step - 4.0) if px == 9 else step - 4.0
	draw_set_transform(at, tilt, Vector2(k, k))
	var col := RED if on else Color(0.45, 0.42, 0.40)
	col.a = a * (0.92 if on else 0.30)
	draw_rect(Rect2(-bw * 0.5, -9.0 * u, bw, 18.0 * u), col, false, 1.6 * u)
	draw_rect(Rect2(-bw * 0.5 + 2.2 * u, -6.8 * u, bw - 4.4 * u, 13.6 * u), Color(col, col.a * 0.5), false, 0.7 * u)
	draw_string(f, Vector2(-tw * 0.5, 3.4 * u), word, HORIZONTAL_ALIGNMENT_LEFT, -1, px, col)
