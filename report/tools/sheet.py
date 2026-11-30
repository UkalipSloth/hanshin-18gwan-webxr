import sys, glob, os
from PIL import Image, ImageDraw
files = sys.argv[2:]
W=300; cols=5
rows=(len(files)+cols-1)//cols
sheet=Image.new('RGB',(W*cols,(W+20)*rows),'white')
d=ImageDraw.Draw(sheet)
for i,f in enumerate(files):
    im=Image.open(f).convert('RGB'); im.thumbnail((W,W))
    x=(i%cols)*W; y=(i//cols)*(W+20)
    sheet.paste(im,(x,y)); d.text((x+4,y+W+4),os.path.basename(f),fill='black')
sheet.save(sys.argv[1],quality=85)
