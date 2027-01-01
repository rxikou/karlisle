"""Writes the five home page layout proposals next to the first mockup: docs/mockup/home/layout-a.html to layout-e.html.   python layouts.py"""
import os, parts
R=os.path.dirname(os.path.abspath(__file__)); src=open(R+'/homepage.py',encoding='utf-8').read()
exec(src.split("choose=''")[0].replace('os.path.abspath(__file__)','R+"/x"')); import json
data=json.dumps({s:dict(n=n,d=d,l=l) for s,n,d,c,l in P},ensure_ascii=False); BY={p[0]:p for p in P}
NAV=''.join(f'<a href="#{h}">{t}</a>' for h,t in (('perfumes','Perfumes'),('set','Sample set'),('story','Story'),('journal','Journal')))
def add(s,cls='line',t='Add to bag'): return f'<button class="{cls}" data-add="{BY[s][1]}" data-price="5900" data-img="{s}">{t}<span class="sr"> {BY[s][1]}, 50 ml</span></button>'
def img(f,alt,w,h,cls='',lazy=True,extra=''): return f'<img src="images/{f}.webp" alt="{alt}" width="{w}" height="{h}"'+(f' class="{cls}"' if cls else '')+(' loading="lazy"' if lazy else ' fetchpriority="high"')+extra+'>'
sun=lambda s,**k: img(s+'-sun',BY[s][1]+' bottle in window light',1000,1080,**k)
SETBUY='<div class="buy"><span>₱1,450</span><button class="btn" data-add="Sample set" data-price="1450" data-img="vials">Add to bag</button></div>'
SETTX=f'<h2>Try all six first</h2><p>Six 2 ml vials, one of each perfume. Wear them for a week before you choose a bottle.</p>{SETBUY}'
WAVES='<h2>Waves you can feel</h2><p>Every cap is carved with irregular waves, and the same waves are pressed into the box and the label.</p>'
VI=img('vials','Six small sample vials lying on waved paper',1800,1200)
CAP=img('cap','Close view of irregular waves carved into the dark metal cap',1800,1125)
LONG=img('long','Three bottles in low sun, with long shadows and coloured light across the floor',2200,1100)
BED=img('bed','An open bottle of Burgos St. and its cap on paper pressed with waves',1400,1470)
OPEN=img('open','An open bottle of Ylang Sunrise with its cap beside it',1360,1020); GLASS=img('glass','The thick glass base with light passing through the perfume',1020,1275)
J=[('Elemi, the resin from the Philippines','elemi-s','A bottle of Elemi on plain paper',640,794),('Why ylang-ylang is picked early','glass','Light passing through the coral perfume and the glass base',1020,1275),('From a wave to a bottle cap','cap','Waves carved into the cap',1800,1125)]
# a quiet colour for each note, dark enough to read on the paper (at least 4.5 to 1)
NOTE={'Brown sugar':'#8f4f1d','Coconut':'#7d6147','Dalayap zest':'#4d7410','Green leaf':'#2f6f3e','Incense':'#6d5784','Leather':'#7f3d22','Manila elemi':'#8a6100','Musk':'#855a5c','Pink pepper':'#b03a55','Rum':'#9a4a12','Saresa berry':'#a81f3c','Sea salt':'#2f6c86','Smoke':'#59636d','Tobacco leaf':'#6f5420','Vanilla':'#84641f','Vetiver':'#54682d','Wet pavement':'#3a5578','Ylang-ylang':'#985900'}
def _lum(h): v=[int(h[i:i+2],16)/255 for i in (1,3,5)]; v=[x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4 for x in v]; return .2126*v[0]+.7152*v[1]+.0722*v[2]
for _n,_c in NOTE.items(): assert (_lum('#f3f1ec')+.05)/(_lum(_c)+.05)>=4.5,(_n,_c)
words=''.join(f'<li><button style="--c:{NOTE[x]}" data-note="{s}" aria-pressed="{"true" if x=="Dalayap zest" else "false"}">{x}</button></li>' for x,s in sorted((x.strip().capitalize(),s) for s,n,d,c,l in P for x in d.split(',')))
FIND=f'<div class="find"><ul class="words">{words}</ul><div class="hit" aria-live="polite"><img src="images/dalayap-s.webp" alt="" loading="lazy" width="640" height="794"><div><h3>Dalayap</h3><p>Dalayap zest, green leaf, vetiver</p><button class="btn" data-add="Dalayap" data-price="5900" data-img="dalayap">Add to bag</button></div></div></div>'
H1='Six perfumes, one simple bottle'

