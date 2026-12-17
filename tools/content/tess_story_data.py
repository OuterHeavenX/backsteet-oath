#!/usr/bin/env python3
"""Adds Tess Navarro's story (docs/TESS_STORY.md) to game/data/*.json.

Idempotent: every entry is written by key, so running it again rewrites the same content. The data files keep
their exact formatting (json.dumps indent=1), so the diff shows only what this script adds or changes.

Usage: python3 tools/content/tess_story_data.py
"""
import collections
import json
import os

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
DATA = os.path.join(ROOT, 'game', 'data')
OD = collections.OrderedDict


def load(name):
    with open(os.path.join(DATA, name + '.json')) as f:
        return json.load(f, object_pairs_hook=OD)


def save(name, d, trailing_nl=False):
    s = json.dumps(d, indent=1)
    with open(os.path.join(DATA, name + '.json'), 'w') as f:
        f.write(s + ('\n' if trailing_nl else ''))


def insert_after(od, after_key, key, value):
    """Puts key right after after_key (or replaces it in place if present)."""
    if key in od:
        od[key] = value
        return od
    out = OD()
    for k, v in od.items():
        out[k] = v
        if k == after_key:
            out[key] = value
    if key not in out:
        out[key] = value
    return out


# ============================================================================ dialogue
N, T, R = 'nico', 'tess', 'tess_radio'
LINES = OD()

