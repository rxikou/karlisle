"""Writes docs/brand/logo-options.html, the page to choose the improved logo from.   python logopage.py
Run logooptions.py and logoprint.py first."""
import os
from PIL import Image
R=os.path.dirname(os.path.abspath(__file__)); D=R+'/../docs/brand/'; O='logo/options/'; F='logo/final/'; M='../mockup/home/'
OPT=[('a','Calm','Your logo today, with seven waves instead of fourteen and a clean round edge.','Boldest. Works at every size.'),
 ('b','Engraved','Fine lines, like the engraving on a banknote, with lighter letters.','Most delicate. Needs good printing.'),
 ('c','Carved','The waves wrap around the circle, wide in front and narrow at the sides, like your bottle cap.','Closest to the bottle.'),
 ('d','Rising','Each wave starts thick and thins to a hair at the top, like scent leaving the bottle.','Says “perfume” without a picture of one.'),
 ('e','Hidden K','The waves grow heavier where a K stands. Up close you see waves; from further away you see the letter.','Most memorable, and the least quiet.')]
os.makedirs(D+'logo/options',exist_ok=True)
for k in ['now']+[o[0] for o in OPT]:
    p=f'{R}/build/r-print-{k}.png'
    if os.path.exists(p): Image.open(p).convert('RGB').save(f'{D}{O}print-{k}.webp',quality=88,method=6)
def tile(k,n): return f'<a href="#{k}"><span><img src="{F+"karlisle.svg" if k=="now" else O+k+"-main.svg"}" alt="{n} logo"></span><b>{n if k=="now" else k.upper()+". "+n}</b></a>'
def part(k,n,p,note):
    now=k=='now'; main=F+'karlisle' if now else O+k+'-main'; sm=F+'karlisle-stamp-small' if now else O+k+'-small'; wide=F+'karlisle-wide' if now else O+k+'-wide'
    pat='' if now else f'<div class="pat"><img src="{O}{k}-pattern.svg" alt="{n} pattern for wrapping paper"></div>'
    return f'''<section class="o-sec" id="{k}"><div class="o-hd"><h2>{n if now else k.upper()+". "+n}</h2><p>{p}</p></div>
<div class="o-row"><figure class="big"><img src="{O}print-{k}.webp" width="1800" height="1125" alt="{n} logo printed on a black bag, a box, a small wrapped box and a card" loading="lazy"></figure>
<div class="side"><div class="blk"><img src="{main}-white.svg" alt="{n} logo in white on black"></div><div class="sizes"><img src="{wide}.svg" alt="{n} logo for the website header" class="w"><p>{"".join(f'<img src="{sm}.svg" width="{s}" height="{s}" alt="Stamp at {s} pixels">' for s in (56,32,20,16))}</p></div></div></div>{pat}<p class="note">{note}</p></section>'''
css='''.o-top,.o-sec{padding:0 var(--g)}.o-top{padding-top:clamp(104px,9vw,150px)}.o-top h1{font-size:clamp(34px,3.5vw,56px);letter-spacing:-.025em;line-height:1.04}.o-top>p{margin-top:16px;max-width:52ch;font-size:19px}
.o-all{display:grid;grid-template-columns:repeat(3,1fr);gap:22px var(--gap);margin-top:clamp(26px,2.6vw,44px)}.o-all a{color:inherit;text-decoration:none}.o-all span{display:grid;place-items:center;background:#fff;height:clamp(170px,15.5vw,260px)}.o-all img{width:min(56%,250px)}.o-all b{display:block;margin-top:10px;font-weight:500;font-size:19px}.o-all a:hover b{text-decoration:underline;text-underline-offset:5px;text-decoration-thickness:1px}
.o-sec{padding-top:clamp(84px,7.4vw,124px);scroll-margin-top:-20px}.o-hd{display:grid;grid-template-columns:repeat(12,1fr);column-gap:var(--gap);align-items:last baseline;margin-bottom:clamp(20px,2vw,32px)}.o-hd h2{grid-column:1/7}.o-hd p{grid-column:7/13;font-size:19px;max-width:52ch;text-wrap:pretty}
.o-row{display:grid;grid-template-columns:8fr 4fr;gap:var(--gap)}.o-row figure{margin:0}.o-row .big img{display:block;width:100%;height:auto}.side{display:grid;grid-template-rows:1fr 1fr;gap:var(--gap)}.blk{background:var(--ink);display:grid;place-items:center}.blk img{width:min(52%,230px)}.sizes{background:#fff;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:28px;padding:20px}.sizes .w{height:34px;width:auto}.sizes p{display:flex;align-items:center;gap:20px;margin:0}
.pat{height:clamp(96px,9.4vw,160px);margin-top:var(--gap);overflow:hidden;background:#fff}.pat img{display:block;width:100%;height:100%;object-fit:cover}.note{margin-top:14px;font-size:19px;font-weight:500}.l-b .head nav{gap:26px}.o-end{height:clamp(80px,8vw,130px)}
@media(max-width:900px){.l-b .head nav{display:none}.o-all{grid-template-columns:1fr 1fr}.o-all span{height:150px}.o-all img{width:66%}.o-hd{display:block}.o-hd p{margin-top:10px}.o-row{grid-template-columns:minmax(0,1fr)}.side{grid-template-columns:1fr 1fr;grid-template-rows:auto}.side>div{min-height:190px;min-width:0}.blk img{width:64%}.sizes .w{height:auto;width:100%}.sizes p{gap:12px}}
@media(max-width:480px){.sizes{padding:12px}.sizes p{gap:8px}.sizes p img:first-child{width:40px;height:40px}}'''
wide=open(D+F+'karlisle-wide.svg',encoding='utf-8').read(); wide=wide[wide.index('<svg'):].replace('<svg','<svg aria-hidden="true"',1)
nav=''.join(f'<a href="#{k}">{n}</a>' for k,n in [('now','Today')]+[(o[0],o[1]) for o in OPT])
page=f'''<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Karlisle logo options</title><meta name="robots" content="noindex"><link rel="icon" href="{M}images/icon.svg"><link rel="stylesheet" href="{M}home.css"><link rel="stylesheet" href="{M}layouts.css"><link rel="stylesheet" href="{M}hover.css"><style>{css}</style></head>
<body class="l-f l-b"><header class="head solid"><a class="logo" href="{M}home.html" aria-label="Karlisle home page">{wide}</a><nav aria-label="Logo options">{nav}</nav></header><main>
<section class="o-top"><h1>Five improved logos</h1><p>All keep the round wave stamp and the wave in the A. The letters are redrawn with even spacing and a cleaner wave.</p><div class="o-all">{tile('now','Today')}{''.join(tile(k,n) for k,n,_,_ in OPT)}</div></section>
{''.join(part(*o) for o in OPT)}{part('now','Today','The logo you have now, on the same things, to compare.','Fourteen waves blur together when small, and the edge looks chipped.')}<div class="o-end"></div></main></body></html>'''
open(D+'logo-options.html','w',encoding='utf-8',newline='\n').write(page); print('docs/brand/logo-options.html')
