"""Makes the two pages for choosing the wave effects, from the finished home page.   python waveoptions.py   (after perfumepage.py)
  wave-options.html   the effects side by side
  home-waves.html     the whole home page, with a bar to switch between them"""
import os,re
H=os.path.dirname(os.path.abspath(__file__))+'/../docs/mockup/home/'
home=open(H+'home.html',encoding='utf-8').read(); save=lambda f,t: open(H+f,'w',encoding='utf-8',newline='\n').write(t)
WAVES=[('a','Rising paper','Carved waves rise under your pointer and sink back. Small patches also appear by themselves. This is on the home page now.'),
 ('b','Moving light','Very faint waves are always in the paper. A soft light follows your pointer and brings out the ones near it.'),
 ('c','Passing light','One soft band of light crosses the page and shows the waves on its way. Then the paper rests.'),
 ('d','Fine lines','Like Rising paper, but the waves are drawn as thin lines, as on the labels, instead of carved.'),
 ('e','Perfume colour','Like Rising paper, with a little of the perfume’s own colour in the grooves.'),
 ('f','Between sections','Waves rise only where one section meets the next, as you scroll. They don’t follow the pointer.')]
HOVER=[('1','Wave line','The straight line becomes the small wave from the logo. Buttons show faint carved waves. This is on the home page now.'),
 ('2','Passing wave','A wave runs along the line once, then the line is straight again.'),
 ('3','Carved behind','The line stays straight and carved waves appear behind the word.'),
 ('4','Filling','The wave takes the perfume’s colour, and the button fills like the bottle.')]
STRENGTH=[('0.65','Softer'),('1','As now'),('1.4','Clearer')]
INK={'ilocos':'#8f4f1d','elemi':'#8a6100','ylang-sunrise':'#985900','burgos-st':'#3a5578','dalayap':'#4d7410','saresa':'#a81f3c'} # the same colours as the notes in layouts.py
logo=re.search(r'<a class="logo".*?</a>',home,re.S).group(0).replace('href="#top"','href="home.html"')
group=lambda name,title,items,on: f'<fieldset><legend>{title}</legend>'+''.join(f'<label title="{t}"><input type="radio" name="{name}" value="{v}"{" checked" if v==on else ""}><span>{s}</span></label>' for v,s,t in items)+'</fieldset>'

# The home page with a bar
bar='<form class="lab" aria-label="Wave effects">'+group('wave','Waves',[(k,k.upper(),n) for k,n,_ in WAVES],'a')+group('strength','Strength',[(v,n,n) for v,n in STRENGTH],'1')+group('hover','Hover',[(k,k,n) for k,n,_ in HOVER],'1')+'<a href="wave-options.html">Compare all</a></form>'
script='''<script src="wave-lab.js"></script><script>
const INK=%s, form=document.querySelector('.lab'), lab=WaveLab(document.querySelector('#waves')), ask=new URLSearchParams(location.search);
for(const [k,v] of ask){const i=form.querySelector(`[name="${CSS.escape(k)}"][value="${CSS.escape(v)}"]`); if(i) i.checked=true}
function colour(){const hit=document.querySelector('.hit').getBoundingClientRect(), near=hit.top<innerHeight*.8&&hit.bottom>innerHeight*.2, slug=near?document.querySelector('[data-note][aria-pressed=true]').dataset.note:document.querySelector('[name=hero]:checked').value, c=INK[slug];
  if(colour.now!==c){colour.now=c; document.documentElement.style.setProperty('--pc',c); lab.set({tint:c})}}
function apply(){const f=Object.fromEntries(new FormData(form)); document.documentElement.dataset.hover=f.hover; lab.set({mode:f.wave,strength:+f.strength}); const q='?'+new URLSearchParams(f); try{history.replaceState(null,'',q+location.hash)}catch{} form.querySelector('a').href='wave-options.html'+q}
form.addEventListener('change',apply); addEventListener('scroll',colour,{passive:true}); document.addEventListener('change',colour); document.addEventListener('click',()=>setTimeout(colour)); apply(); colour();
</script>'''%str(INK).replace("'",'"')
page=home.replace('<script src="waves.js"></script>','').replace('</body>',bar+script+'</body>').replace('</head>','<link rel="stylesheet" href="wave-options.css"></head>').replace('<title>Karlisle</title>','<title>Karlisle, wave effects on the home page</title>')
assert 'waves.js' not in page and page.count('wave-lab.js')==1
save('home-waves.html',page)