# --- Act I: the reunion (Chain Dogs at her shutters) ---------------------------------------------------------------
LINES['tess_reunion_pre'] = [
    ['dogs', 'angry', "Number four on the list. Rosie's Records. You want the left window or the right?"],
    ['dogs', 'happy', "Shame. They had all the good tapes in here."],
    [N, 'neutral', "Put the bricks down, fellas."],
    ['dogs', 'angry', "It's the delivery clown again! Get him!"],
]
LINES['tess_reunion'] = [
    ['narrator', 'neutral', "The shutter on Rosie's Records rattles up. Someone is standing in the doorway with a baseball bat."],
    [T, 'angry', "I had them."],
    [N, 'surprised', "Tess?"],
    [T, 'neutral', "Nico Vale. Back from the dead. Did the city run out of sidewalk?"],
    [N, 'sad', "I heard about your mom. I'm so sorry, Tess."],
    [T, 'sad', "You heard. Great. Everybody heard. Some people even came to the funeral."],
    [N, 'sad', "...I know."],
    [T, 'neutral', "That was the fourth crew this month. The Chain Dogs carry a list now. Windows to break, in order. I'm on it."],
    [N, 'angry', "Who writes a list for breaking windows?"],
    [T, 'neutral', "Somebody who wants Kettle Street empty. Ask Duke Brannigan. You're good at asking questions two years late."],
    [N, 'neutral', "I came back for Eli. He's missing."],
    [T, 'neutral', "Mara's been looking for four days. Quinn Garage, east on Brickrow Lane. You still remember where things are, right?"],
    [T, 'angry', "The shop's open, by the way. That doesn't mean you're invited."],
    ['narrator', 'neutral', "She lets the shutter down halfway. Then she thinks better of it and leaves it up."],
]
LINES['tess_reunion_late'] = [
    ['narrator', 'neutral', "Someone is sweeping broken glass outside Rosie's Records. The shutter is up for the first time in weeks."],
    [T, 'surprised', "...Nico Vale. They said you were back. I said nobody's that dumb."],
    [N, 'sad', "I heard about your mom. I'm so sorry, Tess."],
    [T, 'sad', "You heard. Great. Everybody heard. Some people even came to the funeral."],
    [T, 'neutral', "Greyline wants this shop. They've been paying gangs to break windows until people sell. I don't sell."],
    [T, 'angry', "The shop's open, by the way. That doesn't mean you're invited."],
]
LINES['duke_list'] = [
    ['duke', 'sad', "And... here. The list. Gray-coat guy gave it to me. Windows to bust, in order. I wasn't gonna finish it. Probably."],
    ['narrator', 'neutral', "A greasy sheet of paper. Twelve Kettle Street addresses. At the top, circled twice: ROSIE'S RECORDS. 'Empty by the first. G.C.'"],
    [N, 'angry', "...Tess."],
]
LINES['tess_list'] = [
    [T, 'neutral', "I said you weren't invited."],
    [N, 'neutral', "Duke had this on him. You're at the top."],
    ['narrator', 'neutral', "Tess reads the list twice. Her jaw tightens."],
    [T, 'angry', "'Empty by the first.' That's eleven days."],
    [T, 'sad', "Mom had a stroke in January. At the funeral a Greyline lawyer shook my hand, said how sorry he was, and gave me a deed. Mom 'sold' them the shop in December."],
    [N, 'surprised', "Rosie would never sell this place."],
    [T, 'angry', "Rosie couldn't hold a pen in December. I came home to bury her and I never left. I'm fighting it in court with a borrowed lawyer and a lot of coffee."],
    [T, 'neutral', "And at night I do the show. Kettle Street After Dark, 1620 on your AM dial, midnight to three. Mostly records. Mostly people calling in to say who got scared off their block today."],
    [N, 'happy', "You always wanted to be on the radio."],
    [T, 'neutral', "I wanted to be on a real one. This one's held together with tape and spite."],
    [T, 'neutral', "Funny thing. Somebody paid Mom's bills for two years. Money orders from the city, no name. She called them her secret admirer."],
    [N, 'sad', "...Huh."],
    [T, 'neutral', "Anyway. A caller saw Wharf Rats carry a courier satchel into the Canal Market. If that's Eli's, start there. Bus stop's out front."],
    [T, 'sad', "And... thanks. For the list. I mean it. I'm just bad at saying things to you."],
]
LINES['tess_radio_1'] = [
    ['narrator', 'neutral', "That night, a fish-stall radio on the canal is tuned to 1620 AM."],
    [R, 'neutral', "This is Kettle Street After Dark. It's 12:40, the Lucky Spoon's pie is still a crime, and somebody threw the Pike sisters into the canal today."],
    [R, 'happy', "Caller from the Ironworks says the Yard Boys guard Switch House 4 like there's a bank in it. Night shift, you didn't hear that from me."],
    [R, 'neutral', "This next one goes out to a delivery boy who's two years late. You know who you are. Everybody knows who you are. Stop being weird about it."],
    [N, 'happy', "...I'm not being weird about it."],
    ['narrator', 'neutral', "He listens to the whole song anyway."],
]
LINES['tess_radio_2'] = [
    ['narrator', 'neutral', "A radio on the foreman's desk is tuned to 1620 AM, fading in and out."],
    [R, 'sad', "...sorry about the static, night owls. My transmitter's last good tube is dying, and the only shop that stocks them is Sparky's TV on the Neon Mile."],
    [R, 'angry', "Sparky says the Neon Saints walked in Monday and took every tube he had. Who steals radio tubes? Somebody who doesn't want you hearing this show, that's who."],
    [R, 'neutral', "So tomorrow I'm going to the Marquee Strip to ask nicely. With a bat. If this is the last broadcast for a while: lock your doors, Kettle Street, and look after each other."],
    [N, 'angry', "Tess, no..."],
]

