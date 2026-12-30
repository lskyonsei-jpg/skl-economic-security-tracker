"""밤의 지구 사진: shots/land.json, cities.json 으로 assets/voyage/night.webp, night_m.webp 를 그린다.

python night.py [--out 폴더]   먼저 node night.mjs 를 실행한다. 난수 씨앗이 고정되어 있어 같은 재료에서 같은 그림이 나온다
"""
import json, sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter
HERE=Path(__file__).resolve().parent; SHOTS=HERE/'shots'
OUT=Path(sys.argv[sys.argv.index('--out')+1]) if '--out' in sys.argv else HERE.parents[1]/'assets'/'voyage'
W,H=4096,2048; rng=np.random.default_rng(3)
g=json.load(open(SHOTS/'land.json',encoding='utf-8')); im=Image.new('L',(W,H),0); d=ImageDraw.Draw(im)
def rings(r):          # 날짜변경선을 넘는 고리는 경도를 이어 붙인 뒤 좌우로 한 바퀴씩 옮겨 그린다
    o=[list(r[0])]
    for x,y in r[1:]:
        while x-o[-1][0]>180: x-=360
        while x-o[-1][0]<-180: x+=360
        o.append([x,y])
    if abs(o[-1][0]-o[0][0])>180: q=-90 if o[0][1]<0 else 90; o+=[[o[-1][0],q],[o[0][0],q]]
    return [[((x+180+k)/360*W,(90-y)/180*H) for x,y in o] for k in (-360,0,360)]
feats=g['features'] if g['type']=='FeatureCollection' else [g]
for v in (255,0):
    for f in feats:
        G=f['geometry']; P=G['coordinates'] if G['type']=='MultiPolygon' else [G['coordinates']]
        for p in P:
            for r in (p[:1] if v else p[1:]):
                for q in rings(r): d.polygon(q,fill=v)
land=np.asarray(im.filter(ImageFilter.GaussianBlur(.8)),float)/255
L=np.zeros((3,H,W),np.float32)
for lon,lat,pop,k in json.load(open(SHOTS/'cities.json',encoding='utf-8')):
    x=(lon+180)/360*W; y=(90-lat)/180*H; e=(pop/1e6)**.62; st=1/max(.3,np.cos(np.radians(lat)))
    n=int(3+min(420,e*70)); r=.55+2.7*(pop/1e6)**.36          # 큰 도시는 점 여러 개로 퍼뜨린다
    ang=rng.uniform(0,6.283,n); rr=np.abs(rng.normal(0,r,n))
    xi=np.clip((x+np.cos(ang)*rr*st).astype(int),0,W-1); yi=np.clip((y+np.sin(ang)*rr).astype(int),0,H-1)
    np.add.at(L[k],(yi,xi),(.10+.55*min(1,(pop/3e5)**.5))*np.exp(-rr/(r*1.6)))
out=[]
for a in L:
    a=1-np.exp(-a*1.5); i=Image.fromarray((a*255).astype('uint8')); b=np.asarray(i.filter(ImageFilter.GaussianBlur(3.2)),float)/255
    out.append(np.clip(a*.9+b*.7,0,1)*np.clip(land*1.6,0,1))
o,us,cn=out
base=land*.14
img=np.stack([base+o*.86, base+us*.86, base+cn*.86],-1)   # R 그 밖, G 미국, B 중국. 세 값의 공통 바닥이 육지
im=Image.fromarray((np.clip(img,0,1)*255).astype('uint8'))
for w,q,n in ((4096,62,'night'),(2048,66,'night_m')):
    p=OUT/f'{n}.webp'; (im if w==W else im.resize((w,w//2),Image.LANCZOS)).save(p,quality=q,method=6); print(p.name,p.stat().st_size)
