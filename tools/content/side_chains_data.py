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
    """Replaces the entry with the same id in a list of dicts (in place), or appends it."""
    out = [entry if x.get(key) == entry.get(key) else x for x in lst]
    if entry not in out:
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

# The walls (tools/scenery/kit/murals.py): Kiki meets Nico there once he has the paint.
EVENTS['iy_foundry'] = [OD([('id', 'pt_wall1'), ('at', 1100), ('requires', 'quest:paint1=step1')])]
EVENTS['nm_arcade'] = [OD([('id', 'pt_wall2'), ('at', 960), ('requires', 'quest:paint2=step1')])]
EVENTS['fr_dockgate'] = [OD([('id', 'pt_wall3'), ('at', 700), ('requires', 'quest:paint3=step1')])]
EVENTS['ul_station'] = [OD([('id', 'pt_wall4'), ('at', 600), ('requires', 'quest:paint4=step1')])]

# ============================================================================ The Last Run (Otis)
LINES['train1_offer'] = [
    ['otis', 'neutral', "Heard something from up top. Greyline's sending a scrap crew for Number 9 on Friday. Last train on the line. She's been sitting in the vault siding since '79."],
    ['otis', 'sad', "Forty years I rode her. I'd like to take her out once more before they cut her up. Kessler Street to Floodgate and back. One last run."],
    [N, 'surprised', "Does she still run?"],
    ['otis', 'neutral', "She'll run. She won't move an inch without her dead man's handle, though. And a Mole called Digger Vos swings it round Tunnel 3 like a club."],
    [N, 'happy', "Then I'll take it off him."],
]
LINES['train1_wait'] = [['otis', 'neutral', "Digger Vos. Big fella, out in Tunnel 3, past the work cart. Brass handle, about yay long."]]
LINES['train1_return'] = [
    ['otis', 'happy', "That's her handle. See the shine on the grip? That's my thumb. Forty years of it."],
    ['otis', 'neutral', "Next problem's juice. The third rail's been dead since they shut the line. Let me think on it. Here, for your trouble."],
]
LINES['train2_offer'] = [
    ['otis', 'neutral', "The rail's fed from Switch House 4, up the Ironworks spur. Somebody's got to throw the breaker for this line."],
    ['otis', 'sad', "Trouble is, I never knew their panels. Gus might. They kept him tied up in that switch house for two days. He'll have read every label in the room."],
    [N, 'neutral', "I'll ask Gus."],
]
LINES['train2_wait0'] = [['otis', 'neutral', "Ask Gus at the bait shop which breaker feeds Line 4. Then it's up to Switch House 4."]]
LINES['train2_gus'] = [
    ['gus', 'surprised', "The switch house? Two days I stared at that panel. I could draw it for you."],
    ['gus', 'neutral', "Line 4's the big lever at the back. 4-C. Red handle, painted over twice. Somebody chalked a skull on it."],
    ['gus', 'angry', "And watch yourself. Yard Boys have been in there stripping copper since Otto went down. They'll fight you for it."],
]
LINES['train2_wait1'] = [['otis', 'neutral', "Breaker 4-C, Gus says? Switch House 4, off the Ironworks spur."]]
LINES['train2_switch'] = [
    ['narrator', 'neutral', "Somebody's peeled the casing off half the panels. Coils of stripped copper are stacked by the door."],
    ['narrator', 'neutral', "A Yard Boy looks up from the wire. Then four more do."],
    [N, 'angry', "That copper runs a train. Put it down."],
]
LINES['train2_breaker'] = [
    ['narrator', 'neutral', "Breaker 4-C takes both hands. It goes over with a bang, and somewhere far under the city, something starts to hum."],
    [N, 'happy', "Line 4's live. Better tell Otis."],
]
LINES['train2_return'] = [
    ['otis', 'happy', "I felt it come on. Hand on the platform rail, and there she was, humming. Like an old dog hearing the car pull up."],
    ['otis', 'neutral', "Now somebody's got to walk the line. Fifty years of junk between here and the vault, and I'm not as quick as I was."],
]
LINES['train3_offer'] = [
    ['otis', 'neutral', "I want to walk Tunnel 3 end to end before I put a train on it. Check every switch, every tie."],
    ['otis', 'sad', "The Moles won't like it. And I'm seventy-eight, Nico. If they come at me, I won't be much use."],
    [N, 'neutral', "Stay close. I'll handle the Moles."],
]
LINES['train3_start'] = [['otis', 'happy', "Right behind you. Not so fast, now."]]
LINES['train3_walk'] = [['otis', 'neutral', "Keep going. East end of the tunnel, by the vault siding."]]
LINES['train3_moles1'] = [['otis', 'surprised', "Headlamps! Up on the walkway!"]]
LINES['train3_moles2'] = [['otis', 'angry', "There's a tie across the track here. Keep them off me while I shift it."]]
LINES['train3_moles3'] = [['otis', 'neutral', "That'll be the last of them. Moles never did know when to quit."]]
LINES['train3_fail'] = [['otis', 'sad', "Ow. All right, all right, that's enough walking for one day. I'll be on the platform when you want to try again."]]
LINES['train3_left'] = [['otis', 'sad', "You went on without me? I'll head back to the platform. Come find me."]]
LINES['train3_done'] = [
    ['otis', 'happy', "There. Clear track, Kessler Street to the vault. And there she is, in the siding. Number 9."],
    ['narrator', 'neutral', "Three maroon cars under fifty years of dust. The cab lamp is cracked. Otis puts his hand flat on her nose."],
    ['otis', 'neutral', "Friday the scrappers come. So we ride before Friday. Meet me on the platform when you're ready."],
]
LINES['train4_offer'] = [
    ['otis', 'happy', "She's dusted off, handle in, juice on. Number 9, ready at the platform."],
    ['otis', 'neutral', "One more thing. Greyline heard. They sent their last crew down to cut her up early. A fella called Rail Dog Lutz and his boys."],
    [N, 'angry', "Then they can buy a ticket."],
    ['otis', 'happy', "Ha! Tickets, please. All aboard?"],
]
LINES['train4_again'] = [['otis', 'neutral', "She's still warm. Want to try her again?"]]
LINES['train4_depart'] = [['otis', 'happy', "All aboard! Mind the gap!"]]
LINES['train4_board'] = [
    ['narrator', 'neutral', "Number 9 jerks, groans, and rolls. The tunnel lamps start sliding past the windows."],
    ['otis', 'happy', "She's moving! Fifty years, and she's moving!"],
    ['narrator', 'neutral', "Behind you, a gangway door bangs open."],
]
LINES['train4_car2'] = [['otis', 'angry', "That's Lutz's crew, coming up from the back! Keep them out of my cab!"]]
LINES['train4_lutz'] = [
    ['lutz', 'neutral', "Old man. I've got a work order says this train is scrap by morning."],
    [N, 'angry', "Your work order's on the wrong train."],
    ['lutz', 'happy', "Funny. I'll put that on your headstone."],
]
LINES['train4_done'] = [
    ['narrator', 'neutral', "Number 9 comes out of the tunnel into Kessler Street with her horn going the whole way."],
    ['otis', 'happy', "Kessler Street! End of the line! Mind the gap!"],
    ['otis', 'sad', "That's it. That's my last run. Thank you, son. I mean it."],
    ['otis', 'happy', "Here. My motorman's gloves. Forty years on that handle. They'll hold anything you grab."],
    ['otis', 'neutral', "And Greyline can keep their scrap order. Number 9 stays right here. Any night you want to ride, she's ready."],
]
LINES['night_offer'] = [['otis', 'neutral', "Night run? Greyline's leftovers still try to jump her in the tunnel. Pays a little, and the view's free."]]
LINES['night_depart'] = [['otis', 'happy', "All aboard!"]]
LINES['night_done'] = [['otis', 'happy', "Another one in the book. Here's your cut."]]
LINES['otis_train'] = [['otis', 'happy', "Number 9's on the platform every night. I polish the handle in the mornings. Habit."]]
NPC_CHAT['otis'] = [OD([('if', 'quest:train4=done'), ('say', 'otis_train')]),
                    OD([('if', 'quest:punch=done'), ('say', 'otis_post')]),
                    OD([('if', 'boss_kowal'), ('say', 'otis_kowal')]), OD([('say', 'otis_chat')])]

