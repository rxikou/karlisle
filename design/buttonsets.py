"""Makes the pages for choosing one matching set of button effects.   python buttonsets.py   (after buttonoptions.py)
  button-sets.html   four sets side by side
  home-sets.html     the whole home page, with a bar to switch between them"""
import os,re
H=os.path.dirname(os.path.abspath(__file__))+'/../docs/mockup/home/'
home=open(H+'home.html',encoding='utf-8').read(); options=open(H+'button-options.html',encoding='utf-8').read(); save=lambda f,t: open(H+f,'w',encoding='utf-8',newline='\n').write(t)
SETS=[('a','4','Liquid','Buttons fill with the perfume’s color, like the bottle.'),('b','8','Bottle cap','Black buttons turn into the carved cap. Outline buttons turn into carved paper.'),
 ('c','11','Fine lines','Thin wave lines come in from both ends and leave the words clear.'),('d','3','Logo wave','The small wave from the logo is drawn under the words.')]
logo=re.search(r'<a class="logo".*?</a>',options,re.S).group(0); swatches=re.search(r'<fieldset><legend>Perfume</legend>.*?</fieldset>',options,re.S).group(0)
css='<link rel="stylesheet" href="button-options.css"><link rel="stylesheet" href="button-sets.css">'; MAIN='{'+','.join(f'{k}:"{b}"' for k,b,_,_ in SETS)+'}'

bar='<form class="lab" aria-label="Button set"><fieldset><legend>Set</legend>'+''.join(f'<label><input type="radio" name="set" value="{k}"{" checked" if k=="a" else ""}><span>{k.upper()}. {n}</span></label>' for k,_,n,_ in SETS)+'</fieldset><a href="button-sets.html">Compare all</a></form>'
script=f'''<script src="button-options.js"></script><script>
const MAIN={MAIN}, form=document.querySelector('.lab'), want=form.querySelector(`[value="${{CSS.escape(new URLSearchParams(location.search).get('set')||'a')}}"]`); if(want) want.checked=true;
function apply(){{const k=form.querySelector(':checked').value; document.documentElement.dataset.set=k; document.querySelectorAll('main .btn').forEach(b=>b.dataset.b=MAIN[k]); form.querySelector('a').href='button-sets.html?set='+k; try{{history.replaceState(null,'','?set='+k+location.hash)}}catch{{}}}}
// text buttons and the bag take the colour of the perfume beside them
const colour=()=>{{const c=(s,q)=>document.querySelector(s)?.style.setProperty('--pc',INK[document.querySelector(q).dataset.img]||INK['ylang-sunrise']); c('.c-buy','.c-buy .btn'); c('.hit','.hit .btn')}};
form.addEventListener('change',apply); for(const e of ['change','click','pointerover']) document.addEventListener(e,colour); apply(); colour();
</script>'''
save('home-sets.html',home.replace('</body>',bar+script+'</body>').replace('</head>',css+'</head>').replace('<title>Karlisle</title>','<title>Karlisle, button sets on the home page</title>'))

