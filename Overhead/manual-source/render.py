import bpy,zipfile,re,json,glob,math,sys,zlib,struct,os
import numpy as np
from mathutils import Vector,Matrix
H=os.path.dirname(os.path.abspath(__file__)); sys.argv
R='/Users/michel/Library/CloudStorage/GoogleDrive-michel@michelantonides.com/Mijn Drive/Boeing 777 project/Overhead/'
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
S=bpy.context.scene; S.render.engine='CYCLES'; S.cycles.device='CPU'; S.cycles.samples=1; S.cycles.use_denoising=False
S.cycles.use_adaptive_sampling=False; S.cycles.pixel_filter_type='BOX'; S.cycles.filter_width=0.01; S.cycles.max_bounces=0
S.render.image_settings.file_format='OPEN_EXR'; S.render.image_settings.color_depth='32'; S.render.image_settings.color_mode='RGB'
S.view_settings.view_transform='Raw' if 'Raw' in [i.identifier for i in S.view_settings.bl_rna.properties['view_transform'].enum_items] else S.view_settings.view_transform
W=bpy.data.worlds.new('w'); S.world=W; W.use_nodes=True
for n in W.node_tree.nodes:
    if n.type=='BACKGROUND': n.inputs[0].default_value=(0,0,0,1); n.inputs[1].default_value=0
m=bpy.data.materials.new('m'); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear()
out=nt.nodes.new('ShaderNodeOutputMaterial'); em=nt.nodes.new('ShaderNodeEmission'); nt.links.new(em.outputs[0],out.inputs[0])
g=nt.nodes.new('ShaderNodeNewGeometry'); oi=nt.nodes.new('ShaderNodeObjectInfo'); dot=nt.nodes.new('ShaderNodeVectorMath'); dot.operation='DOT_PRODUCT'
nt.links.new(g.outputs['Position'],dot.inputs[0]); cb=nt.nodes.new('ShaderNodeCombineXYZ')
nt.links.new(oi.outputs['Object Index'],cb.inputs[0]); nt.links.new(dot.outputs['Value'],cb.inputs[1])
nn=nt.nodes.new('ShaderNodeVectorMath'); nn.operation='MULTIPLY_ADD'; nn.inputs[1].default_value=(.5,.5,.5); nn.inputs[2].default_value=(.5,.5,.5)
nt.links.new(g.outputs['True Normal'],nn.inputs[0])
O={}
def add(k,V,F):
    me=bpy.data.meshes.new(str(k)); me.from_pydata(V,[],F); me.materials.append(m); ob=bpy.data.objects.new(str(k),me); S.collection.objects.link(ob); ob.pass_index=k; O[k]=ob
    ob['bb']=[v for c in zip(*V) for v in (min(c),max(c))]
for f in sorted(glob.glob(R+'print/frame/*.3mf')):
    z=zipfile.ZipFile(f); s=''.join(z.read(n).decode() for n in z.namelist() if n.endswith('.model'))
    add(int(f.split('/')[-1][:2]),[tuple(map(float,q)) for q in re.findall(r'<vertex x="([^"]+)" y="([^"]+)" z="([^"]+)"',s)],[tuple(map(int,q)) for q in re.findall(r'<triangle v1="(\d+)" v2="(\d+)" v3="(\d+)"',s)])
# profiles
FT=json.loads(zipfile.ZipFile(R+'overhead_design.sc').read('document.json'))['features']
for k,i in ((41,707),(42,709)):
    pt=[p['pos'] for p in FT[i]['sketch']['points'] if p['id']!='origin']; n=len(pt)
    y0,y1=-694.25,12.15
    V=[(p[0],y,-p[1]) for y in (y0,y1) for p in pt]
    add(k,V,[tuple(range(n)),tuple(range(2*n-1,n-1,-1))]+[(a,(a+1)%n,(a+1)%n+n,a+n) for a in range(n)])
