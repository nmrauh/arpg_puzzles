import json
from PIL import Image
d=json.load(open('itemuv.json'))
H=lambda s:tuple(int(s[i:i+2],16) for i in (1,3,5))
BASE={'helm_a':'03','chest_a':'03','pants_c':'06','gloves_c':'01','boots_a':'03','gloves_b':'04','gloves_a':'02','shoulders_c':'01','pants_b':'02','shoulders_a':'02','boots_c':'04','shoulders_b':'01'}
MAP={
 'helm_a':{'#aa9266':'#1f2e5c','#745e3f':'#a8743a'},
 'chest_a':{'#745e3f':'#474c52','#aa9266':'#6d747b'},
 'pants_c':{'#417333':'#3e9a2c','#b39f77':'#2a5a22','#5f5447':'#234a1c','#38322c':'#1b3517','#313734':'#1f3a1b'},
 'gloves_c':{'#49667e':'#8ccbeb','#c19b51':'#dbe8f0'},
 'boots_a':{'#aa9266':'#3a3e44','#745e3f':'#25282c'},
 'gloves_b':{'#313734':'#4b3121','#5f5447':'#70513a'},
 'gloves_a':{'#65676a':'#c4552c','#8d3e37':'#ee7a22','#292e33':'#7a3812','#3d4144':'#9a4d1a','#362a23':'#8a4216','#49433a':'#b0601f'},
 'shoulders_c':{'#586065':'#1c1c1e','#49667e':'#ebe3cf','#8b9095':'#1c1c1e','#48352a':'#1a1919'},
 'shoulders_a':{'#3d4144':'#4f555c','#65676a':'#959ca3'},
 'boots_c':{'#38322c':'#5a1f7a','#908f86':'#2ad4ec','#3e4347':'#a44de6'},
 'shoulders_b':{'#5f5447':'#8f9195'},
 'pants_b':{'#49433a':'#4d5229','#292e33':'#33381c','#362a23':'#3d3b21'},
}
for k,m in MAP.items():
    im=Image.open(f"tex/PolygonFantasyHero_Texture_{BASE[k]}_A.png").convert('RGB'); px=im.load(); W,Hh=im.size
    # recolour only swatches this item samples: flood regions of the exact source colour around each sampled texel
    src={H(a):H(b) for a,b in m.items()}
    seen=set()
    for u,v,_ in d[k]['faces']:
        x=min(W-1,int(u%1*W)); y=min(Hh-1,int((1-v%1)*Hh)); c=px[x,y]
        if c not in src or (x,y) in seen: continue
        st=[(x,y)]
        while st:
            a,b=st.pop()
            if (a,b) in seen or not(0<=a<W and 0<=b<Hh): continue
            p=px[a,b]
            if max(abs(p[i]-c[i]) for i in range(3))>6: continue
            seen.add((a,b)); st+= [(a+1,b),(a-1,b),(a,b+1),(a,b-1)]
    for a,b in seen:
        p=px[a,b]; c=min(src,key=lambda s:sum(abs(p[i]-s[i]) for i in range(3)))
        px[a,b]=src[c]
    im.save(f'tex/PolygonFantasyHero_Texture_{k}_A.png',optimize=True); print(k,len(seen))
