"""Makes the two pages for choosing the button's hover design, from the finished home page.   python buttonoptions.py   (after perfumepage.py)
  button-options.html   the twelve designs side by side
  home-buttons.html     the whole home page, with a bar to switch between them"""
import os,re
H=os.path.dirname(os.path.abspath(__file__))+'/../docs/mockup/home/'
home=open(H+'home.html',encoding='utf-8').read(); save=lambda f,t: open(H+f,'w',encoding='utf-8',newline='\n').write(t)
B=[('Quiet waves',[('1','Carved','Faint carved waves fade in. This is on the home page now.'),('2','Drawn lines','Thin wave lines are drawn from left to right.'),('3','Logo wave','The small wave from the logo appears under the words.'),('11','Makes room','Lines come in from both ends and leave the words clear.')]),
 ('Color and fill',[('4','Fills up','The perfume’s color rises like liquid in the bottle.'),('6','Sweeps across','A wavy edge follows your pointer in, and leaves on the side you leave.'),('9','Label','A strip of the perfume’s own label slides in.'),('5','Drains out','The black sinks away and leaves an outline.')]),
 ('Shape and texture',[('8','Bottle cap','The button turns into the carved metal of the cap.'),('7','Follows you','Carved waves show only near your pointer.'),('10','Wavy edges','The straight top and bottom become waves.'),('12','Echo','Two thin waves appear below the button.')])]
n=0; NUM={}
for _,items in B:
    for k,_,_ in items: n+=1; NUM[k]=n # shown in order, 1 to 12
INK={'ilocos':('Ilocos','#8f4f1d'),'elemi':('Elemi','#8a6100'),'ylang-sunrise':('Ylang Sunrise','#985900'),'burgos-st':('Burgos St.','#3a5578'),'dalayap':('Dalayap','#4d7410'),'saresa':('Saresa','#a81f3c')}
logo=re.search(r'<a class="logo".*?</a>',home,re.S).group(0).replace('href="#top"','href="home.html"')

flat=[(k,NUM[k],t) for _,items in B for k,t,_ in items]
bar='<form class="lab" aria-label="Button design"><fieldset><legend>Button</legend>'+''.join(f'<label title="{t}"><input type="radio" name="b" value="{i}" data-k="{k}" aria-label="{i}. {t}"{" checked" if i==1 else ""}><span>{i}</span></label>' for k,i,t in flat)+'</fieldset><a href="button-options.html">Compare all</a></form>'
script='''<script src="button-options.js"></script><script>
const form=document.querySelector('.lab'), want=form.querySelector(`[value="${CSS.escape(new URLSearchParams(location.search).get('b')||'1')}"]`); if(want) want.checked=true;
function apply(){const i=form.querySelector(':checked'); document.querySelectorAll('main .btn').forEach(b=>b.dataset.b=i.dataset.k); form.querySelector('a').href='button-options.html?b='+i.value; try{history.replaceState(null,'','?b='+i.value+location.hash)}catch{}}
form.addEventListener('change',apply); apply();
</script>'''
save('home-buttons.html',home.replace('</body>',bar+script+'</body>').replace('</head>','<link rel="stylesheet" href="button-options.css"></head>').replace('<title>Karlisle</title>','<title>Karlisle, button designs on the home page</title>'))

