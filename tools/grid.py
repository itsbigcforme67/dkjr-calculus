import sys
from PIL import Image
out=sys.argv[1]; fs=sys.argv[2:]
ims=[Image.open(f).resize((256,240)) for f in fs]; c=min(4,len(ims)); r=(len(ims)+c-1)//c
w=Image.new('RGB',(256*c,240*r))
for i,im in enumerate(ims): w.paste(im,((i%c)*256,(i//c)*240))
w.save(out)