def cutouts(on): return ''.join(f'<img src="images/{s}.webp" alt="{n+" bottle" if s==on else ""}" data-b="{s}" {"class=on fetchpriority=high" if s==on else "loading=lazy"} width="1200" height="1488">' for s,n,d,c,l in P)

# A. Photographs from edge to edge, with few words
A=f'''<section class="a-hero" id="top"><picture><source media="(max-width:900px)" srcset="images/wide-m.webp">{img('wide','A bottle of Ylang Sunrise in window light',2200,1238,lazy=False)}</picture><div><h1>{H1}</h1><a class="btn" href="#perfumes">Shop perfumes</a></div></section>
<section class="white a-rail" id="perfumes"><div class="hd"><h2>The perfumes</h2><div class="arrows"><button data-rail="-1" aria-label="Previous perfumes">←</button><button data-rail="1" aria-label="More perfumes">→</button></div></div><ul class="rail" tabindex="0" aria-label="Perfumes">{''.join(f'<li>{sun(s)}<h3>{n}</h3><p>{d}</p><div class="buy"><span>₱5,900</span>{add(s)}</div></li>' for s,n,d,c,l in P)}</ul></section>
<section class="a-bleed">{LONG}<p>The glass is clear. All the colour is the perfume.</p></section>
<section class="a-story paper" id="story"><div class="tx" data-flat>{WAVES}</div>{CAP}</section>
<section class="a-set white" id="set">{VI}<div class="tx">{SETTX}</div></section>
<section class="white j3" id="journal"><h2>Journal</h2><ul>{''.join(f'<li><a href="#journal">{img(f,a,w,h)}<h3>{t}</h3></a></li>' for t,f,a,w,h in J)}</ul></section>'''

# B. The whole range in one photograph, ready to buy
B=f'''<section class="b-hero" id="top"><div class="b-say"><h1>{H1}</h1><p>All 50 ml, all ₱5,900.</p></div><div class="b-row" id="perfumes" tabindex="0" role="group" aria-label="The six perfumes"><div class="b-in">{img('row','The six Karlisle bottles standing in one line',2880,1440,lazy=False)}<ul>{''.join(f'<li><h2>{n}</h2><p>{d}</p>{add(s)}</li>' for s,n,d,c,l in P)}</ul></div></div></section>
<section class="white" id="notes"><div class="hd"><h2>Start with a note you like</h2><p>Choose one and we’ll show you the perfume it’s in.</p></div>{FIND}</section>
<section class="b-two" id="story"><figure>{BED}</figure><div class="paper"><div class="tx" data-flat>{WAVES}</div></div></section>
<section class="b-two flip" id="set"><figure>{VI}</figure><div class="white"><div class="tx">{SETTX}</div></div></section>
<section class="white j3" id="journal"><h2>Journal</h2><ul>{''.join(f'<li><a href="#journal">{img(f,a,w,h)}<h3>{t}</h3></a></li>' for t,f,a,w,h in J)}</ul></section>'''

# C. The names are the picture
def names(on): return f'''<section class="c-hero paper" id="top"><h1 data-flat>{H1}</h1><fieldset id="perfumes"><legend class="sr">Choose a perfume to see</legend>{''.join(f'<label data-flat><input type="radio" name="hero" value="{s}" {"checked" if s==on else ""}><span>{n}</span></label>' for s,n,d,c,l in P)}</fieldset><div class="bottle">{cutouts(on)}</div><div class="c-buy" data-flat><div class="now" aria-live="polite"><b class="sr">{BY[on][1]}</b><p>{BY[on][4]}</p></div><div class="buy"><span>₱5,900</span><button class="btn" data-add="{BY[on][1]}" data-price="5900" data-img="{on}">Add to bag</button></div></div></section>'''
C_=f'''{names('burgos-st')}
<section class="c-pair white" id="story"><div class="tx">{WAVES}</div>{CAP}</section>
<section class="c-wide">{img('group','All six Karlisle bottles in window light',1980,990)}</section>
<section class="c-pair white rev" id="set">{VI}<div class="tx">{SETTX}</div></section>
<section class="c-list paper" id="journal"><h2 data-flat>Journal</h2><ul>{''.join(f'<li data-flat><a href="#journal">{t}</a></li>' for t,*_ in J)}</ul></section>'''

