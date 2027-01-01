"""Mockups of buying: sample set, bag with a gift message, checkout and the order page.   python buypages.py [pictures]
Writes docs/mockup/home/{sample-set,checkout,order}.html and buy.js. Styles are in buy.css. Render first, with Blender's Python:
  FINAL=1 python bottle.py 100 260 gift-0 ; FINAL=1 python bottle.py 100 280 sampler-0 sampler-1"""
import os,re,sys,json,parts
R=os.path.dirname(os.path.abspath(__file__)); H=R+'/../docs/mockup/home/'
if 'pictures' in sys.argv:
    from PIL import Image
    from PIL import ImageFilter
    import numpy as np
    op=lambda n: Image.open(f'{R}/build/{n}.png').convert('RGB'); px=lambda i: np.asarray(i).astype(float)
    # the empty table under the same light says how to make the background exactly the page's paper colour
    a=px(op('r-sampler-0'))*(np.array((243,241,236),float)/px(op('r-sampler-1').filter(ImageFilter.GaussianBlur(40)))); a=np.where(a>240,240+15*(1-np.exp(-(a-240)/15)),a)
    im=Image.fromarray(np.clip(a+np.random.default_rng(1).normal(0,.8,a.shape[:2]+(1,))+.5,0,255).astype('uint8')); im.save(H+'images/sampler.webp',quality=90,method=6)
    w,h=im.size; im.crop((int(.15*w),int(.02*h),int(.81*w),int(.98*h))).resize((252,round(252*.96*h/(.66*w))),Image.LANCZOS).save(H+'images/sampler-s.webp',quality=88,method=6)
    op('r-gift-0').resize((1400,980),Image.LANCZOS).save(H+'images/gift.webp',quality=90,method=6)