def box(k,x0,x1,y0,y1,z0,z1):
    V=[(x,y,z) for x in (x0,x1) for y in (y0,y1) for z in (z0,z1)]
    add(k,V,[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)])
box(51,-262,446,-60,-20,0.02,18); box(52,-262,446,-455,-415,0.02,18)   # slats
cam=bpy.data.cameras.new('c'); cam.type='ORTHO'; co=bpy.data.objects.new('c',cam); S.collection.objects.link(co); S.camera=co; cam.clip_end=9000
def basis(side,az,el):
    up=Vector((0,0,-1 if side=='back' else 1)); a=math.radians(az);e=math.radians(el)
    h=Vector((math.sin(a),math.cos(a),0)); f=(h*math.cos(e)-up*math.sin(e)).normalized(); r=f.cross(up)
    if r.length<1e-3: r=h.cross(up)
    r.normalize(); return f,r,r.cross(f)
def exr():
    p=H+'/t.exr'; S.render.filepath=p; bpy.ops.render.render(write_still=True)
    im=bpy.data.images.load(p,check_existing=False); im.colorspace_settings.name='Non-Color'
    w,h=im.size; a=np.empty(w*h*4,np.float32); im.pixels.foreach_get(a); bpy.data.images.remove(im); return a.reshape(h,w,4)[::-1,:,:3].copy()
def dil(b,r):
    o=b.copy()
    for dy in range(-r,r+1):
        for dx in range(-r,r+1):
            if dx*dx+dy*dy<=r*r+.5 and (dx or dy): o|=np.roll(np.roll(b,dy,0),dx,1)
    return o
def png(p,a):
    h,w=a.shape[:2]; raw=np.concatenate([np.zeros((h,1),np.uint8),a.reshape(h,-1)],1).tobytes()
    ch=lambda t,d: struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d))
    open(p,'wb').write(b'\x89PNG\r\n\x1a\n'+ch(b'IHDR',struct.pack('>IIBBBBB',w,h,8,6,0,0,0))+ch(b'IDAT',zlib.compress(raw,6))+ch(b'IEND',b''))