CHARACTERS['lutz'] = OD([('name', 'Rail Dog Lutz'), ('portrait', 'lutz')])

ITEMS['deadman_handle'] = OD([('name', "Dead Man's Handle"), ('kind', 'key'), ('icon', 'deadman_handle'),
                              ('desc', "Number 9's brass control handle. Worn bright where Otis's thumb sat for forty years.")])
ITEMS['motorman_gloves'] = OD([('name', "Motorman's Gloves"), ('kind', 'gear'), ('icon', 'motorman_gloves'),
                               ('bonus', OD([('atk', 3), ('agi', 1)])),
                               ('desc', "ATK +3, AGI +1. Otis's gloves, shaped by forty years on the handle.")])

TRAIN = [
    ('train1', "The Last Run: Dead Man's Handle", 'quest:punch=done',
     "Number 9 won't move without her dead man's handle, and a Mole called Digger Vos has it.",
     ["Take the dead man's handle from Digger Vos in Service Tunnel 3.",
      "Bring the handle to Otis at Kessler St. Station."], (90, 260)),
    ('train2', 'The Last Run: Juice', 'quest:train1=done',
     "Line 4's third rail is fed from Switch House 4, and somebody has to throw the breaker.",
     ["Ask Gus at the bait shop which breaker feeds Line 4.",
      "Clear the copper thieves out of Switch House 4 and throw breaker 4-C.",
      "Tell Otis the line is live."], (110, 300)),
    ('train3', 'The Last Run: Walk the Line', 'quest:train2=done',
     "Otis wants to walk Service Tunnel 3 end to end before he puts a train on it.",
     ["Walk Otis east through Service Tunnel 3 to the vault siding. Keep him on his feet."], (120, 340)),
    ('train4', 'The Last Run', 'quest:train3=done',
     "One last run for Number 9 before Greyline's scrap crew gets to her.",
     ["Ride Number 9 with Otis and fight Greyline's last crew through all three cars."], (200, 520)),
]
for qid, name, req, desc, steps, (cash, xp) in TRAIN:
    rw = OD([('cash', cash), ('xp', xp)])
    rt = '$%d, %d XP' % (cash, xp)
    if qid == 'train4':
        rw['gear'] = 'motorman_gloves'
        rt = "$%d, Otis's Motorman's Gloves (ATK +3, AGI +1), %d XP" % (cash, xp)
    QUESTS[qid] = OD([('name', name), ('giver', 'otis'), ('requires', req), ('desc', desc),
                      ('steps', steps), ('reward', rw), ('reward_text', rt)])

