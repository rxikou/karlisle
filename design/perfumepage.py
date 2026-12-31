"""Writes the perfume page mockups, docs/mockup/home/perfume-<name>.html, one layout for all six.   python perfumepage.py
Pictures come from `python pictures.py perfume`. Names, notes and stories live in homepage.py and layouts.py; only the text below is new."""
import layouts as Y, parts
P,H,L,STORY=Y.P,Y.H,Y.L,Y.STORY
# what you smell first, next and last, then the label: heading and text
MORE={'ilocos':(('Rum','Dark and sweet, with a quick burn.'),('Tobacco leaf','Dry golden leaf with a touch of honey.'),('Vanilla','Whole pods, more wood than sugar.'),'Dunes on the label','The waves climb slowly and fall away steeply, the way wind shapes sand on the Ilocos coast.'),
'elemi':(('Pink pepper','Bright and dry, with a small bite.'),('Manila elemi','Fresh resin, somewhere between lemon and pine.'),('Incense','Cool smoke that stays in your scarf.'),'Resin on the label','Upright waves of bark. Two of them swell into drops of resin, and the rest flow round them.'),
'ylang-sunrise':(('Sea salt','Cool and clean, like the air before you see the water.'),('Ylang-ylang','A rich yellow flower, sweet and a little spicy.'),('Coconut','Soft and creamy, close to the skin.'),'A sunrise on the label','The waves fan out from one point, like petals opening or the sun coming up.'),
'burgos-st':(('Wet pavement','Rain on stone that is still warm.'),('Leather','Worn, dark and slightly sweet.'),('Smoke','A struck match, then a thin thread of it.'),'Rain on the label','Slanting waves of rain bend round one puddle, with a few loose drops.'),
'dalayap':(('Dalayap zest','Sharp and fragrant, brighter than lemon.'),('Green leaf','A leaf torn in half, sap and all.'),('Vetiver','Dry roots and clean earth.'),'A leaf on the label','The waves rise from a centre line, like the veins of a dalayap leaf.'),
'saresa':(('Saresa berry','Soft and sweet, a little like cotton candy.'),('Brown sugar','Toasted, with a hint of caramel.'),('Musk','Clean, warm skin.'),'Berries on the label','The waves close into rings, like a handful of ripe berries seen from above.')}
WHEN=('The first minutes','The next few hours','Into the evening')
ALT={'ilocos':('on rippled sand, with a tall dune behind it','on sand, with wind blowing off a dune','from above, with tobacco leaves and vanilla pods on sand','on dark wood beside a glass of rum'),
'elemi':('with bark behind it','among bark, resin and pink peppercorns','from above, with resin, bark and pink peppercorns','up close, beside pale lumps of resin'),
'ylang-sunrise':('on a rock in still water at sunrise','and its reflection, with ylang-ylang and coconut','from above, with ylang-ylang flowers, coconut and sea salt','up close, beside a ylang-ylang flower and sea salt'),
'burgos-st':('on wet cobblestones at night','in the rain, with street lamps behind it','from above, with leather and fallen leaves on wet stones','up close, with raindrops on the cap and glass'),
'dalayap':('with water splashing across it and limes in the air','with water rising around it','from above, with limes, slices and leaves','up close, beside half a lime'),
'saresa':('behind berries, leaves and brown sugar','among berries, a white flower and brown sugar','from above, with berries from green to red','up close, beside opened berries')}
F='home.html'
for i,(s,n,d,c,l) in enumerate(P):
    m=MORE[s]; add=f'<button class="btn" data-add="{n}" data-price="5900" data-img="{s}">Add to bag</button>'
    assert sorted(x[0].lower() for x in m[:3])==sorted(x.strip().lower() for x in d.split(',')),s   # the three notes must match the ones on the home page
    pic=lambda k,w,h,lazy=True: f'<img src="images/p-{s}-{k}.webp" alt="{n} {ALT[s]["cabd".index(k)]}" width="{w}" height="{h}" '+('loading="lazy"' if lazy else 'fetchpriority="high"')+'>'
    notes=''.join(f'<li data-flat><h3>{a}</h3><p><b>{t}</b> {b}</p></li>' for (a,b),t in zip(m[:3],WHEN))
    rest=[P[(i+j)%6] for j in range(1,6)]; others=''.join(f'<li><a href="perfume-{q[0]}.html"><div class="cut"><img src="images/{q[0]}-s.webp" alt="" loading="lazy" width="640" height="794"></div><h3>{q[1]}</h3><p>{q[2]}</p></a></li>' for q in rest)
    open(f'{H}perfume-{s}.html','w',encoding='utf-8',newline='\n').write(f'''<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{n} | Karlisle</title><meta name="description" content="{n} by Karlisle: {d.lower()}. 50 ml."><meta name="robots" content="noindex"><link rel="icon" href="images/icon.svg"><link rel="stylesheet" href="home.css"><link rel="stylesheet" href="layouts.css"><link rel="stylesheet" href="perfume.css"><link rel="stylesheet" href="hover.css"><link rel="stylesheet" href="parts.css"></head>
<body class="l-f l-p"><a class="skip" href="#main">Skip to content</a><canvas id="waves" aria-hidden="true"></canvas>
{parts.BANNER}
{parts.header(F)}
<main id="main">
<section class="p-top paper" id="top"><ul class="p-pics" tabindex="0" aria-label="Pictures of {n}"><li class="wide first"><picture><source media="(max-width:900px)" srcset="images/p-{s}-a.webp">{pic('c',1800,1200,False)}</picture></li><li class="again">{pic('a',1100,1375)}</li><li>{pic('b',1200,1200)}</li><li class="wide">{pic('d',1800,1200)}</li></ul>
<div class="p-buy"><div data-flat><h1>{n}</h1><p>{STORY[s]}</p></div><div data-flat><div class="buy"><span>₱5,900 <small>50 ml</small></span>{add}</div><ul class="p-more"><li>Free delivery in the Philippines</li><li>Gift wrapping and a card, ₱250 in your bag</li><li><a href="{F}#set">Try it first in the sample set</a></li></ul></div></div></section>
<section class="p-notes paper"><h2 data-flat>How it changes as you wear it</h2><ol>{notes}</ol></section>
<section class="f-sec p-label paper"><div class="l7"><img src="images/p-{s}-art.webp" alt="The pattern on the {n} label" loading="lazy" width="1600" height="800"></div><div class="r5" data-flat><h2>{m[3]}</h2><p>{m[4]}</p></div></section>
<section class="p-next paper"><h2 data-flat>The other five</h2><ul tabindex="0" aria-label="The other five perfumes">{others}</ul></section>
</main>
{parts.footer(F)}
<div class="p-bar"><span>₱5,900 <small>50 ml</small></span>{add}</div>
{parts.menu(F,now=s)}<dialog class="bag" aria-labelledby="bagt"><div class="dh"><h2 id="bagt">Your bag</h2><button class="line" data-close>Close</button></div><ul></ul><p class="none">Your bag is empty.</p>{Y.GIFT}<div class="tot"><span>Total</span><b></b></div></dialog><p class="sr" role="status"></p>
<script src="waves.js"></script><script src="home.js"></script></body></html>
''')
print('6 perfume pages')
