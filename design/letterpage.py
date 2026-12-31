"""Writes docs/brand/logo-lettering.html, the page to choose the new lettering from.   python letterpage.py
Run logotype.py and SET=lettering logoprint.py first."""
import os
from PIL import Image
R=os.path.dirname(os.path.abspath(__file__)); D=R+'/../docs/brand/'; O='logo/lettering/'; F='logo/final/'; M='../mockup/home/'
OPT=[('a','Refined','The same letters, spaced evenly, with a smoother wave in the A.','The smallest change.'),
 ('b','Light','Thin letters with a lot of air. The dark stamp stands out and the name whispers.','The quietest. Thin lines can fade when printed very small.'),
 ('c','Thick and thin','Each letter has strong and fine strokes, just like the waves in your stamp.','The best match for the stamp.'),
 ('d','Flared','Strokes open slightly at the ends, like letters carved in stone.','The most classic.'),
 ('e','Flowing','The legs of the K and R bend like one wave from the stamp. Drawn only for Karlisle.','The most your own.')]
A=[('now','Today','The lettering you have now, to compare.','Every stroke is equally thick, so the letters feel separate from the stamp.')]
for k in ['now']+[o[0] for o in OPT]:
    p=f'{R}/build/r-print-{"" if k=="now" else "lettering-"}{k}.png'; Image.open(p).convert('RGB').save(f'{D}{O}print-{k}.webp',quality=88,method=6)
t=lambda k,n: n if k=='now' else k.upper()+'. '+n
tile=lambda k,n: f'<a href="#{k}"><span><img src="{O}{k}-main.svg" alt="{n} logo"></span><b>{t(k,n)}</b></a>'
part=lambda k,n,p,note: f'''<section class="o-sec" id="{k}"><div class="o-hd"><h2>{t(k,n)}</h2><p>{p} <b>{note}</b></p></div><div class="nm"><img src="{O}{k}-name.svg" alt="Karlisle in the {n} lettering"></div>
<div class="o-row"><figure class="big"><img src="{O}print-{k}.webp" width="1800" height="1125" alt="{n} logo printed on a black bag, a box, a small wrapped box and a card" loading="lazy"></figure><div class="side"><div class="blk"><img src="{O}{k}-main-white.svg" alt="{n} logo in white on black"></div><div class="sizes"><img src="{O}{k}-wide.svg" alt="Header size" class="w"><img src="{O}{k}-wide.svg" alt="Small size" class="w2"></div></div></div></section>'''
css='''.o-top,.o-sec{padding:0 var(--g)}.o-top{padding-top:clamp(104px,9vw,150px)}.o-top h1{font-size:clamp(34px,3.5vw,56px);letter-spacing:-.025em;line-height:1.04}.o-top>p{margin-top:16px;max-width:52ch;font-size:19px}
.o-all{display:grid;grid-template-columns:repeat(3,1fr);gap:22px var(--gap);margin-top:clamp(26px,2.6vw,44px)}.o-all a{color:inherit;text-decoration:none}.o-all span{display:grid;place-items:center;background:#fff;height:clamp(170px,15.5vw,260px)}.o-all img{width:min(60%,270px)}.o-all b{display:block;margin-top:10px;font-weight:500;font-size:19px}.o-all a:hover b{text-decoration:underline;text-underline-offset:5px;text-decoration-thickness:1px}
.o-sec{padding-top:clamp(84px,7.4vw,124px);scroll-margin-top:-20px}.o-hd{display:grid;grid-template-columns:repeat(12,1fr);column-gap:var(--gap);align-items:last baseline;margin-bottom:clamp(20px,2vw,32px)}.o-hd h2{grid-column:1/6}.o-hd p{grid-column:6/13;font-size:19px;max-width:60ch;text-wrap:pretty}.o-hd b{font-weight:500}
.nm{background:#fff;display:grid;place-items:center;padding:clamp(34px,4.4vw,76px) 20px;margin-bottom:var(--gap)}.nm img{width:min(66%,900px)}
.o-row{display:grid;grid-template-columns:8fr 4fr;gap:var(--gap)}.o-row figure{margin:0}.o-row .big img{display:block;width:100%;height:auto}.side{display:grid;grid-template-rows:1fr 1fr;gap:var(--gap)}.blk{background:var(--ink);display:grid;place-items:center}.blk img{width:min(56%,250px)}.sizes{background:#fff;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:34px;padding:20px}.sizes .w{height:34px;width:auto;max-width:100%}.sizes .w2{height:20px;width:auto}.l-b .head nav{gap:26px}.o-end{height:clamp(80px,8vw,130px)}
@media(max-width:900px){.l-b .head nav{display:none}.o-all{grid-template-columns:1fr 1fr}.o-all span{height:150px}.o-all img{width:70%}.o-hd{display:block}.o-hd p{margin-top:10px}.nm img{width:88%}.o-row{grid-template-columns:minmax(0,1fr)}.side{grid-template-columns:1fr 1fr;grid-template-rows:auto}.side>div{min-height:190px;min-width:0}.blk img{width:66%}.sizes{padding:12px}.sizes .w{height:auto;width:100%}}'''
wide=open(D+F+'karlisle-wide.svg',encoding='utf-8').read(); wide=wide[wide.index('<svg'):].replace('<svg','<svg aria-hidden="true"',1)
nav=''.join(f'<a href="#{o[0]}">{o[1]}</a>' for o in A+OPT)
open(D+'logo-lettering.html','w',encoding='utf-8',newline='\n').write(f'''<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Karlisle logo lettering</title><meta name="robots" content="noindex"><link rel="icon" href="{M}images/icon.svg"><link rel="stylesheet" href="{M}home.css"><link rel="stylesheet" href="{M}layouts.css"><link rel="stylesheet" href="{M}hover.css"><style>{css}</style></head>
<body class="l-f l-b"><header class="head solid"><a class="logo" href="{M}home.html" aria-label="Karlisle home page">{wide}</a><nav aria-label="Lettering options">{nav}</nav></header><main>
<section class="o-top"><h1>Same stamp, new letters</h1><p>Your stamp has not changed. Only the word Karlisle is different, and the A keeps its wave.</p><div class="o-all">{''.join(tile(o[0],o[1]) for o in A+OPT)}</div></section>{''.join(part(*o) for o in OPT+A)}<div class="o-end"></div></main></body></html>'''); print('docs/brand/logo-lettering.html')