# --- Act II: the Neon Mile ------------------------------------------------------------------------------------------
LINES['tess_neon_pre'] = [
    ['saints', 'happy', "Lady, the tubes are gone. The man paid for all of them."],
    [T, 'angry', "Then I'll pay for one. Or I'll take one. I'm flexible."],
    ['saints', 'angry', "Get her!"],
    [N, 'angry', "Hey! She said she's flexible!"],
    [T, 'surprised', "Nico?! Of course. Of course it's you."],
]
LINES['tess_neon'] = [
    [T, 'neutral', "I had them."],
    [N, 'happy', "You always have them."],
    [T, 'neutral', "Sparky's tubes went to the Saints' 'money room'. Wherever that is."],
    [N, 'neutral', "The back room of the Starlight Arcade. I'm going there anyway. I'll bring you one."],
    [T, 'angry', "No. Don't do that."],
    [N, 'surprised', "Do what?"],
    [T, 'angry', "That. Show up, fix the thing, be the hero of Kettle Street for a weekend. Then one morning you're on a bus and nobody knows why."],
    [N, 'sad', "Tess, it's complicated."],
    [T, 'angry', "It's a BUS, Nico. It has a schedule. It's the least complicated thing in Bellwether."],
    [N, 'sad', "I can't tell you. Not yet."],
    [T, 'sad', "...Then don't bring me anything."],
    ['narrator', 'neutral', "She walks off toward the River Line stop with the bat over her shoulder. She doesn't look back. She almost does."],
]
LINES['tess_tube_found'] = [
    ['narrator', 'neutral', "Behind the counting table: a crate of radio tubes, still in Sparky's boxes. One is tagged in marker: HOLD FOR NAVARRO, KETTLE ST."],
    [N, 'neutral', "She said don't bring her anything."],
    [N, 'happy', "She didn't say don't bring her ONE thing."],
]
LINES['tess_tube_found_plain'] = [
    ['narrator', 'neutral', "Behind the counting table: a crate of radio tubes, still in Sparky's boxes. One is tagged in marker: HOLD FOR NAVARRO, KETTLE ST."],
    [N, 'neutral', "Navarro. Rosie's Records. That's Tess's."],
]
LINES['tess_go'] = [
    ['mara', 'neutral', "One more thing. You've had a radio tube in your pocket since the Neon Mile, and you keep touching it like it's a lucky coin."],
    [N, 'surprised', "It's for Tess."],
    ['mara', 'happy', "I know who it's for. Go. Rosie's is next door. I need an hour with this tow truck anyway."],
    ['mara', 'neutral', "And Nico? Tell her. Whatever it is you never told anybody. Tell her."],
]

