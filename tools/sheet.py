import sys
from PIL import Image
B={'malta':'#FFE3C4','kheera':'#DDF3CC','anaar':'#FFD3DA','tarbooz':'#FFD9DB','aam':'#FFEDB8','jamun':'#E8D6F3','nariyal':'#E4F0EA','nimbu':'#F2F8C4'}
ids=sys.argv[1:]; w,h=440,528; n=min(len(ids),4); c=Image.new('RGB',(n*w,-(-len(ids)//n)*h))
for i,k in enumerate(ids):
    t=Image.new('RGB',(w,h),B[k.split('-')[0]]); m=Image.open(f'img/{k}.webp').resize((w,h)); t.paste(m,(0,0),m); c.paste(t,(i%n*w,i//n*h))
c.save('/home/claude/work/pk.png')