card=lambda k,t,d: f'''<article><div class="stage"><button type="button" class="btn" data-b="{k}"><i></i><span>Add to bag</span></button></div><label class="choice"><input type="radio" name="b" value="{NUM[k]}"{' checked' if NUM[k]==1 else ''}><span class="dot"></span><span><b>{NUM[k]}. {t}</b><span>{d}</span></span></label></article>'''
save('button-options.html',f'''<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Karlisle, choose the button design</title><meta name="robots" content="noindex"><link rel="icon" href="images/icon.svg"><link rel="stylesheet" href="home.css"><link rel="stylesheet" href="hover.css"><link rel="stylesheet" href="button-options.css">
<style>
body{{background:#fff;padding-bottom:120px}}.top{{display:flex;align-items:center;height:76px;padding:0 var(--g)}}main{{padding:clamp(12px,1vw,18px) var(--g) 0}}
h1{{font-size:clamp(36px,3.3vw,54px)}}main>p{{margin-top:12px;max-width:62ch}}.tools{{display:flex;flex-wrap:wrap;align-items:center;gap:14px 34px;margin-top:20px}}.tools fieldset{{display:flex;flex-wrap:wrap;align-items:center;gap:12px}}.tools legend{{float:left;padding:0;margin-right:6px}}
.sw{{position:relative;display:block;width:30px;height:30px;border-radius:50%;background:var(--s);cursor:pointer}}.sw input{{position:absolute;inset:0;margin:0;width:100%;height:100%;opacity:0;cursor:pointer}}.sw:has(:checked){{box-shadow:0 0 0 3px #fff,0 0 0 5px var(--s)}}.sw:has(:focus-visible){{outline:2px solid var(--ink);outline-offset:7px}}
.all{{display:flex;align-items:center;gap:10px;cursor:pointer}}.all input{{width:20px;height:20px;margin:0;accent-color:var(--ink)}}
h2{{font-size:clamp(26px,2.1vw,34px);margin-top:clamp(40px,3.4vw,58px)}}.four{{display:grid;grid-template-columns:repeat(4,1fr);gap:32px 20px;margin-top:18px}}
.stage{{background:var(--paper);height:clamp(170px,13vw,220px);display:grid;place-items:center}}.stage .btn{{font-size:19px;padding:16px 32px}}
.choice{{display:flex;gap:12px;margin-top:14px;cursor:pointer;position:relative}}.choice input{{position:absolute;opacity:0}}.choice b{{display:block;font-size:21px;font-weight:500;line-height:1.25}}.choice b+span{{display:block;font-size:17px;line-height:1.4;margin-top:3px;max-width:34ch}}
.dot{{flex:none;width:20px;height:20px;margin-top:3px;border:1.5px solid var(--ink);border-radius:50%}}.choice input:checked+.dot{{background:radial-gradient(var(--ink) 48%,#0000 52%)}}.choice input:focus-visible+.dot{{outline:2px solid var(--ink);outline-offset:3px}}.choice:hover .dot{{box-shadow:0 0 0 4px var(--paper)}}
.go{{position:fixed;z-index:6;left:0;right:0;bottom:0;display:flex;flex-wrap:wrap;justify-content:center;align-items:center;gap:8px 28px;background:#fff;border-top:1px solid var(--line);padding:16px var(--g)}}.go a{{font-weight:500;text-underline-offset:5px}}
@media(max-width:1100px){{.four{{grid-template-columns:1fr 1fr}}}}@media(max-width:600px){{.four{{gap:26px 10px}}.stage{{height:150px}}.stage .btn{{font-size:17px;padding:14px 22px}}.choice{{gap:8px}}.choice b{{font-size:18px}}.choice b+span{{font-size:16px}}}}
</style></head><body><div class="top">{logo}</div><main id="main"><h1>Choose the button design</h1><p>Point at a button to play it, or tap it on a phone. Each one plays once and then stays still.</p>
<div class="tools"><fieldset><legend>Perfume</legend>{''.join(f'<label class="sw" style="--s:{c}" title="{n}"><input type="radio" name="perfume" value="{s}" aria-label="{n}"{" checked" if s=="ylang-sunrise" else ""}></label>' for s,(n,c) in INK.items())}</fieldset><label class="all"><input type="checkbox" id="all">Show all of them as if pointed at</label></div>
<form id="pick">{''.join(f'<h2 id="g{i}">{g}</h2><div class="four" role="radiogroup" aria-labelledby="g{i}">{"".join(card(*x) for x in items)}</div>' for i,(g,items) in enumerate(B))}</form></main>
<div class="go"><output aria-live="polite"></output><a href="home-buttons.html">Try it on the home page</a></div>
<script src="button-options.js"></script><script>
const pick=document.querySelector('#pick'), want=pick.querySelector(`[value="${{CSS.escape(new URLSearchParams(location.search).get('b')||'1')}}"]`), buttons=[...document.querySelectorAll('.stage .btn')]; if(want) want.checked=true;
function apply(){{const i=pick.querySelector('input:checked'); document.querySelector('.go output').textContent=i.closest('label').querySelector('b').textContent; document.querySelector('.go a').href='home-buttons.html?b='+i.value}}
pick.addEventListener('change',apply); pick.addEventListener('submit',e=>e.preventDefault()); apply();
document.querySelector('.tools').addEventListener('change',()=>{{const s=document.querySelector('[name=perfume]:checked').value, on=document.querySelector('#all').checked; buttons.forEach(b=>{{dress(b,s); b.classList.toggle('on',on)}})}});
</script></body></html>''')
print('button-options.html, home-buttons.html')
