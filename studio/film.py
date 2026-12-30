"""python film.py   puts the descriptions of newly graded rooms into ../film/film.json"""
import glob, json, os
# From far to near, where the usual order would draw a farther layer after a nearer one: the soft edges of the nearer one would show a thin dark line. Found with order.py.
ORDER = {'rove-tall': 'bg mid c1 fg c2 c3 c4', 'rove-wide': 'bg mid c1 fg c2 c3 c4', 'wind-tall': 'bg c1 mid fg top', 'wind-wide': 'bg c1 mid fg top', 'card-tall': 'bg mid c3 c1 c2 fg', 'card-wide': 'bg mid c3 c1 c2 fg', 'spin-tall': 'bg c2 top c1 mid c3 c4 c5 c6 fg', 'spin-wide': 'bg c2 top c1 mid c3 c4 c5 c6 fg', 'hall-tall': 'bg c1 mid c3 fg c4 top', 'hall-wide': 'bg c4 c1 top mid c3 fg'}
# The page draws every layer a little nearer than the one before it, so layers that touch do not flicker. Where that lets something stand in front of what should cover it, a layer gets its own step here. Found with leads.py.
LEAD = {'hall-tall': {'c4': 2, 'top': 4}}
ALL = '../film/film.json'
o = json.load(open(ALL)) if os.path.exists(ALL) else {}
o.update({os.path.basename(f)[:-5]: json.load(open(f)) for f in glob.glob('../film/*-*.json')}); o = dict(sorted(o.items()))       # a room that was not graded again keeps its description
for k, v in ORDER.items():
    if k in o: v = v.split(); o[k]['layers'].sort(key=lambda l: v.index(l['id']) if l['id'] in v else 99)
for v in o.values():
    for l in v['layers']: l.pop('lead', 0)
for k, v in LEAD.items():
    for l in o.get(k, {}).get('layers', []):
        if l['id'] in v: l['lead'] = v[l['id']]
json.dump(o, open(ALL, 'w'), separators=(',', ':')); print(len(o), 'rooms', list(o))
