"""Prototypes of the top banner, header and footer. Banner A, header B and footer B were chosen and now live in parts.py.
The two pages stay as they were; this no longer runs, because the home page already has its new parts.
  home-frame.html      the whole home page, with a bar to choose a set or mix the parts
  frame-options.html   the four sets one under the other (pictures come from shots of home-frame.html)"""
import os,re
H=os.path.dirname(os.path.abspath(__file__))+'/../docs/mockup/home/'; L='../../brand/logo/final/'
home=open(H+'home.html',encoding='utf-8').read()
if 'parts.css' in home: raise SystemExit('Already chosen: see parts.py')
P=[('ilocos','Ilocos','Tobacco leaf, rum, vanilla'),('elemi','Elemi','Manila elemi, pink pepper, incense'),('ylang-sunrise','Ylang Sunrise','Ylang-ylang, coconut, sea salt'),('burgos-st','Burgos St.','Wet pavement, leather, smoke'),('dalayap','Dalayap','Dalayap zest, green leaf, vetiver'),('saresa','Saresa','Saresa berry, brown sugar, musk')]
SETS=[('a','Quiet','A thin line of text, the name in the middle, and a plain footer with every link.'),
 ('b','Bottle cap','The carved black cap opens and closes the page. The header keeps only Menu, the name and the bag.'),
 ('c','Label','Built like your label: two-color pattern and plain paper. The pattern follows the perfume you choose.'),
 ('d','Big name','A sample set banner with the real vials, a taller header, and the name across the whole footer.')]
