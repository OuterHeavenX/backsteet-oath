class_name Pay
extends RefCounted
## What an evening's work is worth (docs/AFTER_HOURS.md, Pay). One place for the calls, the tent and the line, so that a minute of
## play pays the same wherever it is spent: 5 percent of the level's bar, $15 and a little more with every level, one ticket.
## Numbers: "pay" in data/after/lamps.json, table tuning. Fighters pay by themselves as they fall; this comes on top, once, at the end.

static func _n(key: String, fallback: float) -> float:
	return Content.tune("pay", key, fallback)

## At the last level the bar goes on filling and pays in stripes and tickets, see GameState.add_xp().
static func xp(minutes: float, heat: int = 0, grade: float = 1.0) -> int:
	return int(GameState.xp_needed(GameState.level) * _n("xp", 0.05) * minutes * more(heat) * grade * GameState.ng_mult("reward"))

static func cash(minutes: float, heat: int = 0, grade: float = 1.0) -> int:
	return int(_n("cash", 15.0) * minutes * (1.0 + GameState.level / 20.0) * more(heat) * grade * GameState.ng_mult("reward"))

static func tickets(minutes: float, heat: int = 0, grade: float = 1.0) -> int:
	return maxi(1, roundi(minutes * _n("tickets", 1.0) * (1.0 + _n("heat_tickets", 0.10) * heat) * grade))

static func more(heat: int) -> float:
	return 1.0 + _n("heat", 0.15) * heat

## How strong whoever comes is: {tier 1 to 8, hp, power}. Heat adds a tier each step; what goes beyond the eighth makes them tougher.
static func foes(floor_tier: int, heat: int = 0) -> Dictionary:
	var t := maxi(2 + int((GameState.level - 6) / 4.0), floor_tier) + heat
	var over := maxi(0, t - 8)
	return {"tier": clampi(t, 1, 8), "hp": 1.0 + _n("over_hp", 0.12) * over, "power": 1.0 + _n("over_power", 0.06) * over}

## How much XP he has gained since he stood at [level, xp, night stripes].
static func grown(from: Array) -> int:
	var n := GameState.xp - int(from[1])
	for l in range(int(from[0]), GameState.level):
		n += GameState.xp_needed(l)
	n += GameState.xp_needed(GameState.MAX_LEVEL) * (GameState.stripes() - (int(from[2]) if from.size() > 2 else GameState.stripes()))
	return maxi(0, n)

## Pays out: {xp, cash, tickets}, whatever is missing is nothing. (On a result sheet "xp" is [the job, the fighters]: they have paid.)
static func give(d: Dictionary) -> void:
	var x = d.get("xp", 0)
	x = int(x[0]) if x is Array else int(x)
	if x > 0:
		GameState.add_xp(x)
	if int(d.get("cash", 0)) > 0:
		GameState.add_cash(int(d.cash))
	add_tickets(int(d.get("tickets", 0)))

# ---------------------------------------------------------------- fair tickets: counted, not carried
static func purse() -> Dictionary:
	if not GameState.after.get("purse") is Dictionary:
		GameState.after["purse"] = {"tickets": 0, "ever": 0}
	return GameState.after.purse

static func have() -> int:
	return int(purse().get("tickets", 0))

static func add_tickets(n: int) -> void:
	if n <= 0:
		return
	var p := purse()
	p["tickets"] = mini(9999, int(p.get("tickets", 0)) + n)
	p["ever"] = int(p.get("ever", 0)) + n
	GameState.inventory_changed.emit()

static func spend_tickets(n: int) -> bool:
	if have() < n:
		return false
	purse()["tickets"] = have() - n
	GameState.inventory_changed.emit()
	return true