# D. One perfume at a time
D_=f'''<div class="d" id="top"><div class="d-pics">{BED.replace('loading="lazy"','class="on" fetchpriority="high"')}{''.join(sun(s) for s,*_ in P)}</div><div class="d-text"><section class="paper"><div data-flat><h1>{H1}</h1><ul class="d-jump" id="perfumes">{''.join(f'<li><a href="#p-{s}">{n}</a></li>' for s,n,*_ in P)}</ul></div></section>{''.join(f'<section class="paper" id="p-{s}"><div data-flat><h2>{n}</h2><p class="big">{l}</p><p>{d}</p><div class="buy"><span>₱5,900</span>{add(s,"btn")}</div></div></section>' for s,n,d,c,l in P)}</div></div>
<section class="d-story white" id="story"><div class="tx">{WAVES}<p>The cap lifts off to a fine metal spray. Under it, a heavy glass base holds the light.</p></div><div>{CAP}{OPEN}{GLASS}</div></section>
<section class="a-set white" id="set">{VI}<div class="tx">{SETTX}</div></section>
<section class="white j3" id="journal"><h2>Journal</h2><ul>{''.join(f'<li><a href="#journal">{img(f,a,w,h)}<h3>{t}</h3></a></li>' for t,f,a,w,h in J)}</ul></section>'''

# E. A magazine, with perfumes and stories mixed
cap_=lambda s,b='': f'<figcaption><div class="row"><h3>{BY[s][1]}</h3><span>₱5,900</span></div><p>{BY[s][4] if b else BY[s][2]}</p>{add(s)}</figcaption>'
E=f'''<div class="e white" id="top"><h1>{H1}</h1><p class="e-in">Each one starts from a place or a plant in the Philippines. Each one is 50 ml.</p>
<figure class="e1" id="perfumes">{img('wide','A bottle of Ylang Sunrise in window light',2200,1238,lazy=False)}{cap_('ylang-sunrise',1)}</figure>
<figure class="e2">{sun('ilocos')}{cap_('ilocos')}</figure><figure class="e3">{BED}{cap_('burgos-st',1)}</figure>
<a class="e4" href="#journal" id="journal"><p>From the journal</p><h2>{J[0][0]}</h2><span class="line">Read the story</span></a><figure class="e5">{sun('elemi')}{cap_('elemi')}</figure></div>
<section class="a-story paper" id="story"><div class="tx" data-flat>{WAVES}</div>{CAP}</section>
<div class="e white"><figure class="e6">{sun('dalayap')}{cap_('dalayap')}</figure><figure class="e7">{sun('saresa')}{cap_('saresa',1)}</figure><a class="e8" href="#journal"><p>From the journal</p><h2>{J[1][0]}</h2><span class="line">Read the story</span></a>
<div class="e9" id="set">{VI}<div class="tx">{SETTX}</div></div></div>'''