# --- Act III: the roof ----------------------------------------------------------------------------------------------
LINES['tess_roof_shop'] = [
    [T, 'neutral', "I told you not to bring me anything."],
    [N, 'neutral', "It's not anything. It's an 833A. It had your name on it."],
    ['narrator', 'neutral', "Tess turns the tube over in her hands for a long time."],
    [T, 'sad', "...Help me put it in. The transmitter's up on the roof."],
]
LINES['tess_roof_shop_plain'] = [
    [T, 'surprised', "Is that an 833A? Sparky's been out of those for weeks."],
    [N, 'neutral', "It had your name on it. Literally. In marker."],
    ['narrator', 'neutral', "Tess turns the tube over in her hands for a long time."],
    [T, 'sad', "...Help me put it in. The transmitter's up on the roof."],
]
LINES['tess_roof'] = [
    ['narrator', 'neutral', "Rosie's roof. A tangle of antenna wire, two lawn chairs, a coffee can of Rosie's old cigarette butts. Bellwether all lit up."],
    ['narrator', 'neutral', "The new tube glows orange. The meter needle swings over and stays."],
    [T, 'happy', "We're live. Well. We could be. Give me a minute."],
    [T, 'neutral', "Say what you came to say, Nico. Mom always said you looked like a kid holding a frog behind his back."],
    [N, 'sad', "The night before the bus, Rook came to Benny's."],
    [T, 'surprised', "Victor Rook?"],
    [N, 'sad', "He'd bought up your mom's debts. All of them. The loans, the back taxes, the tab at the bank. He said get on the bus alone, keep walking, tell nobody, and he'd tear it all up."],
    [N, 'sad', "Take you with me, or tell you why, and Rosie loses the shop by Friday."],
    [T, 'angry', "And you just... believed him."],
    [N, 'angry', "He taught me to fight, Tess. I knew exactly what he'd do."],
    [T, 'sad', "So you got on the 6:15 alone. And I stood at that bus stop with two suitcases until 7:30."],
    [N, 'sad', "I watched you from the back window. All the way to the bridge."],
    ['narrator', 'neutral', "For a while there is just the hum of the transmitter."],
    [T, 'sad', "The money orders. That was you."],
    [N, 'neutral', "Every month. I deliver things. It's kind of my whole deal."],
    [T, 'angry', "You should have told me. I would have... I don't know what I would have done. Hit him with a bat."],
    [N, 'happy', "That's why I didn't tell you."],
    [T, 'sad', "He took the shop anyway. Forged the deed the week she died. You gave up everything and he took it anyway."],
    [N, 'angry', "Then I'm taking it back."],
    [T, 'neutral', "We. We're taking it back."],
    ['narrator', 'neutral', "She leans into his shoulder. Neither of them says anything about it. Below, Kettle Street turns its lights off one window at a time."],
    [T, 'happy', "Here. Mom's mixtape. 'Songs for Fighting the Landlord.' She'd want it to go somewhere loud."],
    ['narrator', 'neutral', "Got Rosie's Mixtape (TEC +2, AGI +1)."],
    [T, 'neutral', "Go get Eli. I've got a show to do. Tonight I read Greyline's name on the air until somebody makes me stop."],
    [N, 'surprised', "That makes you a target."],
    [T, 'happy', "Nico. I've been a target since January. Now I'm a loud one."],
]
LINES['tess_radio_3'] = [
    ['narrator', 'neutral', "Midnight. Every radio on Kettle Street is tuned to 1620 AM."],
    [R, 'angry', "Good evening, Bellwether. Tonight's show is sponsored by Greyline Development, who forge dead women's signatures so you don't have to."],
    [R, 'neutral', "If they sent you a letter, call me. If they broke your window, call me. If you're scared, call me anyway. I'm up till three."],
]

