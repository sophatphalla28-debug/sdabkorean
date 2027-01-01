"""Trace the chosen logo picture to vector and make the icon files. python3 tools/make_logo.py PICTURE"""
import sys,pathlib,potrace,numpy as np
from PIL import Image
site=pathlib.Path(__file__).resolve().parent.parent/'site'
im=Image.open(sys.argv[1]).convert('RGB');k=2
a=np.asarray(im.resize((im.width*k,im.height*k),Image.LANCZOS)).astype(int)
mask=a[:,:,0]>128
ys,xs=np.where(mask);x0,x1,y0,y1=xs.min(),xs.max()+1,ys.min(),ys.max()+1
pl=potrace.Bitmap(~mask).trace(turdsize=60,alphamax=1.0,opttolerance=0.5)
S=512/max(x1-x0,y1-y0);W=(x1-x0)*S;H=(y1-y0)*S
f=lambda p:f'{(p.x-x0)*S:.1f} {(p.y-y0)*S:.1f}'
d=''
for c in pl:
    d+='M'+f(c.start_point)
    for s in c.segments:d+=('L'+f(s.c)+'L'+f(s.end_point)) if s.is_corner else 'C'+f(s.c1)+' '+f(s.c2)+' '+f(s.end_point)
    d+='Z'
(site/'logo.svg').write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W:.0f} {H:.0f}"><path fill="#f0b43c" fill-rule="evenodd" d="{d}"/></svg>\n')
m=(512-W*.8)/2,(512-H*.8)/2
(site/'icon.svg').write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 512 512"><rect width="512" height="512" rx="104" fill="#191919"/><g transform="translate({m[0]:.1f} {m[1]:.1f}) scale(.8)"><path fill="#f0b43c" fill-rule="evenodd" d="{d}"/></g></svg>\n')
print(len(d),round(W),round(H))
