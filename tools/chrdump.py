import sys
from PIL import Image, ImageDraw
d=open(sys.argv[1],'rb').read(); prg=d[4]*16384; chr_=d[16+prg:16+prg+8192]
pal=[(0,0,0),(255,80,80),(80,200,255),(255,255,255)]
S=3
im=Image.new('RGB',(2*(16*9)*S+20,16*9*S),(40,40,40))
for t in range(2):
    for n in range(256):
        o=t*4096+n*16
        for y in range(8):
            a,b=chr_[o+y],chr_[o+y+8]
            for x in range(8):
                c=((a>>(7-x))&1)|(((b>>(7-x))&1)<<1)
                X=t*(16*9*S+20)+(n%16)*9*S+x*S; Y=(n//16)*9*S+y*S
                for dx in range(S):
                    for dy in range(S): im.putpixel((X+dx,Y+dy),pal[c])
im.save(sys.argv[2])
