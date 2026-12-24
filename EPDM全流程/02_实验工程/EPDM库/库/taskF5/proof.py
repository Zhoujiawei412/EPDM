from core import *
from PIL import Image,ImageDraw
imgs=sorted((P/'figures').glob('*.png'))
for j in range(0,len(imgs),6):
 s=Image.new('RGB',(1060,1100),'#eff2f4')
 for i,p in enumerate(imgs[j:j+6]):
    with Image.open(p) as im:
        im.thumbnail((522,356))
        s.paste(im,(i%2*530,i//2*365))
 s.save(P/('proof'+str(j//6)+'.png'))