BOSSES['lutz'] = OD([('name', 'Rail Dog Lutz'), ('title', "Greyline's Last Crew"), ('sprite', 'lutz'),
                     ('hp', 460), ('def', 6), ('power', 1.5), ('speed', 76), ('xp', 420), ('cash', 100),
                     ('tier', 5), ('script', 'heavy')])

WAVES['ul_tunnel'] = [OD([
    ('id', 'tr_vos'), ('at', 1320), ('requires', "quest:train1=active & !has:deadman_handle"), ('respawn', True),
    ('lock', True), ('lock_text', "Digger Vos swings a brass handle like a club!"),
    ('enemies', [OD([('id', 'moles_heavy'), ('name', 'Digger Vos'), ('hp_mult', 1.8),
                     ('drops', [OD([('key', 'deadman_handle')])])]),
                 ['moles_brawler', 1], ['moles_weapon', 1]])])]
EVENTS['int_switch'] = [OD([('id', 'tr_switch'), ('at', 0), ('requires', 'quest:train2=step1')])]
EVENTS['ul_tunnel'] = [OD([('id', 'tr_walk%d' % i), ('at', at), ('requires', 'quest:train3=active')])
                       for i, at in ((1, 420), (2, 1000), (3, 1480))] + \
                      [OD([('id', 'tr_end'), ('at', 1800), ('requires', 'quest:train3=active')])]