META={}
def shot(name,parts,side='back',az=18,el=50,off={},new=(),width=1500,window=None,pad=14,sc=None):
    """parts: ids, off: id->Vector; window: (center vec, w mm, h mm)"""
    f,r,u=basis(side,az,el)
    for k,o in O.items():
        o.hide_render=k not in parts; o.location=off.get(k,(0,0,0))
    if window: c,w,h=window; cx,cy=Vector(c).dot(r),Vector(c).dot(u)
    else:
        X=[];Y=[]
        for k in parts:
            b=O[k]['bb'];d=Vector(off.get(k,(0,0,0)))
            for x in b[0:2]:
                for y in b[2:4]:
                    for z in b[4:6]: q=Vector((x,y,z))+d; X.append(q.dot(r));Y.append(q.dot(u))
        cx,cy=(min(X)+max(X))/2,(min(Y)+max(Y))/2; w=max(X)-min(X)+2*pad;h=max(Y)-min(Y)+2*pad
    ss=2; pw=width*ss; ph=int(round(pw*h/w/2))*2
    S.render.resolution_x=pw;S.render.resolution_y=ph;S.render.resolution_percentage=100; cam.ortho_scale=max(w,h) ; cam.sensor_fit='AUTO'
    pos=r*cx+u*cy; pos=pos-f*(pos.dot(f)+3000)
    M=Matrix((r,u,-f)).transposed().to_4x4(); M.translation=pos; co.matrix_world=M
    dot.inputs[1].default_value=f; 
    nt.links.new(cb.outputs[0],em.inputs[0]); A=exr(); nt.links.new(nn.outputs['Vector'],em.inputs[0]); N=exr()*2-1
    idm=np.rint(A[...,0]).astype(int); D=A[...,1]; bg=idm==0; N[bg]=0; D=np.where(bg,1e4,D)
    sil=np.zeros_like(bg); obj=sil.copy(); dep=sil.copy(); cre=sil.copy()
    for ax in (0,1):
        n1=np.roll(idm,-1,ax); sil|=(idm!=n1)&((idm==0)|(n1==0)); obj|=idm!=n1
        same=(idm==n1)&~bg
        d2=np.abs(np.roll(D,-1,ax)+np.roll(D,1,ax)-2*D); px=w/pw
        dep|=same&(idm==np.roll(idm,1,ax))&(d2>max(1.2,6*px))
        cre|=same&((N*np.roll(N,-1,ax)).sum(-1)<.80)
    for b in (sil,obj,dep,cre): b[0,:]=b[-1,:]=b[:,0]=b[:,-1]=False
    s=width/1500
    k=lambda b,q: dil(b,max(0,round(q*s)))
    ink=k(cre,0.6 if s<1 else 1)|k(dep,1)|k(obj,2)|k(sil,3)
    upv=np.array((0,0,-1 if side=='back' else 1)); lit=(N@upv)
    val=np.where(lit>.7,1.0,np.where(np.abs(N@np.array(r))>.6,.80,.90))
    nw=np.isin(idm,list(new)); val=np.where(nw,val*.80,val); val[bg]=1
    val=np.where(ink,0.05,val); al=np.where(bg&~ink,0,1.)
    q=lambda a:(a[0::2,0::2]+a[1::2,0::2]+a[0::2,1::2]+a[1::2,1::2])/4
    va,aa=q(val*al),q(al); va=np.where(aa>0,va/np.maximum(aa,1e-6),1)
    im=np.empty(va.shape+(4,),np.uint8); im[...,:3]=(np.clip(va,0,1)*255)[...,None]; im[...,3]=aa*255
    png(f'{H}/img/{name}.png',im)
    META[name]=dict(w=width,h=ph//2,r=list(r),u=list(u),cx=cx,cy=cy,mm=w)
    print('SHOT',name,width,ph//2,flush=True)
only=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
def go(name,*a,**k):
    if not only or any(re.fullmatch(o,name) for o in only): shot(name,*a,**k)
C=range(1,17);ALL=range(1,32)
go('cover',list(ALL),'front',-22,42,width=2000)
go('eind',list(ALL)+[41,42],'back',18,50,width=1800)
for k in ALL:  go(f'los{k:02d}',[k],'back',18,50,width=420)
for k in range(2,17): go(f'c{k:02d}',list(range(1,k+1)),off={k:(0,0,-110)},new=[k],width=1300)
go('c01',[1],new=[1],width=1300)
base=list(C)+[51,52]
go('opt',list(C)+[51,52],off={k:(0,0,-120) for k in C},new=[51,52],width=1500)
for nm,ks,prev in (('r1',range(17,22),[]),('r2',range(22,25),range(17,22)),('r3',range(25,28),range(17,25)),('r4',(28,29,30,31),range(17,28))):
    go(nm,base+list(prev)+list(ks),off={k:(0,0,-90) for k in ks},new=list(ks),width=1500)
go('prof',[41,42],'front',-18,45,width=1300)
go('opprof',list(ALL)+[41,42],'front',-18,45,off={k:(0,0,150) for k in ALL},width=1500)
go('profklaar',list(ALL)+[41,42],'front',-18,55,new=[41,42],width=1500)
go('zwA',[1,5],'back',-60,35,off={5:(0,0,-34)},new=[5],width=1000,window=((-92,-60,-36),120,105))
go('zwB',[1,5],'back',-60,35,new=[5],width=1000,window=((-92,-60,-20),120,85))
go('rand',[18],'back',28,30,width=1000,window=((-140,0,-14),80,52))
json_p=H+'/meta.json'; old=json.load(open(json_p)) if os.path.exists(json_p) else {}
old.update(META); json.dump(old,open(json_p,'w'))
