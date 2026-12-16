class_name Widgets
extends RefCounted
## Small reusable controls. The option cycler and slider rows are the character-sheet cards (SheetKit);
## the width argument is kept for older callers and sets the card's minimum width.

static func cycler(label_text: String, options: Array, current: int, on_change: Callable, width: float = 260.0) -> Button:
	var c := SheetKit.cycler(label_text, options, current, on_change)
	c.set_min_width(width)
	return c

static func slider(label_text: String, value: float, on_change: Callable, width: float = 260.0) -> Button:
	var c := SheetKit.slider(label_text, value, on_change)
	c.set_min_width(width)
	return c
