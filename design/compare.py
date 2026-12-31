"""Before and after page for the realism test: docs/brand/realism.html.    python compare.py"""
import os
from PIL import Image
D=os.path.dirname(os.path.abspath(__file__)); G=D+'/../docs/brand/images/realism'; os.makedirs(G,exist_ok=True)
a,b=Image.open(D+'/build/s-saresa-d.png').convert('RGB'),Image.open(D+'/build/x-saresa-d.png').convert('RGB'); a.save(G+'/before.webp',quality=90,method=6); b.save(G+'/after.webp',quality=90,method=6); print(a.size,b.size)
html='''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Karlisle: realism test</title><style>
@FONT@
*{box-sizing:border-box}body{margin:0;background:#fff;color:#191615;font:400 17px/1.6 Jost,sans-serif}main{max-width:1500px;margin:auto;padding:24px 28px 32px}h1{font-weight:500;font-size:clamp(28px,3vw,40px);line-height:1.15;margin:0 0 8px}p{margin:0 0 22px;max-width:none}
.c{position:relative;aspect-ratio:3/2;width:min(100%,calc((100vh - 170px)*1.5));min-width:min(100%,640px);overflow:hidden;background:#f3f1ec}.c img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;display:block}.c .n{clip-path:inset(0 0 0 var(--x,50%))}.c i{position:absolute;top:0;bottom:0;left:var(--x,50%);width:2px;margin-left:-1px;background:#fff;pointer-events:none}.c i:after{content:"";position:absolute;top:50%;left:50%;width:44px;height:44px;margin:-22px;border-radius:50%;background:#fff;box-shadow:0 1px 8px #0004}
.c input{position:absolute;inset:0;width:100%;height:100%;opacity:0;cursor:ew-resize;margin:0;touch-action:pan-y}.c:has(:focus-visible){outline:3px solid #191615;outline-offset:3px}.c span{position:absolute;top:16px;background:#fff;padding:3px 12px;pointer-events:none}.c .l{left:16px}.c .r{right:16px}</style></head><body><main>
<h1>Realism test: Saresa close-up</h1><p>Drag across the picture to compare. The new version uses real aratilis leaves, petals and skin cut from photos.</p>
<div class="c"><img src="images/realism/before.webp" alt="Before: the first Saresa close-up"><img class="n" src="images/realism/after.webp" alt="After: the realistic Saresa close-up"><i></i><span class="l">Before</span><span class="r">After</span><input type="range" min="0" max="100" value="50" step=".1" aria-label="Compare before and after"></div>
</main><script>const c=document.querySelector('.c');c.querySelector('input').oninput=e=>c.style.setProperty('--x',e.target.value+'%')</script></body></html>'''
g=open(D+'/../docs/brand/gallery.html',encoding='utf-8').read(); i=g.find('@font-face'); font=g[i:g.index('}',i)+1] if i>=0 else ''; open(D+'/../docs/brand/realism.html','w',encoding='utf-8',newline='\n').write(html.replace('@FONT@',font))
