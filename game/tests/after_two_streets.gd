extends CallKind
## For the tests: a call through two streets. Two men stand in each, and as soon as one of them is down it goes on.

var leg := 0

func dress(_r: Node) -> void:
	var x: float = [float(row.at) + 120.0, 460.0][leg]
	put(one("B"), Vector2(x, 262))
	put(one("F"), Vector2(x + 40.0, 296))

func play() -> String:
	while leg < 2:
		var before := down()
		if not await until(func(): return down() > before):
			return "lost"
		leg += 1
		if leg < 2 and not await calls.go_on("oq_brickrow", "x:300", r):
			return "lost"
	return "won"
