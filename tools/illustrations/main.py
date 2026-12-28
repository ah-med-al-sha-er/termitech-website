import sys, os, importlib
import specimens
os.makedirs('out', exist_ok=True)
names = sys.argv[1:] or list(specimens.SPECIMENS)
for n in names:
    pl = specimens.SPECIMENS[n]()
    s = pl.svg()
    open(f'out/{n}.svg', 'w').write(s)
    print(f'{n:10s} {len(s)/1024:6.1f} KB raw, {len(pl.items)} paths')