# --- Act III: the raid ----------------------------------------------------------------------------------------------
LINES['kowal_deed'] = [
    ['narrator', 'neutral', "Nico goes through the deeds. Rail Street. Velvet Street. The Hendersons. And one address he knows by heart."],
    ['narrator', 'neutral', "ROSIE'S RECORDS, 41 KETTLE STREET. Signed: Rosalind Navarro. Dated February 9th. Three weeks after her funeral."],
    [N, 'angry', "She signed it from the grave. That's proof."],
]
LINES['tess_mayday'] = [
    ['narrator', 'neutral', "Kowal's foreman radio squawks on its hook. Someone has turned it to 1620 AM."],
    [R, 'angry', "...still with me, Kettle Street? There are Gray Jackets outside my door and one of them has a crowbar. They want me off the air."],
    [R, 'angry', "I'm not going off the air. If anybody's listening, I could really use..."],
    ['narrator', 'neutral', "A crash. Then static."],
    [N, 'angry', "TESS!"],
    ['kowal', 'neutral', "Ladder's at the east end, bus stop's on the bridge. Go, topsider. I'll still be retired when you get back."],
]
LINES['tess_raid_pre'] = [
    ['mott', 'angry', "Vale. Last time you got lucky in a garage. Tonight there's no Mara with a wrench."],
    ['narrator', 'neutral', "Records crunch under his boots. Through the booth window, Tess is still talking into her microphone."],
    [R, 'angry', "...that's Sergeant Mott of Greyline Security, Kettle Street. Tall, ugly, stepping on my mother's jazz records."],
    ['mott', 'angry', "Somebody cut that wire!"],
    [N, 'angry', "Somebody try."],
]
LINES['tess_raid_after'] = [
    [T, 'surprised', "You came back. From... where were you?"],
    [N, 'neutral', "Under the river. Long story. I brought you something."],
    ['narrator', 'neutral', "Nico hands her the deed."],
    [T, 'surprised', "February 9th. Mom died on January 17th."],
    [T, 'sad', "She signed it three weeks after she died."],
    [N, 'happy', "Your mom was tough. Not that tough."],
    [T, 'happy', "Ha... Nico, that's terrible. That's the best terrible thing anybody's ever said to me."],
    [T, 'neutral', "This is proof. Real proof. And if they forged this one..."],
    [N, 'angry', "They forged all of them. Rook's at the Floodgate warehouse. Jett's crew is meeting me at the bridge. It won't be enough."],
    [T, 'happy', "Then let's get you more."],
    ['narrator', 'neutral', "She flips a switch. The ON AIR bulb lights up red."],
    [R, 'angry', "Kettle Street. Canal Market. Ironworks. Neon Mile. This is Tess Navarro. Greyline just sent men to shut this station down, and a delivery boy sent them home."],
    [R, 'angry', "Tonight he's going to Floodgate Bridge to end this. He shouldn't have to go alone. Nobody fights alone. You know where to be."],
    [N, 'surprised', "Where did you hear that?"],
    [T, 'happy', "You used to mumble it in your sleep on the school bus. Go. I'll keep playing records until you're back."],
]
LINES['alliance_tess'] = [
    ['jett', 'happy', "Delivery Boy! Your girl on the radio said Kettle Street needs everybody at Floodgate Bridge. So. Here's everybody."],
    [N, 'neutral', "That's... two guys."],
    ['jett', 'happy', "Two VERY committed guys. Plus..."],
    ['lou', 'angry', "Plus us. Rook's people stiffed us on the satchel money. Then they kicked over our fish."],
    ['rhea', 'angry', "Nobody kicks over our fish."],
    ['duke', 'happy', "And the Chain Dogs! Well. Me. The pups are grounded. Their moms heard the radio too."],
    [N, 'happy', "Okay. Nobody fights alone."],
    ['jett', 'surprised', "That's what she said on the air! Is that... the Backstreet Oath? Man, I haven't heard that since Benny's junior league."],
    [N, 'angry', "Rook taught it to us. Time somebody reminded him. Here they come!"],
]

# --- Ending ---------------------------------------------------------------------------------------------------------
LINES['ending_card_tess'] = [
    [T, 'happy', "Tess Navarro won Rosie's Records back with a deed signed by a woman three weeks dead. Kettle Street After Dark still runs midnight to three on 1620 AM."],
]
LINES['ending_diner_tess'] = [
    [T, 'neutral', "Three. Somebody's got to keep an eye on you three."],
    ['mara', 'surprised', "...Oh. OH. Finally."],
]
LINES['tess_epilogue'] = [
    ['narrator', 'neutral', "6:14 the next morning. Kettle Street is quiet, and every window on it is still in one piece."],
    [T, 'neutral', "You know what time it is."],
    [N, 'neutral', "6:14."],
    [T, 'neutral', "The 6:15 still runs. Every morning. I checked. A lot."],
    ['narrator', 'neutral', "Down the street, the River Line bus turns the corner. Right on time, for once."],
    [N, 'neutral', "There's a radio school in the city. You could still go. I'd carry the suitcases."],
    [T, 'happy', "I went, Nico. I graduated. Second in my class. The first guy was a jerk."],
    [T, 'neutral', "I don't need the city. I've got a station. A shop. A whole street that calls in at three in the morning to tell me their cat came home."],
    ['narrator', 'neutral', "The bus hisses to a stop and the doors fold open. The driver looks at them over his glasses. 'Getting on?'"],
    [N, 'happy', "No, thanks. We live here."],
    ['narrator', 'neutral', "The bus pulls away. Nobody waves at it."],
    [T, 'happy', "Come on, delivery boy. The shop opens at nine and you're sorting the jazz section."],
    [N, 'happy', "I don't know anything about jazz."],
    [T, 'happy', "I know. It's going to be great."],
]

