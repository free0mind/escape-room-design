# contact sheets of rendered frames, not editing original assets
from PIL import Image,ImageDraw
from pathlib import Path
import sys
files=sys.argv[4:]
w=int(sys.argv[2]);h=w*9//16;cols=int(sys.argv[3]);rows=(len(files)+cols-1)//cols
o=Image.new('RGB',(w*cols,(h+20)*rows),'#222222');draw=ImageDraw.Draw(o)
for i,p in enumerate(files):
 a=Image.open(p).convert('RGB');a.thumbnail((w,h));x=i%cols*w;y=i//cols*(h+20);o.paste(a,(x,y));draw.text((x+5,y+h+1),Path(p).stem,fill='#ffffff')
o.save(sys.argv[1])