# While Otis walks the line he is an escort beside Nico, so the platform Otis steps aside.
NPCS['ul_station'] = [OD([('id', 'otis'), ('x', 430), ('y', 232), ('mode', 'idle'), ('requires', 'stage>=floodgate'),
                          ('hide_if', 'quest:train3=active')])]

# Number 9 (tools/scenery/rooms/ul_train.py): a scene-only room, entered from Otis's platform and never by an exit.
ROOMS = OD()
ROOMS['ul_train'] = OD([
    ('name', 'Number 9'), ('district', 'underline'), ('kind', 'exterior'), ('width', 1440), ('theme', 'underline'),
    ('music', 'underline'), ('ambient', 'industrial_loop'), ('scene', True), ('walk', [218, 344]),
    ('facades', [OD([('x', 480 * i), ('w', 480), ('kind', 'train_car'), ('car', i + 1)]) for i in range(3)]),
    ('ground', [OD([('x', 0), ('w', 1440), ('style', 'train_floor')])]),
    ('doors', []), ('exits', OD()), ('props', [])])

# ============================================================================ Cold Cases (Officer Price)
LINES['case1_offer'] = [
    ['price', 'neutral', "Nico. Sit down a minute. I've been going through Rook's ledger, the copy Eli made."],
    ['price', 'sad', "Twenty years of payments. Most of them I can't touch. But three land in the same week as cases I never closed."],
    ['price', 'neutral', "First one: the fish hall fire at the Canal Market, '04. Nobody hurt, thank God, but forty stalls gone overnight. Arson, I always said. Nobody would talk."],
    ['price', 'happy', "People talk to you. Mr. Fong, Sal and old Mr. Hollis were all there that night. Ask them what they saw."],
    [N, 'neutral', "And if they saw something?"],
    ['price', 'neutral', "Then you bring it to me, and this time I write it down properly."],
]
LINES['case1_wait'] = [['price', 'neutral', "Mr. Fong at the noodle bar, Sal on the Canal Walk, Mr. Hollis at the bookshop. All three, then come back."]]
LINES['case1_fong'] = [
    ['fong', 'sad', "The fish hall? I was closing the noodle cart across the canal. A gray car, no lights, parked by the loading door an hour before."],
    ['fong', 'angry', "I told the officer then. He didn't write it down. He didn't even take out his pen."],
]
LINES['case1_sal'] = [
    ['sal', 'neutral', "I was on the boat that night. A man in a good coat came out of the hall, and five minutes later, smoke."],
    ['sal', 'angry', "He didn't run. He walked. Like a man leaving a restaurant."],
]
LINES['case1_hollis'] = [
    ['hollis', 'neutral', "The week before the fire, a gentleman came round offering every stallholder money to sell. Very polite. He smelled of roses."],
    ['hollis', 'sad', "Nobody sold. Then the hall burned, and they all sold."],
]
LINES['case1_return'] = [
    ['price', 'surprised', "A gray car. A man in a good coat. Somebody buying up stalls the week before, smelling of roses."],
    ['price', 'angry', "And Rook's ledger has a payment that same week. 'For the garden.' That's all it says. For the garden."],
    ['price', 'neutral', "That's one. There are two more. Here, for your time."],
]
LINES['case2_offer'] = [
    ['price', 'neutral', "Second case. Ray Dukes, foreman at the Ironworks. He disappeared in '09, a week before the union vote."],
    ['price', 'sad', "His wife said he'd never just leave. The company said he took a job out of state. The vote failed."],
    ['price', 'neutral', "Same week in the ledger: 'For the garden.' Somebody cleared out his locker. The old crew lockers ended up in crates on the Rail Spur."],
]
LINES['case2_wait'] = [['price', 'neutral', "The crates on the Rail Spur, out by the pipe stack. Ray's locker tag has his name stamped on it."]]
LINES['case2_wait1'] = [['price', 'neutral', "His locker tag? Good. Hank at the canteen worked under Ray for years. Ask him."]]
LINES['case2_hank'] = [
    ['hank', 'sad', "Ray Dukes. Best foreman this yard ever had. He gave me this the night before he went missing."],
    ['hank', 'neutral', "Said if anything happened, give it to somebody honest. Took fifteen years for somebody honest to ask. Here. I never opened it."],
]
LINES['case2_return'] = [
    ['price', 'neutral', "'A man named Fell came to see me. Says Greyline will make it worth my while if the vote fails. I told him where to put his roses.'"],
    ['price', 'angry', "Fell. There it is. A name."],
    ['price', 'sad', "Ray never came home. I'm going to find out why. Thank you, Nico."],
]
LINES['case3_offer'] = [
    ['price', 'neutral', "One more before I go knocking. A witness in the fish hall case, Lena Ortiz, was run down on the Neon Mile in '05."],
    ['price', 'angry', "Hit and run. The car was never found. But the Saints run a chop crew behind Arcade Row, and they keep books. They always have."],
    ['price', 'neutral', "Find their logbook for spring '05. Their boss keeps it on him."],
]
LINES['case3_wait'] = [['price', 'neutral', "The Saints' chop crew, behind Arcade Row. Their boss carries the logbook."]]
LINES['case3_chop'] = [
    ['narrator', 'neutral', "Saints come out of the alley behind the arcade with crowbars and a car door between them. The big one has a ledger tucked under one arm."],
    [N, 'neutral', "I need that book."],
]
LINES['case3_return'] = [
    ['price', 'surprised', "'Gray sedan, front end smashed. Paid in full by A. Fell. Crush it.' They wrote it down. Of course they wrote it down."],
    ['price', 'neutral', "Ambrose Fell. Greyline's 'community liaison', back when Greyline pretended to be a neighbour. Grows roses at a big house uptown."],
    ['price', 'angry', "And on Thursdays his car still comes down to Dock Gate. I'll need you there."],
]
LINES['case4_offer'] = [
    ['price', 'neutral', "Thursday. Fell's car comes down to Dock Gate with a driver and a couple of Rook's old Gray Jackets."],
    ['price', 'sad', "I can't make an arrest on Greyline property without backup, and the backup I'd get still takes Greyline's Christmas envelopes."],
    ['price', 'neutral', "Get to him. Get him talking. Whatever happens after that is your call. You've earned that much."],
]
LINES['case4_wait'] = [['price', 'neutral', "Dock Gate. Fell's car. Be careful, Nico."]]
LINES['case4_arrive'] = [
    ['narrator', 'neutral', "A man in a cream suit is waiting by the warehouse fence, snipping dead heads off a potted rose. His driver can't be far."],
    ['fell', 'neutral', "Ah. The boy from the diner. Victor spoke about you. Not kindly."],
    ['fell', 'happy', "Gentlemen, would you? I'd rather not get any on the suit."],
]
LINES['case4_fell'] = [
    ['fell', 'angry', "Twenty years I kept this city tidy. Prune the weak branches and the rest grows straight. That's all a garden is."],
    [N, 'angry', "Ray Dukes wasn't a branch."],
    ['fell', 'neutral', "Everyone's a branch, boy."],
]
LINES['case4_beaten'] = [
    ['fell', 'sad', "Enough. Enough! You've made your point."],
    ['fell', 'neutral', "Let's be civilised. There's six hundred dollars in the car. Cash. Take it and walk away, and nobody needs to know you were here."],
]
LINES['case4_arrest'] = [
    ['narrator', 'neutral', "Price is already walking up from the gate. She must have followed the car the whole way."],
    ['price', 'neutral', "Ambrose Fell. You're under arrest for Ray Dukes and Lena Ortiz, and I'll think of a few more on the drive."],
    ['fell', 'happy', "You think I'm the top of anything, Officer? The people I answered to don't live down here. They live uptown."],
    ['price', 'neutral', "Then I'll go uptown. Nico, take this. My old coat. It's been in my locker since I made sergeant. You've earned it."],
]
LINES['case4_tess'] = [
    [N, 'neutral', "No deal. Everything in that car goes to the radio."],
    ['fell', 'surprised', "The radio? You can't put that on the radio!"],
    ['fell', 'angry', "You think I'm the top of anything? The people I answered to live uptown. Good luck with them."],
    ['narrator', 'neutral', "Fell leaves the files and runs for the gate. That night, Tess reads every page on air."],
    ['tess', 'neutral', "This is the late show. Pour a coffee, Bellwether. This one's long, and every word of it is true."],
    ['narrator', 'neutral', "In the morning there's a coat waiting for you at the Lucky Spoon, with a note in Price's handwriting: 'Good call.'"],
]
LINES['case4_money'] = [
    ['narrator', 'neutral', "The envelope is thick. Fell smiles like a man who has done this before."],
    ['fell', 'happy', "Sensible boy. The people I answer to live uptown, you know. They could use sensible boys."],
    ['narrator', 'neutral', "His car pulls out through the gate. Somewhere across town, Price is waiting in a booth at the Lucky Spoon."],
]
LINES['price_diner'] = [['price', 'happy', "The coffee here is terrible and I love it. Sit down a minute, Nico."]]
LINES['price_arrest'] = [['price', 'neutral', "Fell isn't talking yet. He will. Ray's wife came by the station yesterday. She brought me a pie."]]
LINES['price_tess'] = [['price', 'neutral', "Fell left town the morning after Tess's show. But everybody heard. That counts for something."]]
LINES['price_paid'] = [['price', 'sad', "I heard Fell's car left Dock Gate in one piece. I'm sure you had your reasons."]]
NPC_CHAT['price'] = [OD([('if', 'fell_arrested'), ('say', 'price_arrest')]), OD([('if', 'fell_exposed'), ('say', 'price_tess')]),
                     OD([('if', 'fell_paid'), ('say', 'price_paid')]), OD([('if', 'game_complete'), ('say', 'price_diner')]),
                     OD([('say', 'price_wait')])]

