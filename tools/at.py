import sys
L=open('work/dkm.asm').read().splitlines()
a=int(sys.argv[1],16); b=int(sys.argv[2]) if len(sys.argv)>2 else 0; n=int(sys.argv[3]) if len(sys.argv)>3 else 40
for i,l in enumerate(L):
    try: v=int(l[8:12],16)
    except: continue
    if v>=a: print('\n'.join(L[max(0,i-b):i+n])); break