# --- Tess, in her shop, between scenes ------------------------------------------------------------------------------
LINES['tess_chat_1'] = [[T, 'neutral', "Browsing's free. Talking to me isn't. Go find Eli."]]
LINES['tess_chat_2'] = [[T, 'neutral', "Market's that way, delivery boy. The bus stop is right out front. You remember buses. You're great at buses."]]
LINES['tess_chat_3'] = [[T, 'neutral', "Rook's name keeps coming up on the phone lines. People are scared of him in a way they were never scared of Duke."]]
LINES['tess_chat_4'] = [[T, 'happy', "I'm on at midnight. If I say your name on the air, it's a total coincidence."]]
LINES['tess_chat_5'] = [[T, 'happy', "I play our song every night at three. Nobody else knows it's our song. Well. Now you do."]]
LINES['tess_records_locked'] = [[N, 'neutral', "The shutter's down. Somebody's moving around inside."]]

NPC_TESS = [
    OD([('if', 'boss_rook'), ('say', 'tess_chat_5')]),
    OD([('if', 'tess_roof_done'), ('say', 'tess_chat_4')]),
    OD([('if', 'stage>=ironworks'), ('say', 'tess_chat_3')]),
    OD([('if', 'tess_list_done'), ('say', 'tess_chat_2')]),
    OD([('say', 'tess_chat_1')]),
]


def apply_dialogue():
    d = load('dialogue')
    L = d['lines']
    for k, v in LINES.items():
        L[k] = v
    L.pop('tess_raid_street', None)    # an early draft's line, now the street wave's shout
    d['npc']['tess'] = NPC_TESS
    save('dialogue', d)


# ============================================================================ story
STAGES = [('tess_list', 'chain_dogs'), ('tess_roof', 'return_home'), ('tess_raid', 'underline')]
OBJECTIVES = {
    'tess_list': "Show Tess the Chain Dogs' window list at Rosie's Records on Kettle Street.",
    'tess_roof': "Take the transmitter tube to Tess at Rosie's Records on Kettle Street, next to Brickrow Lane.",
    'tess_raid': "Gray Jackets are raiding Tess's station! Take the bus from Floodgate Bridge to Kettle Street.",
}
DETAILS = {
    'tess_list': "Rosie's Records is on Kettle Street, between the laundromat and the apartments. Duke's list has it at the top.",
    'tess_roof': "Mara is fixing the tow truck. Rosie's Records is one street west of the garage. The transmitter is on the roof.",
    'tess_raid': "Climb the service ladder at the east end of the vault to Floodgate Bridge and take the bus home. Rosie's Records is on Kettle Street.",
}
NOTES = OD([
    ('tess', "Tess Navarro is back on Kettle Street, running Rosie's Records and a late-night radio show. She has not forgiven Nico for the 6:15."),
    ('tess_deed_claim', "Greyline says Rosie Navarro sold them her shop in December. Rosie couldn't hold a pen in December."),
    ('tess_truth', "Two years ago Rook bought Rosie's debts and made Nico leave town alone, or Rosie would lose the shop."),
    ('tess_deed', "Rosie's 'signature' on Greyline's deed is dated three weeks after her funeral. Tess has it now."),
])


def apply_story():
    s = load('story')
    order = list(s['order'])
    for st, after in STAGES:
        if st not in order:
            order.insert(order.index(after) + 1, st)
    s['order'] = order
    for k, v in OBJECTIVES.items():
        prev = dict(STAGES)[k]
        s['objectives'] = insert_after(s['objectives'], prev, k, v)
    for k, v in DETAILS.items():
        s['details'] = insert_after(s['details'], dict(STAGES)[k], k, v)
    for k, v in NOTES.items():
        s['notes'][k] = v
    cast = s['credits']
    line = "Tess Navarro - Kettle Street After Dark, 1620 AM"
    if line not in cast:
        i = cast.index("Mara Quinn - mechanic, genius (her words)") + 1
        cast.insert(i, line)
    save('story', s)