# F. The mix: C's names, E's pictures and stories, B's notes. One 12-column grid, and each thing appears once
NAV_F=''.join(f'<a href="#{h}">{t}</a>' for h,t in (('perfumes','Perfumes'),('story','Story'),('notes','By note'),('journal','Journal'),('set','Sample set')))
MID=img('photo-elemi','A bottle of Elemi among pale resin, bark and pink peppercorns',1000,1250); TOP=img('studio-cap','An open bottle of Saresa with its carved cap beside it',1200,1296)
DUNE=img('photo-ilocos','A bottle of Ilocos on rippled sand, with a tall dune behind it',2000,1333); CARVED=img('cap-close','A bottle cap up close, carved with irregular waves',988,930)
read=lambda t,pic='': f'<a class="f-read" href="#journal">{pic}<div><h3>{t}</h3><span class="line">Read the story</span></div></a>'
# The first screen tells one small moment per perfume, with its three notes inside the story
STORY={'ilocos':'The truck stops at the dunes just before sunset. Someone pours the rum. Your shirt still smells of the tobacco barn, sweet as vanilla.',
'elemi':'They cut the bark at dusk. By morning the resin has run, pale and bright. You warm a piece in your hand: pepper first, then the incense of an old church.',
'ylang-sunrise':'You reach the ylang-ylang before the sun does and pick while the flowers are cool. Down on the beach, someone splits a coconut. There is salt in the air.',
'burgos-st':'The rain stops at midnight. Your leather jacket is soaked and the pavement shines. In a doorway, someone strikes a match. The smoke follows you home.',
'dalayap':'Your grandmother sends you out for one dalayap. You scratch the peel, tear a leaf, and come back with green on your hands and earth on your knees.',
'saresa':'After school you climb the saresa tree for the reddest berries. They taste of brown sugar. You come down with sticky hands, the sun still warm on your skin.'}
short=(BY,data); BY={k:(*p[:4],STORY[k]) for k,p in BY.items()}; data_f=json.dumps({k:dict(n=p[1],d=p[2],l=p[4]) for k,p in BY.items()},ensure_ascii=False)
more=lambda s: f'<a class="line" data-more href="perfume-{s}.html">See more<span class="sr"> about <span>{BY[s][1]}</span></span></a>'
def both(html,s): a,b=html.rsplit('<button',1); i=b.index('</button>')+9; return f'{a}<div class="two"><button{b[:i]}{more(s)}</div>{b[i:]}'
F=f'''{both(names('ylang-sunrise'),'ylang-sunrise')}
<section class="paper f-sec" id="story"><h2 class="l7" data-flat>Waves you can feel</h2><p class="r5" data-flat>Every cap is carved with irregular waves. On each label, they take the shape of the place or plant behind the perfume.</p><div class="l7 ph dune">{DUNE}</div><div class="r5 ph carved">{CARVED}</div></section>
<section class="paper f-notes" id="notes"><div class="f-pick"><h2 data-flat>Start with a note you like</h2><p data-flat>Choose one and we’ll show you the perfume it’s in.</p><ul class="words" data-flat>{words}</ul></div><div class="hit" aria-live="polite"><img src="images/dalayap-s.webp" alt="" loading="lazy" width="640" height="794"><div data-flat><h3>Dalayap</h3><p>Dalayap zest, green leaf, vetiver</p><div class="buy"><span>₱5,900</span><div class="two"><button class="btn" data-add="Dalayap" data-price="5900" data-img="dalayap">Add to bag</button>{more('dalayap')}</div></div></div></div></section>
<section class="paper f-journal" id="journal"><div class="f-sec"><h2 class="l7" data-flat>Journal</h2><p class="r5" data-flat>Each perfume starts from a place or a plant in the Philippines.</p></div>
<a class="f-lead" href="#journal"><picture><source media="(max-width:900px)" srcset="images/studio-ylang-m.webp">{img('studio-ylang','A bottle of Ylang Sunrise in window light, with its shadow on a plain wall',2400,1029)}</picture><div><h3>{J[1][0]}</h3><span class="line">Read the story</span></div></a>
<div class="f-two">{read(J[0][0],MID)}{read(J[2][0],TOP)}</div></section>
<section class="paper f-sec f-set" id="set"><h2 data-flat>Try all six first</h2><div class="vials">{VI}</div><div class="try" data-flat><p>Six 2 ml vials, one of each perfume. Wear them for a week before you choose a bottle.</p>{SETBUY}</div></section>'''

BY,data=short
GIFT='<label class="gift"><input type="checkbox" data-gift><span>Make it a gift</span><span>₱250</span></label>' # wrapping and a card; the full gift step is its own mockup
ks='abcdef'
BAR=lambda k: f'''<nav class="switch" aria-label="Layout proposals"><a href="layouts.html">Compare</a>{''.join(f'<a href="layout-{x}.html"'+(' aria-current="page"' if x==k else '')+f'>{x.upper()}</a>' for x in ks)}</nav>'''