main=lambda b,t='Add to bag',c='',x='': f'<button type="button" class="btn {c}" data-b="{b}"{x}><i></i><span>{t}</span></button>'
panel=lambda k,b,n,d: f'''<article data-set="{k}"><div class="stage"><div class="play">{main(b,x=' data-try')}<button type="button" class="btn out"><i></i><span>View your bag</span></button><button type="button" class="line">See more</button><span class="count"><button type="button" class="step" aria-label="Remove one">−</button><b>1</b><button type="button" class="step" aria-label="Add one">+</button></span></div>
<dl><div><dt>Normal</dt><dd>{main(b,c='still',x=' tabindex="-1"')}</dd></div><div><dt>Pointed at</dt><dd>{main(b,c='still on',x=' tabindex="-1"')}</dd></div><div><dt>Pressed</dt><dd>{main(b,c='still on down',x=' tabindex="-1"')}</dd></div><div><dt>Added</dt><dd>{main(b,'Added',c='still on',x=' tabindex="-1"')}</dd></div></dl></div>
<label class="choice"><input type="radio" name="set" value="{k}"{' checked' if k=='a' else ''}><span class="dot"></span><span><b>{k.upper()}. {n}</b><span>{d}</span></span></label></article>'''
save('button-sets.html',f'''<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Karlisle, choose the button set</title><meta name="robots" content="noindex"><link rel="icon" href="images/icon.svg"><link rel="stylesheet" href="home.css"><link rel="stylesheet" href="hover.css">{css}
<style>
body{{background:#fff;padding-bottom:110px}}.top{{display:flex;align-items:center;height:76px;padding:0 var(--g)}}main{{padding:clamp(8px,.6vw,12px) var(--g) 0}}
.intro{{display:flex;flex-wrap:wrap;justify-content:space-between;align-items:end;gap:18px 40px}}h1{{font-size:clamp(36px,3.1vw,52px)}}.intro p{{margin-top:10px;max-width:60ch}}.tools{{display:flex;flex-wrap:wrap;gap:14px 34px;align-items:center}}.tools fieldset{{display:flex;flex-wrap:wrap;align-items:center;gap:12px}}.tools legend{{float:left;padding:0;margin-right:6px}}
.sw{{position:relative;display:block;width:28px;height:28px;border-radius:50%;background:var(--s);cursor:pointer}}.sw input{{position:absolute;inset:0;margin:0;width:100%;height:100%;opacity:0;cursor:pointer}}.sw:has(:checked){{box-shadow:0 0 0 3px #fff,0 0 0 5px var(--s)}}.sw:has(:focus-visible){{outline:2px solid var(--ink);outline-offset:7px}}
.all{{display:flex;align-items:center;gap:10px;cursor:pointer}}.all input{{width:20px;height:20px;margin:0;accent-color:var(--ink)}}
form{{display:grid;grid-template-columns:1fr 1fr;gap:38px 20px;margin-top:26px}}.stage{{background:var(--paper);padding:clamp(30px,2.7vw,46px) clamp(16px,2.2vw,38px) 24px}}
.play{{display:flex;flex-wrap:wrap;align-items:center;gap:20px clamp(16px,1.7vw,28px);min-height:60px}}.play .btn{{font-size:19px;padding:15px 28px}}.count{{display:flex;align-items:center;gap:14px}}.count b{{font-weight:500;min-width:1ch;text-align:center}}
dl{{display:grid;grid-template-columns:repeat(4,1fr);gap:12px;margin:clamp(28px,2.4vw,42px) 0 0;padding-top:18px;border-top:1px solid var(--line)}}dt{{font-size:16px;color:#6d6660;margin-bottom:9px}}dd{{margin:0}}dd .btn{{font-size:16px;padding:11px 17px;pointer-events:none}}.down>i{{filter:brightness(.8)}}.down>span{{transform:translateY(1px)}}
.choice{{display:flex;gap:12px;margin-top:14px;cursor:pointer;position:relative}}.choice input{{position:absolute;opacity:0}}.choice b{{display:block;font-size:22px;font-weight:500;line-height:1.25}}.choice b+span{{display:block;font-size:18px;line-height:1.4;margin-top:2px}}
.dot{{flex:none;width:20px;height:20px;margin-top:4px;border:1.5px solid var(--ink);border-radius:50%}}.choice input:checked+.dot{{background:radial-gradient(var(--ink) 48%,#0000 52%)}}.choice input:focus-visible+.dot{{outline:2px solid var(--ink);outline-offset:3px}}
.go{{position:fixed;z-index:6;left:0;right:0;bottom:0;display:flex;flex-wrap:wrap;justify-content:center;gap:8px 28px;background:#fff;border-top:1px solid var(--line);padding:15px var(--g)}}.go a{{font-weight:500;text-underline-offset:5px}}
@media(max-width:1280px){{dl{{grid-template-columns:1fr 1fr}}}}@media(max-width:1000px){{form{{grid-template-columns:minmax(0,1fr)}}}}@media(max-width:480px){{dl{{grid-template-columns:1fr 1fr}}.play .btn{{font-size:17px;padding:14px 20px}}}}
</style></head><body><div class="top">{logo}</div><main id="main"><div class="intro"><div><h1>Choose the button set</h1><p>Point at any button to play it, and press “Add to bag” to see what happens after.</p></div>
<div class="tools">{swatches}<label class="all"><input type="checkbox" id="all">Show all as if pointed at</label></div></div>
<form id="pick" role="radiogroup" aria-label="Button set">{''.join(panel(*s) for s in SETS)}</form></main>
<div class="go"><output aria-live="polite"></output><a href="home-sets.html">Try it on the home page</a></div>
<script src="button-options.js"></script><script>
const pick=document.querySelector('#pick'), want=pick.querySelector(`input[value="${{CSS.escape(new URLSearchParams(location.search).get('set')||'a')}}"]`), parts=[...document.querySelectorAll('.play .btn,.play .line,.play .step')]; if(want) want.checked=true;
function apply(){{const i=pick.querySelector('input:checked'); document.querySelector('.go output').textContent=i.closest('label').querySelector('b').textContent; document.querySelector('.go a').href='home-sets.html?set='+i.value}}
pick.addEventListener('change',apply); pick.addEventListener('submit',e=>e.preventDefault()); apply();
document.querySelector('.tools').addEventListener('change',()=>{{const s=document.querySelector('[name=perfume]:checked').value, on=document.querySelector('#all').checked; dress(document.documentElement,s); parts.forEach(b=>b.classList.toggle('on',on))}});
document.querySelectorAll('[data-try]').forEach(b=>{{b.addEventListener('click',()=>{{const s=b.querySelector('span'); if(s.textContent!=='Added') b.style.minWidth=b.getBoundingClientRect().width+'px'; clearTimeout(b.t); b.classList.add('on'); s.textContent='Added'; b.t=setTimeout(()=>{{s.textContent='Add to bag'; b.classList.toggle('on',document.querySelector('#all').checked)}},1500)}})}});
document.querySelectorAll('.count').forEach(c=>{{const n=c.querySelector('b'); c.querySelectorAll('.step').forEach((b,i)=>b.addEventListener('click',()=>n.textContent=Math.max(1,+n.textContent+(i?1:-1))))}});
</script></body></html>''')
print('button-sets.html, home-sets.html')