x='<button type="button" class="x" aria-label="Close this message">×</button>'
ban=f'''<aside class="ban a" aria-label="Shop message"><p>Free delivery in the Philippines</p>{x}</aside>
<aside class="ban b" aria-label="Shop message"><p>Giving it to someone? Make it a gift for ₱250</p>{x}</aside>
<aside class="ban c" aria-label="Shop message"><p><span>Try all six first, ₱1,450</span><a class="line" href="#set">See the set</a></p>{x}</aside>
<aside class="ban d" aria-label="Shop message"><img src="images/vials.webp" alt="" width="1800" height="1200"><div><div><b>Try all six first</b><p>Six 2 ml vials, one of each perfume, ₱1,450</p></div><a class="line" href="#set">See the set</a></div>{x}</aside>'''
links='<li><a href="#story">Story</a></li><li><a href="#notes">By note</a></li><li><a href="#journal">Journal</a></li><li><a href="#set">Sample set</a></li>'
names=''.join(f'<li><a href="perfume-{k}.html">{n}</a></li>' for k,n,_ in P)
shelf='<div class="shelf" id="shelf"><ul>'+''.join(f'<li><a href="perfume-{k}.html"><img src="images/{k}-s.webp" alt="" loading="lazy"><b>{n}</b><span>{d}</span></a></li>' for k,n,d in P)+'</ul></div>'
big=f'<dialog class="big" aria-label="Menu"><div class="bar"><button class="line" data-shut>Close</button><img src="{L}karlisle-wide.svg" alt="Karlisle"></div><nav class="names" aria-label="Perfumes">'+''.join(f'<a href="perfume-{k}.html" data-p="{k}">{n}</a>' for k,n,_ in P)+'</nav><div class="see" aria-hidden="true">'+''.join(f'<img src="images/{k}.webp" alt="" data-p="{k}" loading="lazy">' for k,_,_ in P)+'</div><nav class="more" aria-label="More">'+re.sub(r'</?li>','',links)+'</nav></dialog>'
say='Karlisle is a concept perfume brand. Orders here are a demo, and nothing is charged.'
cols=lambda first: f'<div class="cols"><div class="c1" data-flat>{first}</div><nav class="c2" aria-label="Perfumes" data-flat><h2>Perfumes</h2><ul>{names}</ul></nav><nav class="c3" aria-label="More pages" data-flat><h2>Explore</h2><ul>{links}</ul></nav><div class="c4" data-flat><h2>Good to know</h2><p>Free delivery in the Philippines. Any order can be a gift for ₱250.</p></div></div>'
foot=f'''<footer class="foot a paper">{cols(f'<img src="{L}karlisle-wide.svg" alt="Karlisle"><p>Six perfumes, one simple bottle.</p>')}<p class="end" data-flat>{say}</p></footer>
<footer class="foot b"><div class="band"></div>{cols(f'<img src="{L}karlisle-white.svg" alt="Karlisle">')}<p class="end">{say}</p></footer>
<footer class="foot c"><div class="band"></div><div class="in"><img class="nm" src="{L}karlisle-name.svg" alt="Karlisle"><ul class="six">{names}</ul><ul class="oth">{links}</ul><p>{say}</p></div></footer>
<footer class="foot d paper">{cols('<p>Six perfumes, one simple bottle.</p>')}<img class="huge" src="{L}karlisle-name.svg" alt="Karlisle"><p class="end" data-flat>{say}</p></footer>'''
pick=lambda key,name: f'<fieldset><legend>{name}</legend>'+''.join(f'<label><input type="radio" name="{key}" value="{k}"><span>{k.upper()}</span></label>' for k,_,_ in SETS)+'</fieldset>'
bar='<form class="mix" aria-label="Choose the parts"><fieldset class="sets"><legend>Set</legend>'+''.join(f'<label><input type="radio" name="set" value="{k}"><span>{k.upper()}. {n}</span></label>' for k,n,_ in SETS)+f'</fieldset>{pick("ban","Banner")}{pick("head","Header")}{pick("foot","Footer")}<a href="frame-options.html">Compare</a></form>'
js='''<script>(()=>{const R=document.documentElement,F=document.querySelector('.mix'),q=new URLSearchParams(location.search),K=['ban','head','foot'],one=s=>document.querySelector(s),all=s=>[...document.querySelectorAll(s)];
const ok=v=>'abcd'.includes(v)&&v?v:'a',mark=()=>{K.forEach(k=>F[k].value=R.dataset[k]);const s=R.dataset.ban;all('.mix [name=set]').forEach(i=>i.checked=i.value===s&&K.every(k=>R.dataset[k]===s));try{history.replaceState(null,'','?'+K.map(k=>k+'='+R.dataset[k]).join('&')+location.hash)}catch{}};
K.forEach(k=>R.dataset[k]=ok(q.get(k)||q.get('set')||'a'));mark();
F.addEventListener('change',e=>{const {name,value}=e.target;(name==='set'?K:[name]).forEach(k=>R.dataset[k]=value);if(name==='set'||name==='ban')R.classList.remove('noban');shut();mark();
 if(name==='foot')scrollTo(0,R.scrollHeight);if(name==='ban'||name==='head')scrollTo(0,0)});
all('.ban .x').forEach(b=>b.addEventListener('click',()=>{R.classList.add('noban');one('.head .logo').focus({preventScroll:true})}));
// the pattern follows the chosen perfume
const art=()=>R.style.setProperty('--art',`url(images/p-${one('[name=hero]:checked').value}-art.webp)`);all('[name=hero]').forEach(i=>i.addEventListener('change',art));art();
// C: the shelf of bottles
const shelf=one('.shelf'),link=one('.head nav a'),head=one('.head');let t;const open=()=>{if(R.dataset.head!=='c'||innerWidth<901)return;clearTimeout(t);shelf.style.setProperty('--at',head.getBoundingClientRect().bottom+'px');shelf.classList.add('on');head.classList.add('solid');link.setAttribute('aria-expanded','true')},shut=()=>{clearTimeout(t);shelf.classList.remove('on');link.removeAttribute('aria-expanded');head.classList.toggle('solid',scrollY>24)},later=()=>{clearTimeout(t);t=setTimeout(shut,220)};
head.after(shelf);[link,shelf].forEach(e=>{e.addEventListener('pointerenter',e=>e.pointerType==='mouse'&&open());e.addEventListener('pointerleave',later)});
link.addEventListener('click',e=>{if(R.dataset.head==='c'&&innerWidth>900){e.preventDefault();open();if(!e.detail)setTimeout(()=>one('.shelf a').focus(),60)}});addEventListener('keydown',e=>{if(e.key==='Escape'&&shelf.classList.contains('on')){shut();link.focus()}});shelf.addEventListener('focusout',e=>{if(!shelf.contains(e.relatedTarget)&&e.relatedTarget!==link)later()});addEventListener('scroll',()=>shelf.classList.contains('on')&&shut(),{passive:true});
// B: the large menu
const big=one('dialog.big'),see=k=>{all('.big [data-p]').forEach(e=>e.classList.toggle('on',e.dataset.p===k))};one('.menub').addEventListener('click',e=>{if(R.dataset.head==='b'){e.stopImmediatePropagation();all('.big img').forEach(i=>i.loading='eager');see(one('[name=hero]:checked').value);big.showModal()}},true);
all('.big .names a').forEach(a=>['pointerenter','focus'].forEach(v=>a.addEventListener(v,()=>see(a.dataset.p))));big.addEventListener('click',e=>{if(e.target.closest('[data-shut],.more a'))big.close()});})()</script>'''
assert home.count('<header class="head">')==1
page=home.replace('<header class="head">',ban+'\n<header class="head">').replace('</svg></a><nav aria-label="Main">',f'</svg><img class="stamp" src="{L}karlisle-stamp-small.svg" alt=""></a><nav aria-label="Main">',1)
i=page.rindex('</footer>')+9; page=page[:i]+foot+shelf+big+page[i:]
page=page.replace('</head>','<link rel="stylesheet" href="frame.css"></head>').replace('</body>',bar+js+'</body>').replace('<title>Karlisle</title>','<title>Karlisle, banner, header and footer</title>')
save=lambda f,t: open(H+f,'w',encoding='utf-8',newline='\n').write(t); save('home-frame.html',page)
art=lambda k,n,d: f'<section id="{k}"><div class="t"><h2>{k.upper()}. {n}</h2><p>{d}</p><a class="btn" href="home-frame.html?set={k}">Try it on the home page</a></div><div class="p"><img src="images/frame-{k}-top.webp" alt="{n}: banner, header and first screen" width="1707" height="560"><img src="images/frame-{k}-foot.webp" alt="{n}: footer" width="1707" height="560"></div></section>'
save('frame-options.html',f'''<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Karlisle, choose the banner, header and footer</title><meta name="robots" content="noindex"><link rel="icon" href="images/icon.svg"><link rel="stylesheet" href="home.css"><link rel="stylesheet" href="layouts.css"><link rel="stylesheet" href="hover.css"><style>
body{{background:#fff}}main{{padding:clamp(30px,3vw,50px) var(--g) 90px}}h1{{font-size:clamp(34px,3.5vw,56px);letter-spacing:-.025em;line-height:1.05}}main>p{{margin-top:12px;font-size:19px;max-width:62ch}}section{{padding-top:clamp(56px,5vw,84px)}}.t{{display:grid;grid-template-columns:3fr 6fr auto;gap:10px var(--gap);align-items:center;margin-bottom:22px}}.t h2{{font-size:clamp(26px,2.2vw,36px)}}.t p{{font-size:19px;max-width:60ch}}.p{{display:grid;grid-template-columns:1fr 1fr;gap:var(--gap)}}.p img{{display:block;width:100%;height:auto;box-shadow:0 0 0 1px var(--line)}}
@media(max-width:900px){{.t,.p{{grid-template-columns:minmax(0,1fr)}}.t .btn{{justify-self:start}}}}</style></head><body class="l-f"><main><h1>Banner, header and footer</h1><p>Four matching sets. Open one on the home page to use it for real, or mix the parts there.</p>{''.join(art(*s) for s in SETS)}</main></body></html>''')
print('home-frame.html, frame-options.html')