PARTS='<link rel="stylesheet" href="parts.css">'
for k,name,body in (('a','Photographs',A),('b','Line-up',B),('c','Names',C_),('d','One at a time',D_),('e','Magazine',E),('f','Your mix',F)):
    logo=L('karlisle-wide').replace('role="img" aria-label="Karlisle"','aria-hidden="true"')
    if k=='f': top,end=parts.BANNER+'\n'+parts.header(),parts.footer()+'\n'+parts.menu() # the chosen banner, header, menu and footer
    else:
        top=f'<header class="head"><a class="logo" href="#top" aria-label="Karlisle home">{logo}</a><nav aria-label="Main">{NAV}</nav><button class="menub" aria-haspopup="dialog">Menu</button><button class="bagb" aria-haspopup="dialog">Bag <span data-count>(0)</span></button></header>'
        end=f'<footer class="paper"><div class="mark" data-flat>{L("karlisle")}</div><div class="links" data-flat>{NAV}</div><p data-flat>Karlisle is a concept perfume brand. Orders here are a demo, and nothing is charged.</p></footer>\n<dialog class="menu" aria-label="Menu"><div class="dh"><h2>Menu</h2><button class="line" data-close>Close</button></div><nav aria-label="Menu">{NAV}</nav></dialog>'
    open(f'{H}layout-{k}.html','w',encoding='utf-8',newline='\n').write(f'''<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Karlisle, layout {k.upper()}: {name}</title><meta name="robots" content="noindex"><link rel="icon" href="images/icon.svg"><link rel="stylesheet" href="home.css"><link rel="stylesheet" href="layouts.css"><link rel="stylesheet" href="hover.css">{PARTS if k=='f' else ''}</head>
<body class="l-{k}"><a class="skip" href="#main">Skip to content</a><canvas id="waves" aria-hidden="true"></canvas>
{top}
<main id="main">
{body}
</main>
{end}<dialog class="bag" aria-labelledby="bagt"><div class="dh"><h2 id="bagt">Your bag</h2><button class="line" data-close>Close</button></div><ul></ul><p class="none">Your bag is empty.</p>{GIFT if k=='f' else ''}<div class="tot"><span>Total</span><b></b></div></dialog><p class="sr" role="status"></p>
{BAR(k)}
<script>const KARLISLE={data_f if k=='f' else data}</script><script src="waves.js"></script><script src="home.js"></script><script src="layouts.js"></script></body></html>''')

# The chosen layout on its own, without the bar that switches between proposals
s=open(H+'layout-f.html',encoding='utf-8').read(); i=s.index('<nav class="switch"'); j=s.index('</nav>',i)+6
import motion
open(H+'home.html','w',encoding='utf-8',newline='\n').write(motion.apply((s[:i]+s[j:]).replace('<title>Karlisle, layout F: Your mix</title>','<title>Karlisle</title>'))) # with the chosen scroll effects