# ============================================================================ characters, items, enemies
def apply_characters():
    c = load('characters')
    ch = c['characters']
    c['characters'] = insert_after(ch, 'mara', 'tess', OD([('name', 'Tess Navarro'), ('portrait', 'tess')]))
    c['characters'] = insert_after(c['characters'], 'tess', 'tess_radio',
                                   OD([('name', 'Tess (1620 AM)'), ('portrait', 'tess')]))
    save('characters', c)


ITEMS = OD([
    ('window_list', OD([('name', "Duke's Window List"), ('kind', 'key'), ('icon', 'window_list'),
                        ('desc', "Twelve Kettle Street addresses to smash, in order. Rosie's Records is circled at the top.")])),
    ('transmitter_tube', OD([('name', '833A Transmitter Tube'), ('kind', 'key'), ('icon', 'transmitter_tube'),
                             ('desc', "From Sparky's stolen stock. Tagged: HOLD FOR NAVARRO, KETTLE ST.")])),
    ('rosie_deed', OD([('name', "Greyline's Deed to Rosie's"), ('kind', 'key'), ('icon', 'rosie_deed'),
                       ('desc', "Signed 'Rosalind Navarro', February 9th. She died on January 17th.")])),
    ('rosie_mixtape', OD([('name', "Rosie's Mixtape"), ('kind', 'gear'), ('icon', 'rosie_mixtape'),
                          ('bonus', OD([('tec', 2), ('agi', 1)])),
                          ('desc', "TEC +2, AGI +1. 'Songs for Fighting the Landlord', in Rosie's handwriting.")])),
])


def apply_items():
    d = load('items')
    I = d['items']
    after = 'eviction_notice'
    for k, v in ITEMS.items():
        I = insert_after(I, after, k, v)
        after = k
    d['items'] = I
    save('items', d)


def apply_enemies():
    e = load('enemies')
    B = e['bosses']
    e['bosses'] = insert_after(B, 'mae', 'tess', OD([
        ('name', 'Tess Navarro'), ('title', 'Kettle Street After Dark'), ('sprite', 'tess'), ('hp', 300), ('def', 4),
        ('power', 1.2), ('speed', 104), ('xp', 0), ('cash', 0), ('tier', 3), ('script', 'mae'), ('ally_only', True)]))
    save('enemies', e, trailing_nl=True)


# ============================================================================ rooms and encounters
ROOMS = OD([
    ('int_records', OD([
        ('name', "Rosie's Records"), ('district', 'old_quarter'), ('kind', 'interior'), ('width', 640),
        ('theme', 'records_interior'), ('music', 'safe_hub'), ('walk', [232, 344]), ('safe', True),
        ('facades', [OD([('x', 0), ('w', 640), ('kind', 'records_interior')])]),
        ('ground', [OD([('x', 0), ('w', 640), ('style', 'wood_floor')])]),
        ('doors', [OD([('id', 'roof'), ('x', 588), ('to', 'oq_roof'), ('spawn', 'south'), ('label', 'Stairs to the roof'),
                       ('requires', 'tess_roof_done'),
                       ('locked_text', "Tess's apartment and the roof are up there. Not without an invitation.")])]),
        ('exits', OD([('south', OD([('to', 'oq_kettle'), ('spawn', 'door:records'), ('x0', 40), ('x1', 130)]))])),
        ('props', [OD([('type', 'counter_shop'), ('x', 400), ('y', 262)])]),
    ])),
    ('oq_roof', OD([
        ('name', "Rosie's Roof"), ('district', 'old_quarter'), ('kind', 'interior'), ('width', 640),
        ('theme', 'roof_night'), ('music', 'safe_hub'), ('walk', [262, 344]), ('safe', True),
        ('facades', [OD([('x', 0), ('w', 640), ('kind', 'roof_night')])]),
        ('ground', [OD([('x', 0), ('w', 640), ('style', 'rooftop')])]),
        ('doors', []),
        ('exits', OD([('south', OD([('to', 'int_records'), ('spawn', 'door:roof'), ('x0', 40), ('x1', 130)]))])),
        ('props', []),
    ])),
])


