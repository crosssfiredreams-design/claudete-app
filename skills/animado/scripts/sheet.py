import sys, glob, re
from PIL import Image, ImageDraw
pre=sys.argv[1]; out=sys.argv[2]; cols=int(sys.argv[3]) if len(sys.argv)>3 else 2
fs=sorted(glob.glob(pre+'*.jpg'), key=lambda p:int(re.findall(r'(\d+)\.jpg$',p)[0]))
ims=[Image.open(p) for p in fs]; w,h=ims[0].size
rows=(len(ims)+cols-1)//cols; S=Image.new('RGB',(w*cols,h*rows),'black')
for i,(p,im) in enumerate(zip(fs,ims)):
    d=ImageDraw.Draw(im); f=int(re.findall(r'(\d+)\.jpg$',p)[0])
    d.rectangle([0,0,120,22],fill='black'); d.text((4,4),f'{f} ({f/30:.1f}s)',fill='yellow'); S.paste(im,((i%cols)*w,(i//cols)*h))
S.save(out,quality=85)
