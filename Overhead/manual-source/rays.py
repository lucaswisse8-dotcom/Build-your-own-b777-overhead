import bpy,zipfile,re,json,glob
from mathutils import Vector
from mathutils.bvhtree import BVHTree
R='/Users/michel/Library/CloudStorage/GoogleDrive-michel@michelantonides.com/Mijn Drive/Boeing 777 project/Overhead/'
P={}
for f in sorted(glob.glob(R+'print/frame/*.3mf')):
    z=zipfile.ZipFile(f); s=''.join(z.read(n).decode() for n in z.namelist() if n.endswith('.model'))
    V=[tuple(map(float,m)) for m in re.findall(r'<vertex x="([^"]+)" y="([^"]+)" z="([^"]+)"',s)]
    T=[tuple(map(int,m)) for m in re.findall(r'<triangle v1="(\d+)" v2="(\d+)" v3="(\d+)"',s)]
    P[int(f.split('/')[-1][:2])]=BVHTree.FromPolygons(V,T)
def solid(k,o,d,L):
    o=Vector(o);d=Vector(d).normalized();t=0;h=[]
    while True:
        r=P[k].ray_cast(o+d*t,d)
        if r[0] is None or t+r[3]>L: break
        t+=r[3]; h.append(round(t,1)); t+=1e-3
    return h
F=json.loads(zipfile.ZipFile(R+'overhead_design.sc').read('document.json'))['features']
out=[]
for x in F:
    n=x.get('name','')
    if n.startswith('Cross hole') or n.startswith('Profile bolt hole'):
        d=Vector(x['axis']).normalized(); b=Vector(x['base']); L=float(x['height'])
        pre=20; o=b-d*pre
        perp=d.cross(Vector((0,0,1))) if abs(d.z)<.5 else Vector((1,0,0))
        # off-axis ray through material just beside hole; on-axis for free path
        side={};ax={}
        for k in P:
            h=solid(k,o+perp*3.4,d,L+2*pre)
            if h: side[k]=[round(v-pre,1) for v in h]
            h=solid(k,o,d,L+2*pre)
            if h: ax[k]=[round(v-pre,1) for v in h]
        print(n,'SIDE',side,'AXIS',ax); out.append((n,list(b),list(d),L,sorted(side)))
json.dump(out,open('bolts.json','w'))