# The page that compares them
INFO=[('f','Your mix','The names from C, the magazine pictures and stories from E, and the note finder from B.','Everything sits on one grid and appears only once. Waves show across the whole page.'),
('a','Photographs','Big pictures from edge to edge, few words. The perfumes sit in a row you slide sideways.','Strongest first impression. Only two or three perfumes show at a time.'),
('b','Line-up','All six bottles stand in one photograph, each with its name and an Add to bag link underneath.','Quickest to buy from. The first screen is busier than A.'),
('c','Names','The six names fill the screen. Point at one and its bottle appears with its price.','The most unusual, and the shortest page. The names matter more than the pictures.'),
('d','One at a time','The picture stays on the left while you scroll, and changes with each perfume.','Every perfume gets a full screen. It is the longest page.'),
('e','Magazine','Perfumes and journal stories mixed together, in different sizes.','Feels like reading, not shopping. The six are harder to compare.')]
cards_=''.join(f'''<section aria-labelledby="t-{k}"><div class="top"><h2 id="t-{k}">{k.upper()}. {n}</h2><a class="btn" href="layout-{k}.html">Open layout {k.upper()}</a></div><p>{t}</p><p class="but">{b}</p>
<div class="pics"><a href="layout-{k}.html" tabindex="-1"><img src="shots/{k}-1.webp" alt="Layout {k.upper()}, first screen on a computer" width="1440" height="900"></a><img src="shots/{k}-p.webp" alt="Layout {k.upper()} on a phone" width="390" height="844">{''.join(f'<img src="shots/{k}-{i}.webp" alt="Layout {k.upper()}, further down the page" loading="lazy" width="1440" height="900">' for i in (2,3,4))}</div>
<div class="say"><label class="like"><input type="checkbox" data-like="{k.upper()}. {n}"> I like this one</label><label class="note">What would you keep or change?<textarea rows="2" data-note="{k.upper()}"></textarea></label></div></section>''' for k,n,t,b in INFO)
open(H+'layouts.html','w',encoding='utf-8',newline='\n').write(f'''<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Karlisle: home page layouts</title><meta name="robots" content="noindex"><link rel="icon" href="images/icon.svg"><style>
@font-face{{font-family:Jost;src:url(fonts/Jost.woff2);font-weight:100 900}}*{{box-sizing:border-box}}body{{margin:0;font:400 19px/1.5 Jost,Arial,sans-serif;color:#191615;background:#fff}}main,header{{max-width:1280px;margin:auto;padding:0 clamp(18px,4vw,48px)}}header{{padding-top:64px}}h1,h2,p{{margin:0}}h1{{font-size:clamp(38px,5vw,64px);font-weight:500;letter-spacing:-.025em;line-height:1.05}}header p{{margin-top:16px;max-width:60ch}}
section{{padding:88px 0 0}}.top{{display:flex;flex-wrap:wrap;gap:14px 24px;justify-content:space-between;align-items:center;margin-bottom:10px}}h2{{font-size:clamp(28px,3vw,40px);font-weight:500;letter-spacing:-.02em}}.but{{color:#625b55}}.btn,button{{background:#191615;color:#fff;padding:12px 22px;font:500 18px Jost,Arial;text-decoration:none;border:0;cursor:pointer}}.btn:hover,button:hover{{background:#4a433e}}
.pics{{display:grid;grid-template-columns:repeat(12,1fr);gap:12px;margin:26px 0 20px}}.pics img{{display:block;width:100%;height:auto;outline:1px solid #e2ded6}}.pics>a{{grid-column:1/10}}.pics>img{{grid-column:span 4}}.pics>a+img{{grid-column:10/13;height:100%;object-fit:contain;object-position:0 0;outline:0}}
.say{{display:grid;grid-template-columns:auto 1fr;gap:14px 36px;align-items:start}}.like{{display:flex;gap:10px;align-items:center;font-size:21px;cursor:pointer;padding:6px 0}}.like input{{width:22px;height:22px;accent-color:#191615}}.note{{display:grid;gap:6px}}textarea{{font:inherit;color:inherit;width:100%;padding:10px 12px;border:1px solid #8b837b;resize:vertical}}:focus-visible{{outline:2px solid #191615;outline-offset:3px}}
.end{{background:#f3f1ec;margin-top:96px;padding:56px 0 72px}}.end textarea{{margin:18px 0;background:#fff}}.end div{{max-width:1280px;margin:auto;padding:0 clamp(18px,4vw,48px)}}@media(max-width:700px){{.say{{grid-template-columns:1fr}}.pics>a{{grid-column:1/-1}}.pics>a+img{{grid-column:1/7}}.pics>img{{grid-column:span 6}}}}</style></head>
<body><header><h1>Home page layouts</h1><p>F is the mix you asked for. The five it came from are below it, to compare.</p></header><main>{cards_}</main>
<div class="end"><div><h2>Your answer</h2><textarea id="out" rows="6" readonly aria-label="Your answer"></textarea><button id="copy">Copy my answer</button> <span role="status"></span></div></div>
<script>const q=s=>[...document.querySelectorAll(s)],out=document.querySelector('#out'),KEY='karlisle-layouts';let saved={{}};try{{saved=JSON.parse(localStorage.getItem(KEY))||{{}}}}catch{{}}
const F=q('[data-like],[data-note]'),id=f=>f.dataset.like||'n'+f.dataset.note;F.forEach(f=>{{const v=saved[id(f)];if(f.type==='checkbox')f.checked=!!v;else f.value=v||'';f.addEventListener('input',show)}});
function show(){{const s={{}};F.forEach(f=>s[id(f)]=f.type==='checkbox'?f.checked:f.value);try{{localStorage.setItem(KEY,JSON.stringify(s))}}catch{{}}
const like=q('[data-like]:checked').map(f=>f.dataset.like),n=q('[data-note]').filter(f=>f.value.trim()).map(f=>f.dataset.note+': '+f.value.trim());out.value=like.length||n.length?['Home page layout. I like: '+(like.join('; ')||'none yet'),...n].join('\\n'):'Tick a layout or write a note above, and your answer appears here.'}}show();
document.querySelector('#copy').addEventListener('click',async()=>{{let ok=true;try{{await navigator.clipboard.writeText(out.value)}}catch{{out.select();ok=document.execCommand('copy')}}document.querySelector('[role=status]').textContent=ok?'Copied. Paste it in our chat.':'Select the text above and copy it.'}})</script></body></html>''')
