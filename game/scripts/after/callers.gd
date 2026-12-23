extends AfterPart
## THE STORY, second file (see story.gd): the two who call. One says nothing and taps with his fingers: the drummer, from the first card
## without words to the breakfast table (ah_drum1 to ah_drum8, ah_home, ah_line3). The other one is a stationmaster, every evening at
## 6:15: the telephone in the winding house, what lies in each station, the hatch, Arthur, his bench, Ticket No. 1. Same data, same
## book: it says so in root().

func root() -> String:
	return "story"

## The service has opened a station and its guardian has said his last word: what the story has to add there.
func station_opened(_room: Node, _where: String) -> void:
	pass
