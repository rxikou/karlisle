"""The banner, header, menu and footer that every page shares. Styles are in docs/mockup/home/parts.css.
`at` is the path from the page to docs/mockup/home, `home` is where the menu links go ('' on the home page itself)."""
import os,re
FINAL=os.path.dirname(os.path.abspath(__file__))+'/../docs/brand/logo/final/'
P=[('ilocos','Ilocos'),('elemi','Elemi'),('ylang-sunrise','Ylang Sunrise'),('burgos-st','Burgos St.'),('dalayap','Dalayap'),('saresa','Saresa')]
LINKS=[('story','Story'),('notes','By note'),('journal','Journal'),('set','Sample set')]
SAY='Karlisle is a concept perfume brand. Orders here are a demo, and nothing is charged.'
path=lambda f: re.search(r' d="([^"]+)"',open(FINAL+f+'.svg',encoding='utf-8').read()).group(1)
# the wide logo in two pieces, so the name can fade and leave the stamp
LOGO=f'<span class="lk" aria-hidden="true"><svg class="st" viewBox="0 0 1000 1000"><path d="{path("karlisle-stamp-small")}"/></svg><svg class="nm" viewBox="1856 0 5187 1319"><path transform="translate(1855.9 302.9)" d="{path("karlisle-name")}"/></svg></span>'

BANNER='''<aside class="ban" data-flat aria-label="Shop message"><p>Free delivery in the Philippines</p><button type="button" class="x" aria-label="Close this message">×</button></aside>
<script>try{if(sessionStorage.getItem('karlisle-ban'))document.documentElement.classList.add('noban')}catch{}</script>'''
links=lambda home: ''.join(f'<li><a href="{home}#{i}">{t}</a></li>' for i,t in LINKS)
names=lambda at: ''.join(f'<li><a href="{at}perfume-{k}.html">{n}</a></li>' for k,n in P)

def header(home=''):
    return f'<header class="head h-b"><button type="button" class="menub" aria-haspopup="dialog">Menu</button><a class="logo" href="{home}#top" aria-label="Karlisle home">{LOGO}</a><button type="button" class="bagb" aria-haspopup="dialog">Bag <span data-count>(0)</span></button></header>'

def menu(home='',at='',now='ilocos'):
    return f'<dialog class="menu-all" aria-label="Menu" data-now="{now}"><div class="bar"><button type="button" class="line" data-close>Close</button><span class="logo">{LOGO}</span></div><nav class="names" aria-label="Perfumes"><ul>'+''.join(f'<li><a href="{at}perfume-{k}.html" data-p="{k}">{n}</a></li>' for k,n in P)+'</ul></nav><div class="see" aria-hidden="true">'+''.join(f'<img src="{at}images/{k}.webp" alt="" data-p="{k}" loading="lazy" decoding="async">' for k,_ in P)+f'</div><nav class="more" aria-label="More pages"><ul>{links(home)}</ul></nav></dialog>'

def footer(home='',at='',logo='../../brand/logo/final/'):
    return f'''<footer class="foot"><div class="band"></div><div class="cols"><div class="c1"><img src="{logo}karlisle-white.svg" alt="Karlisle" width="5288" height="3649" loading="lazy"></div><nav class="c2" aria-label="All perfumes"><h2>Perfumes</h2><ul>{names(at)}</ul></nav><nav class="c3" aria-label="Explore"><h2>Explore</h2><ul>{links(home)}</ul></nav><div class="c4"><h2>Good to know</h2><p>Free delivery in the Philippines. Any order can be a gift for ₱250.</p></div></div><p class="end">{SAY}</p></footer>'''
