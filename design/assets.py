"""Downloads the scans the perfume scenes use, from polyhaven.com. All of them are CC0: free for any use, no credit needed.

    python assets.py    fills design/assets/ (about 300 MB, not kept in git)
"""
import json, os, urllib.request
from concurrent.futures import ThreadPoolExecutor
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'assets')
MODELS=dict(food_lime_01='4k',bark_debris_01='2k',dry_branches_medium_01='2k',lambis_shell='2k',namaqualand_stones_01='2k')
TEXTURES=dict(coast_sand_01='4k',aerial_beach_01='4k',cobblestone_floor_08='4k',brown_leather='2k',palm_bark='2k',dark_wood='2k',beige_wall_001='4k')
SKIES=dict(aarfontein_sunrise='4k',alkantstrand_sunrise='4k',cobblestone_street_night='4k',ferndale_studio_01='2k',photo_studio_loft_hall='2k')
def get(u): return urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'Mozilla/5.0'}),timeout=120).read()
def files(n): return json.loads(get(f'https://api.polyhaven.com/files/{n}'))
def save(u,p):
    if os.path.exists(p): return
    os.makedirs(os.path.dirname(p),exist_ok=True); d=get(u); open(p,'wb').write(d)
jobs=[]
def model(n,k):
    f=files(n)['gltf'][k]['gltf']; jobs.append((f['url'],f'{R}/{n}/{n}.gltf')); jobs.extend((v['url'],f'{R}/{n}/{p}') for p,v in f['include'].items())
def texture(n,k):
    f=files(n)
    for a,b in (('Diffuse','col'),('nor_gl','nor'),('Rough','rough'),('Displacement','disp')):
        if a in f: jobs.append((f[a][k]['jpg' if 'jpg' in f[a][k] else 'png']['url'],f'{R}/{n}/{b}.'+('jpg' if 'jpg' in f[a][k] else 'png')))
def sky(n,k): jobs.append((files(n)['hdri'][k]['hdr']['url'],f'{R}/{n}.hdr'))
if __name__=='__main__':
    for d,g in ((MODELS,model),(TEXTURES,texture),(SKIES,sky)):
        for n,k in d.items():
            try: g(n,k)
            except Exception as e: print('missing',n,e)
    with ThreadPoolExecutor(8) as p: list(p.map(lambda j:save(*j),jobs))
    print(len(jobs),'files')
