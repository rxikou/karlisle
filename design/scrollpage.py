"""Makes the page for choosing a scroll effect for each section of the home page.   python scrollpage.py   (after perfumepage.py)
  home-scroll.html   the real home page, with a bar that switches each section between A, B, C and none
Styles are in docs/mockup/home/scroll.css, behaviour in scroll.js."""
import os,re,json,sys
sys.exit("Already chosen: see motion.py. home-scroll.html is kept to look back at.")
H=os.path.dirname(os.path.abspath(__file__))+'/../docs/mockup/home/'
s=open(H+'home.html',encoding='utf-8').read()

# name, then what A, B and C do
PARTS=[('top','First screen','The six names arrive one after another, then the bottle.','The words leave first. The bottle stays a little longer.','The page holds while the six perfumes pass by, one at a time.'),
('story','Waves you can feel','Each photo opens upward from a wave-shaped edge.','The photos drift slowly inside their frames.','The dune fills the screen, then settles into its place.'),
('notes','Notes','The notes arrive in reading order, then the bottle.','The notes darken one by one as you scroll.','The bottle starts in the middle, then moves aside for the notes.'),
('journal','Journal','Light moves across the photo once.','The photos move a little slower than the page.','The page holds while the stories slide sideways.'),
('set','Testers','The six vials fill with perfume, from left to right.','The vials fill as you scroll.','The page holds while the vials fill one at a time, each with its name.'),
('foot','Footer','The footer rises with a wave-shaped edge.','The carved waves drift slowly behind the page.','The page lifts and uncovers the footer underneath.')]
MIX='baabcc' # the suggested mix, one letter per section

hold=lambda k,html: f'<div class="hold" data-part="{k}">{html}</div>'
s,n=re.subn(r'<section [^>]*id="(top|story|notes|journal|set)".*?</section>',lambda m: hold(m[1],m[0]),s,flags=re.S); assert n==5,n
s,n=re.subn(r'<footer class="foot.*?</footer>',lambda m: hold('foot',m[0]),s,flags=re.S); assert n==1,n
s,n=re.subn(r'(<a class="f-lead".*?</a>\s*<div class="f-two">.*?</div></a></div>)',r'<div class="track">\1</div>',s,flags=re.S); assert n==1,n
s=re.sub(r'(<a class="f-read"[^>]*>)(<img[^>]*>)',r'\1<span class="fr">\2</span>',s)

# The empty vials lie over the full ones. Over each glass is a strip that is wiped away from the bottom up, so the perfume rises in it.
# The paper between the glasses (class g) only fades, so the coloured light on it has no straight edge.
W,NAMES=1530,('Ilocos','Elemi','Ylang Sunrise','Burgos St.','Dalayap','Saresa'); strips=tags=''
def strip(i,a,b,c=''): w=b-a; return f'<i{c} style="--i:{i};left:{a/W:.4%};width:{w/W:.4%};background-size:{W/w:.4%} 100%;background-position:{a/(W-w):.4%} 0"></i>'
for i,name in enumerate(NAMES):
    a=148+216*i; strips+=(strip(0,0,a,' class="g"') if not i else '')+strip(i,a,a+121)+strip(i,a+121,a+216 if i<5 else W,' class="g"')
    tags+=f'<li style="--i:{i};left:{216*i/1208:.3%}">{name}</li>'
s,n=re.subn(r'(<div class="vials">.*?)</div>',lambda m: f'{m[1]}<div class="pour" aria-hidden="true">{strips}</div><ul class="tags" aria-hidden="true">{tags}</ul></div>',s,count=1,flags=re.S); assert n==1,n

KIND=(('a','A','Arrives'),('b','B','Follows'),('c','C','Holds'))
bar=f'''<form class="fx" aria-label="Scroll effects"><p class="what" aria-live="polite"></p>
<div class="row1"><button type="button" data-go="-1" aria-label="Section before">‹</button><b></b><button type="button" data-go="1" aria-label="Next section">›</button>
<fieldset><legend class="sr">Effect for this section</legend>{''.join(f'<label><input type="radio" name="fx" value="{k}"><span>{l}. {t}</span></label>' for k,l,t in KIND)}<label><input type="radio" name="fx" value="n"><span>None</span></label></fieldset><button type="button" data-play>Play again</button></div>
<div class="row2"><span>Whole page</span><button type="button" data-all="{MIX}">Suggested mix</button>{''.join(f'<button type="button" data-all="{k*6}">All {l}</button>' for k,l,t in KIND)}<button type="button" data-copy>Copy my choices</button></div></form>'''
s=s.replace('</head>','<link rel="stylesheet" href="scroll.css"></head>').replace('<title>Karlisle</title>','<title>Karlisle, scroll effects to choose from</title>')
s=s.replace('</body>',f'{bar}<script>const FX={json.dumps(dict(mix=MIX,parts=[dict(k=k,n=n,a=a,b=b,c=c) for k,n,a,b,c in PARTS]),ensure_ascii=False)}</script><script src="scroll.js"></script></body>')
open(H+'home-scroll.html','w',encoding='utf-8',newline='\n').write(s); print('home-scroll.html')