# Side by side
tile=lambda k,n,t: f'''<article><div class="tile" data-mode="{k}"><canvas aria-hidden="true"></canvas><p data-flat>Six perfumes,<br>one simple bottle</p><img src="images/ylang-sunrise-s.webp" alt="" draggable="false"></div>
<label class="choice"><input type="radio" name="wave" value="{k}"{' checked' if k=='a' else ''}><span class="dot"></span><span><b>{k.upper()}. {n}</b><span>{t}</span></span></label></article>'''
card=lambda k,n,t: f'''<article><div class="try" data-hover="{k}"><a class="line" href="#hover">See more</a><div class="words"><button type="button" aria-pressed="false" style="--c:#985900">Ylang-ylang</button></div><button type="button" class="btn">Add to bag</button></div>
<label class="choice"><input type="radio" name="hover" value="{k}"{' checked' if k=='1' else ''}><span class="dot"></span><span><b>{k}. {n}</b><span>{t}</span></span></label></article>'''
save('wave-options.html',f'''<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Karlisle, choose the wave effects</title><meta name="robots" content="noindex"><link rel="icon" href="images/icon.svg"><link rel="stylesheet" href="home.css"><link rel="stylesheet" href="hover.css"><link rel="stylesheet" href="wave-options.css">
<style>
body{{background:#fff;padding-bottom:110px}}.top{{display:flex;align-items:center;height:76px;padding:0 var(--g)}}main{{padding:clamp(16px,1.4vw,24px) var(--g) 0}}#waves-title{{margin-top:clamp(30px,2.4vw,42px)}}#waves-title+.six{{margin-top:18px}}
h1{{font-size:clamp(38px,3.4vw,56px)}}.line{{text-decoration:none}}main>p{{margin-top:14px;max-width:62ch}}h2{{font-size:clamp(30px,2.9vw,46px);margin-top:clamp(70px,7vw,120px)}}
.six{{display:grid;grid-template-columns:1fr 1fr;gap:clamp(36px,3.6vw,60px) 20px;margin-top:clamp(28px,3vw,46px)}}.four{{display:grid;grid-template-columns:repeat(4,1fr);gap:36px 20px;margin-top:clamp(28px,3vw,46px)}}
.tile{{position:relative;overflow:hidden;height:clamp(280px,29vw,520px);background:var(--paper)}}.tile canvas{{position:absolute;inset:0;width:100%;height:100%;opacity:0;transition:opacity .4s}}.tile.waves-on canvas{{opacity:1}}
.tile p{{position:absolute;left:28px;top:24px;font-size:clamp(20px,1.8vw,30px);font-weight:500;line-height:1.1;letter-spacing:-.02em}}.tile img{{position:absolute;height:118%;width:auto;max-width:none;right:-4%;top:-9%;pointer-events:none}}
.try{{background:var(--paper);height:300px;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:30px}}.try .words button{{font-size:36px}}
.words button:hover{{color:var(--c)}}
.choice{{display:flex;gap:14px;margin-top:16px;cursor:pointer;position:relative}}.choice input{{position:absolute;opacity:0}}.choice b{{display:block;font-size:23px;font-weight:500;letter-spacing:-.01em;line-height:1.25}}.choice span span,.choice b+span{{display:block;max-width:46ch;font-size:18px;line-height:1.4;margin-top:4px}}
.dot{{flex:none;width:20px;height:20px;margin-top:5px;border:1.5px solid var(--ink);border-radius:50%}}.choice input:checked+.dot{{background:radial-gradient(var(--ink) 48%,#0000 52%)}}.choice input:focus-visible+.dot{{outline:2px solid var(--ink);outline-offset:3px}}.choice:hover .dot{{box-shadow:0 0 0 4px var(--paper)}}
.lab{{box-shadow:none;border-top:1px solid var(--line);left:0;right:0;bottom:0;transform:none;justify-content:center;gap:30px;padding:14px var(--g);font-size:18px}}.lab output{{font-weight:500}}.lab .btn{{font-weight:500;padding:11px 22px;color:#fff}}
@media(max-width:1100px){{.four{{grid-template-columns:1fr 1fr}}}}@media(max-width:700px){{.six{{grid-template-columns:minmax(0,1fr)}}.tile{{height:76vw}}.tile p{{left:16px;top:16px;font-size:19px}}.tile img{{height:108%;right:-24%;top:3%}}.four{{gap:28px 10px}}.try{{height:250px}}.try .words button{{font-size:27px}}.choice b{{font-size:20px}}.choice b+span{{font-size:16px}}.lab{{gap:8px 18px;padding:10px var(--g);font-size:16px}}body{{padding-bottom:170px}}}}
</style></head><body><div class="top">{logo}</div>
<main id="main"><h1>Choose the wave effects</h1><p>Point at a picture to play it, or tap it on a phone. The paper, the waves and the bottle are the same in all six, so only the effect changes.</p>
<form id="pick"><h2 id="waves-title">On the page</h2><div class="six" role="radiogroup" aria-labelledby="waves-title">{''.join(tile(*w) for w in WAVES)}</div>
<h2 id="hover">On links and buttons</h2><div class="four" role="radiogroup" aria-labelledby="hover">{''.join(card(*c) for c in HOVER)}</div></form></main>
<div class="lab"><form id="how">{group('strength','Strength',[(v,n,n) for v,n in STRENGTH],'1')}</form><output form="pick" aria-live="polite"></output><a class="btn" href="home-waves.html">Try it on the home page</a></div>
<script src="wave-lab.js"></script><script>
const pick=document.querySelector('#pick'), how=document.querySelector('#how'), ask=new URLSearchParams(location.search), go=document.querySelector('.lab .btn');
for(const [k,v] of ask){{const i=document.querySelector(`input[name="${{CSS.escape(k)}}"][value="${{CSS.escape(v)}}"]`); if(i) i.checked=true}}
const labs=[...document.querySelectorAll('.tile')].map(t=>WaveLab(t.querySelector('canvas'),{{tile:t,mode:t.dataset.mode}}));
function apply(){{const f={{...Object.fromEntries(new FormData(pick)),...Object.fromEntries(new FormData(how))}}; labs.forEach(l=>l.set({{strength:+f.strength}})); document.querySelector('output').textContent=`Waves ${{f.wave.toUpperCase()}}, hover ${{f.hover}}`; go.href='home-waves.html?'+new URLSearchParams(f)}}
pick.addEventListener('change',apply); how.addEventListener('change',apply); pick.addEventListener('submit',e=>e.preventDefault()); document.querySelectorAll('.try .line').forEach(a=>a.addEventListener('click',e=>e.preventDefault())); apply();
</script></body></html>''')
print('wave-options.html, home-waves.html')
