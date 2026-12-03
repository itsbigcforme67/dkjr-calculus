import sys
VR=0x23E2
def base(s):
    i=s.find(bytes([0x25,0x2B,0x2B,0x2B,0x2B,0x2B,0x2B,0x2B,0x28]))   # exercise TOP box, row 3 col 8
    if i>=0: return i-(3*32+8)
    i=s.find(bytes([0x0C,0x0A,0x15,0x0C,0x1E,0x15,0x0A,0x1D,0x0E,0x24,0x0A]))  # title menu
    if i>=0: return i-(19*32+11)
    i=s.find(bytes([0x25]+[0x2B]*9+[0x28]))   # calc A/B player box, row 3 col 2
    if i>=0: return i-(3*32+2)
    return VR
def nt(path, n=0):
    s=open(path,'rb').read(); b=base(s); return s[b+n*0x400:b+n*0x400+0x400]
if __name__=='__main__':
    v=nt(sys.argv[1], int(sys.argv[2]) if len(sys.argv)>2 else 0)
    for r in range(30): print('%02d '%r+' '.join('%02X'%v[r*32+c] for c in range(32)))