home=open(H+'home.html',encoding='utf-8').read(); K=json.loads(re.search(r'KARLISLE=(\{.*?\})</script>',home).group(1)); S=list(K)
COLOR=dict(zip(S,('#6f5420','#8a6100','#985900','#3a5578','#4d7410','#a81f3c')))
for s in S: K[s]['c']=COLOR[s]
# ---- the shared script: everything from home.js except its small bag
js=open(H+'home.js',encoding='utf-8').read(); a=js.index('// A small working bag'); b=js.index("$('.bagb')"); tail=js[b:]
old="if (e.target === d || e.target.closest('[data-close], .menu a')) d.close();"; assert old in tail
tail=tail.replace(old,"if ((e.target === d && e.clientX < d.offsetLeft) || e.target.closest('[data-close], .menu a')) d.close();")
tail=tail.replace("$('.menub').addEventListener","$('.menub')?.addEventListener"); top=js[:a]; top=top[:top.index('// Choosing a perfume swaps')]
open(H+'buy.js','w',encoding='utf-8',newline='\n').write('// Written by design/buypages.py\n'+top+open(R+'/buy-bag.js',encoding='utf-8').read()+tail)
HF='home.html'
GIFT='<div class="giftbox" data-giftbox></div>'
BAG=f'<dialog class="bag" aria-labelledby="bagt"><div class="dh"><h2 id="bagt">Your bag</h2><button type="button" class="line" data-close>Close</button></div><p class="none">Your bag is empty.</p><div class="mid"><ul data-lines></ul>{GIFT}</div><div class="tot"><p><span>Total</span><b data-total></b></p><p class="small">Free delivery in the Philippines</p><a class="btn" href="checkout.html">Checkout</a></div></dialog>'
def page(f,title,body,cls='',head=None,ban=None,foot=True,bag=True):
    open(H+f,'w',encoding='utf-8',newline='\n').write(f'''<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{title} | Karlisle</title><meta name="robots" content="noindex"><link rel="icon" href="images/icon.svg">{''.join(f'<link rel="stylesheet" href="{c}.css">' for c in ('home','layouts','hover','parts','buy'))}</head>
<body class="l-f l-b {cls}"><a class="skip" href="#main">Skip to content</a>{'' if cls=='still' else '<canvas id="waves" aria-hidden="true"></canvas>'}
{ban or parts.BANNER}
{head or parts.header(HF)}
<main id="main">{body}</main>
{parts.footer(HF) if foot else f'<footer class="end">{parts.SAY}</footer>'}
{parts.menu(HF) if not head else ''}{BAG if bag else ''}<p class="sr" role="status"></p>
<script>const KARLISLE={json.dumps(K,ensure_ascii=False)}</script>{'' if cls=='still' else '<script src="waves.js"></script>'}<script src="buy.js"></script></body></html>
''')
# ---- sample set
names=''.join(f'<li><a href="perfume-{s}.html" style="--c:{K[s]["c"]}"><b>{K[s]["n"]}</b><span>{K[s]["d"]}</span></a></li>' for s in S)
page('sample-set.html','Sample set',f'''<section class="s-top paper" id="top">
<div class="s-say" data-flat><h1>Try all six</h1><p>One 2 ml vial of each perfume, to wear at home before you choose a bottle.</p></div>
<img class="boxpic s-box" src="images/sampler.webp" alt="An open white box with six vials, one of each perfume, and the Karlisle logo inside the lid" width="1800" height="1350" fetchpriority="high">
<ul class="s-list" data-flat>{names}</ul>
<div class="s-buy" data-flat><div class="buy"><span>₱1,450</span><button type="button" class="btn" data-addset>Add to bag</button></div></div></section>''')
# ---- checkout
field=lambda i,l,x='',c='': f'<div class="fd {c}"><label for="{i}">{l}</label><input id="{i}" name="{i}" required {x}><p class="er" id="{i}-e" hidden></p></div>'
ban='<aside class="ban demo" aria-label="About this shop"><p>Demo shop. Nothing is charged, sent or saved.</p></aside>'
head=f'<header class="head h-b"><button type="button" class="bagb" aria-haspopup="dialog">Back to bag</button><a class="logo" href="{HF}" aria-label="Karlisle home">{parts.LOGO}</a><span data-count hidden></span></header>'
page('checkout.html','Checkout',f'''<div class="k" id="top"><form class="k-form" novalidate><div class="k-head"><h1>Checkout</h1><button type="button" class="line" data-sample>Fill in sample details</button></div>
<section><h2>Contact</h2>{field('email','Email','type="email" autocomplete="email" maxlength="254"')}</section>
<section><h2>Delivery</h2>{field('name','Full name','autocomplete="name" maxlength="120"')}{field('address','Address','autocomplete="street-address" maxlength="300"')}<div class="pair">{field('city','City','autocomplete="address-level2" maxlength="120"')}{field('postal','Postal code','inputmode="numeric" autocomplete="postal-code" maxlength="4"')}</div></section>
<section><h2>Gift</h2>{GIFT}</section>
<section class="pay"><h2>Payment</h2><p>This is a test payment. You choose how it ends, and no card is needed.</p><p class="er" data-declined hidden role="alert">The payment was declined. Nothing was charged, and your bag is still here.</p><div class="two"><button class="btn" value="pay">Pay <span data-total></span></button><button class="line" value="decline">Try a declined payment</button></div></section></form>
<aside class="k-sum" aria-label="Your order"><details open><summary><h2>Your order</h2><b data-total></b></summary><ul data-sum></ul><dl><div data-giftrow><dt>Gift wrapping and card</dt><dd>₱250</dd></div><div><dt>Delivery</dt><dd>Free</dd></div><div class="all"><dt>Total</dt><dd data-total></dd></div></dl></details></aside></div>''',cls='still',head=head,ban=ban,foot=False)
# ---- order
page('order.html','Your order',f'''<section class="o paper" id="top"><div class="o-say" data-flat><h1>Thank you</h1><p>Your order is in. In a real shop we would start packing it now. This one is a demo, so nothing will be sent.</p><p class="small">Order <span data-no></span></p><a class="btn" href="{HF}">Back to the perfumes</a></div>
<div class="o-pic" data-pic></div><div class="o-list" data-flat><h2>What you ordered</h2><ul data-sum></ul><dl><div data-giftrow><dt>Gift wrapping and card</dt><dd>₱250</dd></div><div><dt>Delivery</dt><dd>Free</dd></div><div class="all"><dt>Total</dt><dd data-total></dd></div></dl></div></section>''')
print('sample-set.html, checkout.html, order.html, buy.js')
