# Colour grade and export for the site
import os,sys,json
from PIL import Image,ImageEnhance,ImageFilter,ImageChops
F='/home/claude/studio/out/final/'; O='/home/claude/shabnam-photo/img/'
def grade(i): i=i.convert('RGB'); i=ImageEnhance.Color(i).enhance(1.14); i=i.point([min(255,max(0,round(255*((x/255)**.94+.045*__import__('math').sin((x/255-.5)*6.283))))) for x in range(256)]*3); return i.filter(ImageFilter.UnsharpMask(1.0,22,3))
def out(i,n,q=88): i.save(O+n+'.webp',quality=q,method=6)
for n,o in(('heroL','hero-L'),('heroP','hero-P'),('familyL','family-L'),('familyP','family-P')):
    if os.path.exists(F+n+'.png'): i=grade(Image.open(F+n+'.png')); out(i if i.width==1600 else i.resize((900,1600),Image.LANCZOS),o)
for p in json.load(open('/home/claude/studio/products.json')):
    if os.path.exists(F+p['id']+'.png'): out(grade(Image.open(F+p['id']+'.png')),p['id'])
for k,base,(x,y,w,h) in(('L','heroL',(.6,0,.32,.88)),('P','heroP',(.12,0,.88,.58))):
    for n in range(1,17):
        q=F+f'{k}{n:02d}.png'
        if not os.path.exists(q): continue
        fr=Image.open(q).convert('RGB'); W,H=fr.size; B=Image.open(F+base+'.png').convert('RGB'); bw,bh=B.size; b=B.crop((round(x*bw),round(y*bh),round((x+w)*bw),round((y+h)*bh))).resize((W,H),Image.LANCZOS)
        e=14; m=Image.new('L',(W,H),0); m.paste(255,(e if x else 0,0,W-e if x+w<.999 else W,H-e)); m=m.filter(ImageFilter.GaussianBlur(e/2)); 
        out(grade(Image.composite(fr,b,m)),f'lift/{k}{n:02d}',84)
