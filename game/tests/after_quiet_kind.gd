extends CallKind
## For the tests: a call of any kind in which nothing happens. One man stands there; it ends when the test says so (`says` = "won" or "lost")
## or when he is down.

var says := ""

func dress(_r: Node) -> void:
	put("dogs_brawler", Vector2(float(row.at) + 130.0, 270), {"hold": true})

func play() -> String:
	await until(func(): return says != "" or standing().is_empty())
	return says if says != "" else "won"

func care() -> Array:
	return ["QUIET", 1]
