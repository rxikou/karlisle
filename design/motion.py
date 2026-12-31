"""The chosen scroll effects, put into the home page by layouts.py. Styles are in docs/mockup/home/motion.css, behaviour in motion.js.
First screen: the words leave first.  Waves: photos open from a wave-shaped edge, once.  Notes: they darken one by one.
Journal: photos move slower than the page.  Testers: the vials fill.  Footer: the page uncovers it."""
import re

# The empty vials lie over the full ones. Over each glass is a strip that is wiped away from the bottom up, so the perfume rises in it.
# The paper between the glasses (class g) only fades, so the coloured light on it has no straight edge.
W=1530
def strip(i,a,b,c=''): w=b-a; return f'<i{c} style="--i:{i};left:{a/W:.4%};width:{w/W:.4%};background-size:{W/w:.4%} 100%;background-position:{a/(W-w):.4%} 0"></i>'
def pour():
    out=strip(0,0,148,' class="g"')
    for i in range(6): a=148+216*i; out+=strip(i,a,a+121)+strip(i,a+121,a+216 if i<5 else W,' class="g"')
    return f'<div class="pour" aria-hidden="true">{out}</div>'

def once(s,a,b): assert s.count(a)==1,(s.count(a),a); return s.replace(a,b)
def apply(s):
    s,n=re.subn(r'(<div class="vials"><img[^>]*>)</div>',lambda m: m[1]+pour()+'</div>',s); assert n==1,n
    s,n=re.subn(r'(<a class="f-read"[^>]*>)(<img[^>]*>)',r'\1<span class="fr">\2</span>',s); assert n==2,n
    k=iter(range(99)); s=re.sub(r'<li>(<button style="--c:)',lambda m: f'<li style="--i:{next(k)}">{m[1]}',s); assert next(k)==18
    s=once(s,'</head>','<link rel="stylesheet" href="motion.css"></head>')
    return once(s,'</body>','<script src="motion.js"></script></body>')
