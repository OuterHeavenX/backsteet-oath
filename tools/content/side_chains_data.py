#!/usr/bin/env python3
"""Adds the four side-quest chains (docs/SIDE_CHAINS.md) to game/data/*.json.

Idempotent: every entry is written by key, so running it again rewrites the same content. The data files keep
their exact formatting (json.dumps indent=1), so the diff shows only what this script adds or changes.

Usage: python3 tools/content/side_chains_data.py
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


def put_list(lst, entry, key='id'):
    """Replaces the entry with the same id in a list of dicts, or appends it."""
    out = [x for x in lst if x.get(key) != entry.get(key)]
    out.append(entry)
    return out


N = 'nico'
LINES = OD()
NPC_CHAT = OD()
CHARACTERS = OD()
ITEMS = OD()
QUESTS = OD()
BOSSES = OD()
WAVES = OD()      # room -> [wave]
EVENTS = OD()     # room -> [event]
NPCS = OD()       # room -> [npc]

# ============================================================================ The Diner War (Dot)
CHARACTERS['gil'] = OD([('name', 'Gil Vance'), ('portrait', 'gil')])
CHARACTERS['pell'] = OD([('name', 'Inspector Pell'), ('portrait', 'pell')])

LINES['diner1_offer'] = [
    ['dot', 'sad', "Hon, you seen the old Bell Mart on Brickrow Lane? It's a Brightside Grill now. Plastic menus, a jingle, and a smile that doesn't move."],
    ['dot', 'angry', "This morning my egg man and my coffee roaster both called. Brightside bought their whole run. Double price, for a year, as long as they don't sell to me."],
    [N, 'surprised', "They're starving you out."],
    ['dot', 'neutral', "Two days of stock left. Fong keeps good coffee at the noodle bar, and Mrs. Alvarez has hens on her roof. They'd sell to me. I can't leave the grill."],
    [N, 'happy', "Coffee and eggs. Dot, I'm a courier. This is literally my job."],
    ['dot', 'happy', "Then you're hired. The pay is pie."],
]
LINES['diner1_fong'] = [
    ['fong', 'neutral', "Coffee for Dot? Brightside's men came by yesterday. They wanted my beans too."],
    ['fong', 'angry', "I told them my beans are not for sale to people who say 'synergy' in my restaurant."],
    ['fong', 'happy', "One sack. Tell Dot she owes me a pie. A whole one."],
]
LINES['diner1_alvarez'] = [
    ['alvarez', 'happy', "Eggs for Dot? Mijo, my girls lay more than one old woman can eat."],
    ['alvarez', 'angry', "A man in a yellow shirt offered me fifty dollars a week for them. For my girls! I told him where to put his fifty dollars."],
    ['alvarez', 'happy', "Two dozen. Careful, some of them are still warm."],
]
LINES['diner1_return'] = [
    ['dot', 'happy', "Coffee AND eggs? Oh, I could kiss you. I won't. There's a health code."],
    ['dot', 'neutral', "This buys me a week. Brightside won't stop at suppliers, though. Men like Vance never do."],
    [N, 'neutral', "Vance?"],
    ['dot', 'neutral', "Gil Vance. Regional manager. He came in Monday, ordered nothing, and timed how long my customers waited for their food."],
]
LINES['diner2_offer'] = [
    ['dot', 'angry', "Look at this. 'LUCKY SPOON FAILED HEALTH INSPECTION. RATS IN THE PIE.' They're taping it to every lamppost."],
    ['dot', 'sad', "Half my regulars stayed home today. Brightside's street team is handing these out on Kettle Street, Brickrow Lane and at the Market Gate."],
    [N, 'angry', "Then I'll collect them. All of them."],
    ['dot', 'neutral', "Don't hurt anybody who's just holding paper, hon. Hurt the ones who swing first."],
]
LINES['diner2_return'] = [
    ['dot', 'happy', "Three stacks! That'll light my stove for a month."],
    ['dot', 'neutral', "A man in a suit left a letter while you were out. City Health Department. An Inspector Pell is coming on Friday."],
    [N, 'angry', "The flyers came first, so people believe it when he shuts you down."],
    ['dot', 'sad', "Fifty years, and I never failed an inspection. Not once."],
]
LINES['diner3_offer'] = [
    ['narrator', 'neutral', "A thin man in a beige suit is running a white glove along Dot's counter. He looks disappointed that it comes back white."],
    ['pell', 'neutral', "Inspector Pell, City Health. I have concerns, madam. Grave concerns. I'll put them in writing on Friday."],
    ['dot', 'angry', "You haven't even looked in my kitchen!"],
    ['pell', 'neutral', "I don't need to look. I have a feeling. My feelings are extremely accurate."],
    [N, 'angry', "Brightside's paying him. I'd bet my bike on it."],
    ['dot', 'neutral', "Then prove it, hon. Vance keeps an office in the back of that Bell Mart. Every franchise man keeps receipts."],
]
LINES['diner3_pell_wait'] = [['pell', 'neutral', "Friday, young man. I'll be thorough. Extremely thorough."]]
LINES['diner3_backdoor'] = [
    ['narrator', 'neutral', "Bell Mart's side door has a fresh Brightside sticker and a fresh lock. It is not a very good lock."],
    ['grays', 'angry', "Hey! Store's closed, pal. Grand opening's not till Saturday."],
    [N, 'neutral', "I'm here about the customer service."],
]
LINES['diner3_found'] = [
    ['narrator', 'neutral', "Behind a tower of laminated menus there's a filing cabinet. In the drawer marked COMMUNITY RELATIONS: an envelope."],
    [N, 'surprised', "'R. Pell. Second payment, Friday, after.' Five hundred dollars. And a receipt for the first five hundred."],
    [N, 'happy', "Brightside keeps receipts for its bribes. Thanks, corporate."],
]
LINES['diner3_pell'] = [
    ['pell', 'neutral', "Ah, the delivery boy. If you're here to plead for the diner, the time for that is—"],
    [N, 'neutral', "'R. Pell. Second payment, Friday, after.' Do you want to read the rest out loud, or should I?"],
    ['pell', 'surprised', "Where did you... that is a private document!"],
    [N, 'angry', "So is a failed inspection. Until somebody tapes it to a lamppost."],
    ['pell', 'sad', "...They said it would be easy. An old diner. They said nobody would care."],
    ['dot', 'angry', "Everybody cares, Ronald. Look around."],
    ['pell', 'sad', "I'll file a clean report. Spotless. And then I believe I'll retire. Somewhere far away. With no lampposts."],
]
LINES['diner4_offer'] = [
    ['dot', 'neutral', "Brightside's grand opening is tonight. Balloons, a man in a foam burger suit, half price on everything."],
    ['dot', 'sad', "And Gil Vance came by this afternoon. He said the Lucky Spoon was going to have 'a very busy dinner rush.' Then he winked at me."],
    [N, 'angry', "He's sending his crew. Here. Tonight."],
    ['dot', 'angry', "I'm not closing. Fifty years I never closed for a storm, and I won't close for a franchise."],
]
LINES['diner4_start'] = [
    [N, 'happy', "Then I'll take a booth. Save me a slice."],
]
LINES['diner4_rush'] = [
    ['narrator', 'neutral', "Seven o'clock. Every booth is full. Word got around about the Lucky Spoon."],
]
LINES['diner4_crash'] = [
    ['narrator', 'neutral', "The bell over the door rings. Six people in yellow Brightside polos walk in. None of them are smiling."],
    ['gil', 'happy', "Evening, folks! Gil Vance, Brightside Grill. Tonight only: everybody who walks out of here gets a free burger across the street."],
    ['gil', 'neutral', "Everybody who stays gets... the rest of the evening."],
    ['dot', 'angry', "Get out of my diner, Gil."],
    ['gil', 'happy', "Team! Help the lady close early."],
]
LINES['diner4_gil'] = [
    ['gil', 'angry', "Do you know what a franchise is, kid? It's a promise. The same burger in every town, forever. Places like this are a rounding error."],
    [N, 'angry', "This rounding error makes a great meatloaf."],
    ['gil', 'angry', "Fine. I'll close it myself."],
]
LINES['diner4_after'] = [
    ['gil', 'sad', "My... my visor. You'll be hearing from corporate."],
    ['dot', 'happy', "Tell corporate the pie's on the house. For everybody but you."],
    ['narrator', 'neutral', "By morning there's plywood back over the old Bell Mart. Someone has chalked on it: BRIGHTSIDE CLOSED. LUCKY SPOON OPEN 6 A.M."],
    ['dot', 'happy', "New on the menu, hon: the Victory Stack. Six pancakes, two of Carmen's eggs and a cup of Fong's coffee."],
    ['dot', 'happy', "And this was my jacket the day I opened, fifty years ago. It ought to see a fight. Go on, it fits you."],
]
LINES['pell_chat_1'] = [['pell', 'neutral', "I'm merely observing. Observation is the soul of inspection."]]

NPC_CHAT['pell'] = [OD([('say', 'pell_chat_1')])]

ITEMS['coffee_sack'] = OD([('name', "Fong's Coffee"), ('kind', 'key'), ('icon', 'coffee_sack'),
                           ('desc', "A sack of dark-roast beans from the noodle bar. For Dot.")])
ITEMS['egg_basket'] = OD([('name', 'Basket of Eggs'), ('kind', 'key'), ('icon', 'egg_basket'),
                          ('desc', "Two dozen eggs from Mrs. Alvarez's rooftop hens. Some still warm.")])
for k, where in [('flyer_k', 'Kettle Street'), ('flyer_b', 'Brickrow Lane'), ('flyer_g', 'the Market Gate')]:
    ITEMS[k] = OD([('name', 'Brightside Flyers'), ('kind', 'key'), ('icon', 'flyer_stack'),
                   ('desc', "'LUCKY SPOON FAILED INSPECTION.' Taken off Brightside's street team on %s." % where)])
ITEMS['pell_envelope'] = OD([('name', "Pell's Envelope"), ('kind', 'key'), ('icon', 'pell_envelope'),
                             ('desc', "'R. Pell. Second payment, Friday, after.' With a Brightside receipt for the first.")])
ITEMS['spoon_jacket'] = OD([('name', 'Lucky Spoon Jacket'), ('kind', 'gear'), ('icon', 'spoon_jacket'),
                            ('bonus', OD([('def', 3), ('hp', 15)])),
                            ('desc', "DEF +3, HP +15. Dot's jacket from opening day, fifty years ago.")])
ITEMS['victory_stack'] = OD([('name', 'Victory Stack'), ('kind', 'food'), ('price', 14), ('heal', 90),
                             ('bonus', OD([('hp', 3), ('atk', 1)])), ('icon', 'victory_stack'),
                             ('desc', "Six pancakes, two eggs and Fong's coffee. Dot's thank-you on a plate.")])

QUESTS['diner1'] = OD([
    ('name', 'The Diner War: Supply Line'), ('giver', 'dot'), ('requires', 'boss_duke & stage>=market'),
    ('desc', "A franchise, Brightside Grill, bought out the Lucky Spoon's egg and coffee suppliers."),
    ('steps', ["Get coffee from Mr. Fong at the noodle bar (Canal Market) and eggs from Mrs. Alvarez on Brickrow Lane.",
               "Take the coffee and eggs to Dot at the Lucky Spoon."]),
    ('reward', OD([('cash', 40), ('xp', 120), ('bag', ['pancakes'])])), ('reward_text', '$40, Pancake Stack, 120 XP')])
QUESTS['diner2'] = OD([
    ('name', 'The Diner War: Bad Press'), ('giver', 'dot'), ('requires', 'quest:diner1=done'),
    ('desc', "Brightside's street team is handing out flyers saying the Lucky Spoon failed a health inspection."),
    ('steps', ["Take the flyers off Brightside's street teams on Kettle Street, Brickrow Lane and at the Market Gate.",
               "Bring the flyers to Dot."]),
    ('reward', OD([('cash', 50), ('xp', 150), ('bag', ['cherry_pie'])])), ('reward_text', '$50, Cherry Pie, 150 XP')])
QUESTS['diner3'] = OD([
    ('name', 'The Diner War: The Inspector'), ('giver', 'dot'), ('requires', 'quest:diner2=done'),
    ('desc', "Health inspector Pell plans to shut the Lucky Spoon down on Friday without looking in the kitchen."),
    ('steps', ["Break into Brightside Grill's back office (the old Bell Mart on Brickrow Lane) and find proof Pell was paid.",
               "Show what you found to Inspector Pell at the Lucky Spoon."]),
    ('reward', OD([('cash', 60), ('xp', 180)])), ('reward_text', '$60, 180 XP')])
QUESTS['diner4'] = OD([
    ('name', 'The Diner War: Grand Opening'), ('giver', 'dot'), ('requires', 'quest:diner3=done'),
    ('desc', "On Brightside's opening night, Gil Vance promised Dot 'a very busy dinner rush'."),
    ('steps', ["Defend the Lucky Spoon from Brightside's crews and Gil Vance."]),
    ('reward', OD([('cash', 150), ('xp', 400), ('gear', 'spoon_jacket')])),
    ('reward_text', "$150, Lucky Spoon Jacket (DEF +3, HP +15), 400 XP. The Victory Stack joins Dot's menu.")])

BOSSES['gil'] = OD([('name', 'Gil Vance'), ('title', 'Regional Manager, Brightside Grill'), ('sprite', 'gil'),
                    ('hp', 300), ('def', 4), ('power', 1.3), ('speed', 92), ('xp', 240), ('cash', 60), ('tier', 2),
                    ('script', 'mae')])

STREET = lambda a, **kw: OD([('id', 'dogs_' + a)] + list(kw.items()))
WAVES['oq_kettle'] = [
    OD([('id', 'dn_amb'), ('at', 600), ('requires', 'quest:diner1=active & has:coffee_sack & has:egg_basket'),
        ('lock', True), ('lock_text', "Brightside's street team wants Dot's groceries!"), ('from', 'both'),
        ('say', "Brightside street team! Nice groceries. Hand 'em over!"),
        ('enemies', [STREET('brawler', name='Street Team', tier=2), STREET('flanker', name='Street Team', tier=2),
                     STREET('thrower', name='Street Team', tier=2)])]),
    OD([('id', 'fly_k'), ('at', 1150), ('requires', 'quest:diner2=active & !has:flyer_k'), ('respawn', True),
        ('say', "Free coupon, buddy? ...Hey, it's the delivery kid!"),
        ('enemies', [STREET('weapon', name='Flyer Captain', hp_mult=1.4, drops=[OD([('key', 'flyer_k')])]),
                     ['dogs_brawler', 1], ['dogs_flanker', 1]])]),
]
WAVES['oq_brickrow'] = [
    OD([('id', 'fly_b'), ('at', 700), ('requires', 'quest:diner2=active & !has:flyer_b'), ('respawn', True),
        ('say', "Brightside! Taste the brightness! ...Get him!"),
        ('enemies', [STREET('blocker', name='Flyer Captain', hp_mult=1.4, drops=[OD([('key', 'flyer_b')])]),
                     ['dogs_brawler', 1], ['dogs_thrower', 1]])]),
]
WAVES['cm_gate'] = [
    OD([('id', 'fly_g'), ('at', 1000), ('requires', 'quest:diner2=active & !has:flyer_g'), ('respawn', True),
        ('say', "Lucky Spoon? More like Yucky Spoon! ...Uh oh."),
        ('enemies', [STREET('heavy', name='Flyer Captain', hp_mult=1.3, drops=[OD([('key', 'flyer_g')])]),
                     ['dogs_flanker', 1], ['dogs_weapon', 1]])]),
]
EVENTS['oq_brickrow'] = [OD([('id', 'dn_backdoor'), ('at', 1060), ('requires', 'quest:diner3=active & !has:pell_envelope')])]
EVENTS['int_diner'] = [OD([('id', 'dn_brawl'), ('at', 0), ('requires', 'quest:diner4=active')])]
NPCS['int_diner'] = [OD([('id', 'pell'), ('x', 470), ('y', 258), ('mode', 'idle'), ('facing', -1),
                         ('requires', 'quest:diner3=active')])]



# ============================================================================ Bellwether in Colour (Kiki)
LINES['paint1_offer'] = [
    ['kiki', 'happy', "Okay, so. One wall was a warm-up. I want a wall in every district. Bellwether, in colour, end to end."],
    ['kiki', 'neutral', "First stop: Bay 2 at the Foundry Yard. Biggest blank wall in the city. Corrugated, too. The ripples will do half the shading."],
    ['kiki', 'sad', "Problem one: I need a furnace orange that doesn't fade. Hank at the canteen mixes his own for the warning stripes."],
    ['kiki', 'angry', "Problem two: the Yard Boys think every wall in the yard is theirs. They'll come at me the minute I open a can."],
    [N, 'happy', "So I get the paint, then I stand between you and the Yard Boys."],
    ['kiki', 'happy', "For about a minute. Maybe two. Art takes time, Nico."],
]
LINES['paint1_fetch'] = [
    ['hank', 'neutral', "Furnace orange? For a mural? On Bay 2?"],
    ['hank', 'happy', "...Forty years I've looked at that wall. Tell the kid to paint it loud."],
    ['hank', 'neutral', "Here. Two tins. It's the stuff we put on the crane hooks. It'll outlast the crane."],
]
LINES['paint1_start'] = [
    ['kiki', 'happy', "Furnace orange! Look at it, it's practically warm."],
    ['narrator', 'neutral', "Somewhere down the yard, a wrench rings against a pipe. Then another."],
    ['kiki', 'neutral', "That's them. Keep them off me and off the wall. If they crowd me, I stop."],
]
LINES['paint1_done'] = [
    ['kiki', 'happy', "Done. IRON HEARTS. Hank's moustache is the best thing I've ever painted."],
    [N, 'surprised', "It's... it's huge. You can probably see it from the bridge."],
    ['kiki', 'happy', "That's the point. Neon Mile next. I'll find you."],
]
LINES['paint1_wait'] = [['kiki', 'neutral', "Hank's orange first. The canteen, in the Ironworks. Then Bay 2."]]
LINES['paint1_ready'] = [['kiki', 'happy', "You got it? Meet me at Bay 2. Foundry Yard, east end. I'll bring the rollers."]]

LINES['paint2_offer'] = [
    ['kiki', 'angry', "The Saints sprayed their name over a whole wall on Arcade Row. Just SAINTS. Six letters, no idea."],
    ['kiki', 'happy', "I want to paint the Neon Mile on it. The Starlight, the skyline, a sax player. And it has to glow."],
    [N, 'neutral', "Glow like neon?"],
    ['kiki', 'happy', "Glow under UV. Marv has the lamps from the old blacklight mini-golf in the Starlight's back room."],
]
LINES['paint2_fetch'] = [
    ['marv', 'surprised', "The blacklights? From Glow Golf? Kid, nobody's asked about Glow Golf since 1991."],
    ['marv', 'happy', "Take 'em. Take all three. If anybody asks, the windmill hole was always rigged."],
]
LINES['paint2_start'] = [
    ['kiki', 'happy', "UV lamps! Oh, this is going to be so loud."],
    ['narrator', 'neutral', "A Saint drops off a fire escape, then another. One of them is still holding a spray can."],
    ['kiki', 'neutral', "Let's see them tag over THIS."],
]
LINES['paint2_done'] = [
    ['kiki', 'happy', "STARLIGHT NEVER SLEEPS. Come back after midnight. It glows."],
    [N, 'happy', "The Saints are going to hate it."],
    ['kiki', 'happy', "The Saints are going to take pictures of it. You watch."],
]
LINES['paint2_wait'] = [['kiki', 'neutral', "Marv's UV lamps. He keeps them at the Starlight. Then the tag wall on Arcade Row."]]
LINES['paint2_ready'] = [['kiki', 'happy', "Lamps? Perfect. Arcade Row, the wall with SAINTS on it. Not for long."]]

LINES['paint3_offer'] = [
    ['kiki', 'angry', "Have you seen Dock Gate? Greyline put up a sign the length of a warehouse. PRIVATE PROPERTY. On our waterfront."],
    ['kiki', 'happy', "I want to paint over it. The bay, the lighthouse, a fishing boat. In letters you can read from the water."],
    ['kiki', 'sad', "Normal paint peels off in a month down there. Salt eats it. Gus would know what doesn't peel."],
    [N, 'neutral', "Gus at the bait shop. On it."],
]
LINES['paint3_fetch'] = [
    ['gus', 'neutral', "Marine paint. Two-part, the stuff that goes on hulls. Salt laughs at regular paint."],
    ['gus', 'happy', "Over Greyline's sign, you say? I'll throw in a brush. And tell her to put a red boat in. Mine was red."],
]
LINES['paint3_start'] = [
    ['kiki', 'happy', "Hull paint. It smells like a dock and it's never coming off. Perfect."],
    ['narrator', 'neutral', "The warehouse doors slide open. Gray Jackets file out in step, batons out."],
    ['kiki', 'neutral', "They're drilled. They'll come in pairs. Don't let them reach the scaffold."],
]
LINES['paint3_done'] = [
    ['kiki', 'happy', "BELLWETHER ISN'T FOR SALE. And Gus's red boat, right in the middle."],
    [N, 'happy', "Greyline will have to look at it every morning."],
    ['kiki', 'happy', "So will everyone on the water. One wall left. The one underground."],
]
LINES['paint3_wait'] = [['kiki', 'neutral', "Marine paint from Gus at the bait shop. Then Greyline's sign at Dock Gate."]]
LINES['paint3_ready'] = [['kiki', 'happy', "Hull paint? Dock Gate, the big Greyline sign. Let's give them a view."]]

LINES['paint4_offer'] = [
    ['kiki', 'neutral', "Last one. Kessler Street Station. The bay with the CLOSED sign. Nobody's seen a train down there in fifty years."],
    ['kiki', 'sad', "I want to paint the train coming out of the tunnel, like it never stopped. But I've never seen one. Not a real one."],
    [N, 'neutral', "Otis has. He worked that line for forty years."],
    ['kiki', 'happy', "Then I need whatever Otis has. A photo. A drawing. Anything."],
]
LINES['paint4_fetch'] = [
    ['otis', 'surprised', "A mural of the old Line 4? Down here?"],
    ['otis', 'sad', "This is me in '62, on my first morning. Car 4. Look at that paint. Maroon and cream, like a good suit."],
    ['otis', 'happy', "Tell your friend to paint me waving. I always waved. Folks liked it."],
]
LINES['paint4_start'] = [
    ['kiki', 'happy', "Is that Otis? Look at his little cap! Okay. Okay, I can do this."],
    ['narrator', 'neutral', "Down the tunnel, shovels scrape on concrete. The Moles don't like light, and Kiki brought a lot of it."],
    ['kiki', 'neutral', "Last wall, Nico. Make it count."],
]
LINES['paint4_done'] = [
    ['narrator', 'neutral', "Otis comes down the platform slowly. He stands in front of the wall for a long time."],
    ['otis', 'happy', "STILL RUNNING. Ha. Look at that. She's even got the brass on the headlamps right."],
    ['kiki', 'happy', "Four districts, four walls. Bellwether, in colour. I couldn't have held a single street without you."],
    ['kiki', 'happy', "Here. My painting jacket. Every colour in this city is on it somewhere. You earned the sleeves."],
]
LINES['paint4_wait'] = [['kiki', 'neutral', "Something from Otis. He's at Kessler Street Station, on the platform. Then the CLOSED bay."]]
LINES['paint4_ready'] = [['kiki', 'happy', "A photo of the real Line 4? Kessler Street, the CLOSED bay. I'll meet you down there."]]
LINES['paint_wall_back'] = [['kiki', 'neutral', "Okay, take two. Keep them off me this time, yeah?"]]

ITEMS['furnace_orange'] = OD([('name', 'Furnace Orange'), ('kind', 'key'), ('icon', 'paint_tins'),
                              ('desc', "Two tins of Hank's crane-hook paint. For Kiki's wall at Bay 2.")])
ITEMS['uv_lamps'] = OD([('name', 'UV Lamps'), ('kind', 'key'), ('icon', 'uv_lamps'),
                        ('desc', "Three blacklights from Glow Golf (1984-1991). For Kiki's wall on Arcade Row.")])
ITEMS['marine_paint'] = OD([('name', 'Marine Paint'), ('kind', 'key'), ('icon', 'marine_paint'),
                            ('desc', "Two-part hull paint from Gus. Salt-proof. For Greyline's sign at Dock Gate.")])
ITEMS['line_photo'] = OD([('name', "Otis's Photo"), ('kind', 'key'), ('icon', 'line_photo'),
                          ('desc', "Otis in 1962, on Car 4 of the Line 4. Maroon and cream. He is waving.")])
ITEMS['paint_jacket'] = OD([('name', "Kiki's Paint Jacket"), ('kind', 'gear'), ('icon', 'paint_jacket'),
                            ('bonus', OD([('atk', 2), ('def', 2), ('agi', 1)])),
                            ('desc', "ATK +2, DEF +2, AGI +1. Every colour in Bellwether is on it somewhere.")])

PAINT = [
    # qid, name, requires, fetch giver, item, where to get it, wall room, wall text, reward
    ('paint1', 'Bellwether in Colour: Iron Hearts', 'quest:mural=done & boss_otto', 'Hank', 'Furnace Orange',
     "Hank's canteen in the Ironworks", 'Bay 2 at the Foundry Yard', 'Yard Boys', (70, 200)),
    ('paint2', 'Bellwether in Colour: Never Sleeps', 'quest:paint1=done & boss_jett', 'Marv', 'UV lamps',
     "the Starlight Arcade", "the Saints' tag wall on Arcade Row", 'Neon Saints', (90, 260)),
    ('paint3', "Bellwether in Colour: Not For Sale", 'quest:paint2=done & boss_sabine', 'Gus', 'marine paint',
     'the bait shop', "Greyline's sign at Dock Gate", 'Gray Jackets', (110, 320)),
    ('paint4', 'Bellwether in Colour: Still Running', 'quest:paint3=done & boss_kowal', 'Otis', 'a photo of the old line',
     'Kessler St. Station', 'the CLOSED bay at Kessler St. Station', 'Moles', (160, 450)),
]
for qid, name, req, who, item, where, wall, crew, (cash, xp) in PAINT:
    rw = OD([('cash', cash), ('xp', xp)])
    rt = '$%d, %d XP' % (cash, xp)
    if qid == 'paint4':
        rw['gear'] = 'paint_jacket'
        rt = "$%d, Kiki's Paint Jacket (ATK +2, DEF +2, AGI +1), %d XP" % (cash, xp)
    QUESTS[qid] = OD([
        ('name', name), ('giver', 'kiki'), ('requires', req),
        ('desc', "Kiki wants a wall in every district. This one: %s." % wall),
        ('steps', ["Get %s from %s at %s." % (item, who, where),
                   "Meet Kiki at %s and hold off the %s while she paints." % (wall, crew)]),
        ('reward', rw), ('reward_text', rt)])

# The walls (tools/art2/env/murals_chain.py): Kiki meets Nico there once he has the paint.
EVENTS['iy_foundry'] = [OD([('id', 'pt_wall1'), ('at', 1100), ('requires', 'quest:paint1=step1')])]
EVENTS['nm_arcade'] = [OD([('id', 'pt_wall2'), ('at', 960), ('requires', 'quest:paint2=step1')])]
EVENTS['fr_dockgate'] = [OD([('id', 'pt_wall3'), ('at', 700), ('requires', 'quest:paint3=step1')])]
EVENTS['ul_station'] = [OD([('id', 'pt_wall4'), ('at', 600), ('requires', 'quest:paint4=step1')])]


CREDITS = [("Gil Vance - regional manager, Brightside Grill", "Dot Kessler - Lucky Spoon Diner"),
           ("Inspector Pell - City Health (retired)", "Gil Vance - regional manager, Brightside Grill")]


# ============================================================================ apply
def apply_dialogue():
    d = load('dialogue')
    for k, v in LINES.items():
        d['lines'][k] = v
    for k, v in NPC_CHAT.items():
        d['npc'][k] = v
    save('dialogue', d)


def apply_characters():
    c = load('characters')
    after = 'diner_regular'
    for k, v in CHARACTERS.items():
        c['characters'] = insert_after(c['characters'], after, k, v)
        after = k
    save('characters', c)


def apply_items():
    d = load('items')
    I = d['items']
    after = 'rosie_mixtape'
    for k, v in ITEMS.items():
        if v['kind'] == 'food':
            I = insert_after(I, 'empanada', k, v)
            continue
        I = insert_after(I, after, k, v)
        after = k
    d['items'] = I
    save('items', d)


def apply_quests():
    d = load('quests')
    Q = d['quests']
    after = 'courier'
    for k, v in QUESTS.items():
        Q = insert_after(Q, after, k, v)
        after = k
    d['quests'] = Q
    save('quests', d)


def apply_enemies():
    e = load('enemies')
    after = 'tess'
    for k, v in BOSSES.items():
        e['bosses'] = insert_after(e['bosses'], after, k, v)
        after = k
    save('enemies', e, trailing_nl=True)


DINER_OLD = ('"diner":    {"name": "Lucky Spoon Diner", "keeper": "dot", "kind": "food", "stock": ["coffee", "pancakes", '
             '"milkshake", "cherry_pie", "club_sandwich", "meatloaf"], "greet": "Sit anywhere, hon. What\'ll it be?"},')
DINER_NEW = ('"diner":    {"name": "Lucky Spoon Diner", "keeper": "dot", "kind": "food", "stock": ["coffee", "pancakes", '
             '"milkshake", "cherry_pie", "club_sandwich", "meatloaf", "victory_stack"], "greet": "Sit anywhere, hon. '
             'What\'ll it be?",\n                 "stock_if": {"victory_stack": "quest:diner4=done"}},')


def apply_shops():
    """shops.json is laid out by hand, so the diner's line is edited as text to keep that layout."""
    path = os.path.join(DATA, 'shops.json')
    with open(path) as f:
        s = f.read()
    if DINER_NEW not in s:
        assert DINER_OLD in s, 'the diner line in shops.json changed; update side_chains_data.py'
        s = s.replace(DINER_OLD, DINER_NEW)
        with open(path, 'w') as f:
            f.write(s)
    json.loads(s)


def apply_encounters():
    e = load('encounters')
    E = e['rooms']
    for rid, waves in WAVES.items():
        r = E.setdefault(rid, OD())
        lst = r.get('waves', [])
        for w in waves:
            lst = put_list(lst, w)
        r['waves'] = lst
    for rid, evs in EVENTS.items():
        r = E.setdefault(rid, OD())
        lst = r.get('events', [])
        for v in evs:
            lst = put_list(lst, v)
        r['events'] = lst
    for rid, npcs in NPCS.items():
        r = E.setdefault(rid, OD())
        lst = r.get('npcs', [])
        for n in npcs:
            lst = put_list(lst, n)
        r['npcs'] = lst
    save('encounters', e)


def apply_story():
    s = load('story')
    cast = s['credits']
    for line, after in CREDITS:
        if line in cast:
            cast.remove(line)
        i = cast.index(after) + 1 if after in cast else len(cast)
        cast.insert(i, line)
    save('story', s)


if __name__ == '__main__':
    apply_dialogue()
    apply_characters()
    apply_items()
    apply_quests()
    apply_enemies()
    apply_shops()
    apply_encounters()
    apply_story()
    print('side chain data applied')