CHARACTERS['fell'] = OD([('name', 'Ambrose Fell'), ('portrait', 'fell')])

ITEMS['locker_tag'] = OD([('name', "Ray Dukes's Locker Tag"), ('kind', 'key'), ('icon', 'locker_tag'),
                          ('desc', "A brass tag stamped R. DUKES - FOREMAN - 114. Found in a crate on the Rail Spur.")])
ITEMS['dukes_letter'] = OD([('name', "Ray's Letter"), ('kind', 'key'), ('icon', 'dukes_letter'),
                            ('desc', "A sealed envelope Ray Dukes left with Hank in '09. For somebody honest.")])
ITEMS['chop_logbook'] = OD([('name', 'Chop Shop Logbook'), ('kind', 'key'), ('icon', 'chop_logbook'),
                            ('desc', "The Saints' chop crew logbook, spring '05. Every car, every buyer, in pencil.")])
ITEMS['price_coat'] = OD([('name', "Price's Trench Coat"), ('kind', 'gear'), ('icon', 'price_coat'),
                          ('bonus', OD([('def', 3), ('agi', 1)])),
                          ('desc', "DEF +3, AGI +1. Officer Price's old coat. The pockets still have a notebook in them.")])

CASES = [
    ('case1', 'Cold Cases: The Fish Hall Fire', 'game_complete',
     "Rook's ledger paid someone the week the Canal Market fish hall burned in '04. Price never closed the case.",
     ["Ask the witnesses about the fire: Mr. Fong, Sal and Mr. Hollis.",
      "Bring what they told you to Officer Price at the Lucky Spoon."], (120, 400)),
    ('case2', 'Cold Cases: The Foreman', 'quest:case1=done',
     "Ironworks foreman Ray Dukes disappeared in '09, a week before the union vote.",
     ["Search the crates on the Rail Spur for Ray Dukes's locker tag.",
      "Ask Hank at the canteen about Ray Dukes.",
      "Bring the tag and Ray's letter to Price."], (140, 450)),
    ('case3', 'Cold Cases: Hit and Run', 'quest:case2=done',
     "Lena Ortiz, a witness in the fish hall case, was run down on the Neon Mile in '05. The car was never found.",
     ["Take the logbook from the Saints' chop crew behind Arcade Row.",
      "Bring the logbook to Price."], (160, 500)),
    ('case4', 'Cold Cases: The Gardener', 'quest:case3=done',
     "Three cases, one name: Ambrose Fell, Greyline's old community liaison. His car comes to Dock Gate on Thursdays.",
     ["Find Ambrose Fell at Dock Gate and decide what happens to him."], (150, 700)),
]
for qid, name, req, desc, steps, (cash, xp) in CASES:
    rt = '$%d, %d XP' % (cash, xp)
    if qid == 'case4':
        rt += ", and whatever you choose"
    QUESTS[qid] = OD([('name', name), ('giver', 'price'), ('requires', req), ('desc', desc), ('steps', steps),
                      ('reward', OD([('cash', cash), ('xp', xp)])), ('reward_text', rt)])