def apply_rooms():
    r = load('rooms')
    R = r['rooms']
    k = R['oq_kettle']
    doors = [d for d in k['doors'] if d.get('id') != 'records']
    doors.append(OD([('id', 'records'), ('x', 1030), ('to', 'int_records'), ('spawn', 'south'), ('label', "Rosie's Records"),
                     ('requires', 'tess_met'), ('locked_text', "The shutter's down. Somebody's moving around inside.")]))
    k['doors'] = doors
    after = 'int_bait'
    for rid, rd in ROOMS.items():
        R = insert_after(R, after, rid, rd)
        after = rid
    r['rooms'] = R
    save('rooms', r)


GRAYS5 = lambda a, **kw: OD([('id', 'grays_' + a), ('tier', 5)] + list(kw.items()))


def apply_encounters():
    e = load('encounters')
    E = e['rooms']
    # Kettle Street: the reunion replaces the old k0 street wave (the same two Chain Dogs, now at her shutters)
    kt = E['oq_kettle']
    kt['waves'] = [w for w in kt['waves'] if w.get('id') not in ('k0', 'tr1', 'tr2')]
    kt['waves'] += [
        OD([('id', 'tr1'), ('at', 560), ('requires', 'stage==tess_raid'), ('lock', True),
            ('lock_text', "Gray Jackets all over Kettle Street!"), ('from', 'both'), ('say', "That's Vale! The sergeant said nobody gets inside!"),
            ('enemies', [GRAYS5('brawler'), GRAYS5('flanker'), GRAYS5('thrower'), GRAYS5('blocker')])]),
        OD([('id', 'tr2'), ('at', 900), ('requires', 'stage==tess_raid'), ('lock', True),
            ('lock_text', "They're guarding Rosie's door!"), ('from', 'both'),
            ('enemies', [GRAYS5('weapon'), GRAYS5('brawler'), GRAYS5('heavy'), GRAYS5('flanker')])]),
    ]
    kt['events'] = [v for v in kt['events'] if v.get('id') != 'tess_reunion']
    kt['events'].append(OD([('id', 'tess_reunion'), ('at', 940), ('requires', 'intro_done & !tess_met')]))
    # Rosie's Records
    E = insert_after(E, 'int_bait', 'int_records', OD([
        ('npcs', [OD([('id', 'tess'), ('x', 400), ('y', 246), ('mode', 'behind_counter'), ('facing', 1),
                      ('requires', 'tess_met & !stage==tess_raid')])]),
        ('events', [OD([('id', 'tess_list'), ('at', 0), ('requires', 'stage==tess_list')]),
                    OD([('id', 'tess_roof'), ('at', 0), ('requires', 'stage==tess_roof')]),
                    OD([('id', 'tess_raid'), ('at', 0), ('requires', 'stage==tess_raid')])]),
    ]))
    E = insert_after(E, 'int_records', 'oq_roof', OD([('npcs', []), ('events', [])]))
    # The Marquee Strip: Tess at Sparky's
    mq = E['nm_marquee']
    ev = [v for v in mq.get('events', []) if v.get('id') != 'tess_neon']
    ev.append(OD([('id', 'tess_neon'), ('at', 760), ('requires', 'stage==neon & tess_met & !tess_neon_done')]))
    mq['events'] = ev
    e['rooms'] = E
    save('encounters', e)


if __name__ == '__main__':
    apply_dialogue()
    apply_story()
    apply_characters()
    apply_items()
    apply_enemies()
    apply_rooms()
    apply_encounters()
    print('tess story data applied')
