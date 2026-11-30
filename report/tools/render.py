import sys, pymupdf as fitz
from PIL import Image
doc=fitz.open(sys.argv[1]); out=sys.argv[2]; pages=[int(x) for x in sys.argv[3:]]
ims=[]
for i in pages:
    pix=doc[i-1].get_pixmap(dpi=62); ims.append(Image.frombytes('RGB',[pix.width,pix.height],pix.samples))
s=Image.new('RGB',(sum(i.width for i in ims)+10*(len(ims)-1),ims[0].height),'gray')
x=0
for im in ims: s.paste(im,(x,0)); x+=im.width+10
s.save(out); print(doc.page_count)