BOSSES['fell'] = OD([('name', 'Ambrose Fell'), ('title', 'The Gardener'), ('sprite', 'fell'), ('hp', 520), ('def', 7),
                     ('power', 1.6), ('speed', 88), ('xp', 600), ('cash', 0), ('tier', 6), ('script', 'mae')])

# After the ending Price takes a booth at the Lucky Spoon.
NPCS['int_diner'] = [OD([('id', 'price'), ('x', 600), ('y', 258), ('mode', 'idle'), ('facing', -1),
                         ('requires', 'game_complete')])]
EVENTS['nm_arcade'] = EVENTS.get('nm_arcade', []) + [OD([('id', 'cc_chop'), ('at', 700),
                                                         ('requires', 'quest:case3=active & !has:chop_logbook')])]
EVENTS['fr_dockgate'] = EVENTS.get('fr_dockgate', []) + [OD([('id', 'cc_fell'), ('at', 520), ('requires', 'quest:case4=active')])]
PROP_CONTENTS = OD()
PROP_CONTENTS['iy_spur'] = OD([('4', OD([('key', 'locker_tag'), ('requires', 'quest:case2=active & !has:locker_tag')]))])


CREDITS = [("Gil Vance - regional manager, Brightside Grill", "Dot Kessler - Lucky Spoon Diner"),
           ("Inspector Pell - City Health (retired)", "Gil Vance - regional manager, Brightside Grill"),
           ("Rail Dog Lutz - Greyline's last crew", "Inspector Pell - City Health (retired)"),
           ("Ambrose Fell - the Gardener", "Rail Dog Lutz - Greyline's last crew")]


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
    for rid, pc in PROP_CONTENTS.items():
        r = E.setdefault(rid, OD())
        cur = r.get('prop_contents', OD())
        for k, v in pc.items():
            cur[k] = v
        r['prop_contents'] = cur
    save('encounters', e)


def apply_rooms():
    """New rooms go in after the room they hang off; an existing entry keeps its art fields (facades and so on
    are rewritten here too, since gen_env2 reads them from rooms.json)."""
    r = load('rooms')
    after = 'ul_vault'
    for k, v in ROOMS.items():
        r['rooms'] = insert_after(r['rooms'], after, k, v)
        after = k
    save('rooms', r)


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
    apply_rooms()
    apply_story()
    print('side chain data applied')
