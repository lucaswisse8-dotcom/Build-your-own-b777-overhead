import json,re,math,os
from collections import Counter
R='/Users/michel/Library/CloudStorage/GoogleDrive-michel@michelantonides.com/Mijn Drive/Boeing 777 project/Overhead/'
M=json.load(open('meta.json')); B=json.load(open('bolts.json'))
poly=[[tuple(map(float,q.split(','))) for q in m.split()] for m in re.findall(r'<polygon points="([^"]+)"',open(R+'frame-numbering.svg').read())][:31]
X0,Y0=288.225,12.15
P3={i+1:[(x-X0,Y0-y) for x,y in p] for i,p in enumerate(poly)}
def cen(k):
    p=P3[k];a=cx=cy=0
    for (x,y),(u,v) in zip(p,p[1:]+p[:1]): c=x*v-u*y;a+=c;cx+=(x+u)*c;cy+=(y+v)*c
    return cx/3/a,cy/3/a
cross=[b for b in B if b[0].startswith('Cross')]; prof=[b for b in B if b[0].startswith('Profile')]
INNER=[b for b in cross if max(b[4])<=16]; RIM=[b for b in cross if max(b[4])>16]
assert (len(INNER),len(RIM),len(prof))==(37,33,24)
HEADEND={'07','23','37'}   # on the other side there is too little room for the bolt
CIR=lambda x,y,t,r=26,f='#111',c='#fff':f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{f}" stroke="#111" stroke-width="3"/><text x="{x:.1f}" y="{y+r*.36:.1f}" font-size="{r*1.05:.0f}" font-weight="700" fill="{c}" text-anchor="middle">{t}</text>'
def pj(n,p):
    m=M[n];d=lambda v:sum(a*b for a,b in zip(p,v)); return ((d(m['r'])-m['cx'])/m['mm']+.5)*m['w'], m['h']/2-(d(m['u'])-m['cy'])/m['mm']*m['w']
def arrow(a,b,w=16):
    dx,dy=b[0]-a[0],b[1]-a[1];L=math.hypot(dx,dy);dx/=L;dy/=L;h=w*2.4
    q=(b[0]-dx*h,b[1]-dy*h);px,py=-dy,dx
    pts=[(a[0]+px*w/2,a[1]+py*w/2),(q[0]+px*w/2,q[1]+py*w/2),(q[0]+px*w*1.35,q[1]+py*w*1.35),b,(q[0]-px*w*1.35,q[1]-py*w*1.35),(q[0]-px*w/2,q[1]-py*w/2),(a[0]-px*w/2,a[1]-py*w/2)]
    return '<polygon points="'+' '.join(f'{x:.1f},{y:.1f}' for x,y in pts)+'" fill="#fff" stroke="#111" stroke-width="4.5" stroke-linejoin="round"/>'
def dash(a,b): return f'<line x1="{a[0]:.1f}" y1="{a[1]:.1f}" x2="{b[0]:.1f}" y2="{b[1]:.1f}" stroke="#111" stroke-width="3" stroke-dasharray="11 9"/>'
def fig(n,over='',css=''):
    m=M[n]; return f'<svg class="fig" style="{css}" viewBox="0 0 {m["w"]} {m["h"]}"><image href="img/{n}.png" width="{m["w"]}" height="{m["h"]}"/>{over}</svg>'
# ---- floor plan (seen from the rear, as it lies on the table)
def plan(placed,new,bolts,lab=True):
    fx=lambda x:472.375-x; fy=lambda y:Y0-y; o=''
    for k in range(1,32):
        st=('#bdbdbd','#111',4) if k in new else ('#fff','#111',2.4) if k in placed else ('none','#c4c4c4',1.6)
        o+='<polygon points="'+' '.join(f'{fx(x):.1f},{fy(y):.1f}' for x,y in P3[k])+f'" fill="{st[0]}" stroke="{st[1]}" stroke-width="{st[2]}" {"" if k in placed or k in new else "stroke-dasharray=&quot;6 6&quot;".replace("&quot;",chr(34))}/>'
    for k in list(placed)+list(new):
        if k<17 and lab: x,y=cen(k); o+=f'<text x="{fx(x):.1f}" y="{fy(y)+17:.1f}" font-size="48" font-weight="700" text-anchor="middle" fill="{"#111" if k in new else "#9a9a9a"}">{k}</text>'
    for n,b,d,L,s in bolts:
        rim=max(s)>16; t0,t1=1,25
        if not rim and n.split()[1] in ('07',) : t0,t1=25,1          # head on the roomy side
        if not rim and n.split()[1] in ('23','37'): t0,t1=25,1
        A=(fx(b[0]+d[0]*t0),fy(b[1]+d[1]*t0));Z=(fx(b[0]+d[0]*t1),fy(b[1]+d[1]*t1))
        ux,uy=Z[0]-A[0],Z[1]-A[1];l=math.hypot(ux,uy);ux/=l;uy/=l
        ang=math.degrees(math.atan2(uy,ux))
        o+=f'<g transform="translate({A[0]:.1f},{A[1]:.1f}) rotate({ang:.1f})"><rect x="-15" y="-10" width="14" height="20" fill="#111"/><rect x="-1" y="-4" width="{22 if rim else 30}" height="8" fill="#111"/>'+('' if rim else '<rect x="25" y="-10" width="9" height="20" fill="#fff" stroke="#111" stroke-width="3"/>')+'</g>'
    return f'<svg class="plan" viewBox="-14 -14 789 735">{o}</svg>'
# ---- hardware, 1 unit = 1 mm
def bolt(L): 
    th=''.join(f'<line x1="{4+i*.9:.1f}" y1="-2" x2="{4.45+i*.9:.2f}" y2="2" stroke-width=".18"/>' for i in range(int((L-.8)/.9)))
    return f'<svg class="hw" style="width:{L+5}mm;height:8mm" viewBox="-.5 -4 {L+5} 8"><g fill="#fff" stroke="#111" stroke-width=".35"><rect x="0" y="-3.5" width="4" height="7" rx=".5"/><rect x="4" y="-2" width="{L}" height="4" rx=".3"/>{th}<path d="M.1 -1.5H1.9V1.5H.1" stroke-width=".25" stroke-dasharray=".6 .4"/></g></svg>'
NUT='<svg class="hw" style="width:9mm;height:8.4mm" viewBox="-4.5 -4.2 9 8.4"><g fill="#fff" stroke="#111" stroke-width=".35"><polygon points="4.04,0 2.02,3.5 -2.02,3.5 -4.04,0 -2.02,-3.5 2.02,-3.5"/><circle r="2"/><circle r="1.6" stroke-width=".2"/></g></svg>'
INS='<svg class="hw" style="width:9.4mm;height:8mm" viewBox="-.7 -4 9.4 8"><g fill="#fff" stroke="#111" stroke-width=".35"><rect x="0" y="-3" width="3" height="6"/><rect x="3" y="-2.5" width="1.4" height="5"/><rect x="4.4" y="-3" width="3.6" height="6"/>'+''.join(f'<line x1="{x}" y1="-3" x2="{x+.5}" y2="3" stroke-width=".2"/>' for x in (.4,1.1,1.8,2.4,4.7,5.4,6.1,6.8,7.4))+'</g></svg>'
TN='<svg class="hw" style="width:12mm;height:8mm" viewBox="-6 -4 12 8"><g fill="#fff" stroke="#111" stroke-width=".35"><rect x="-5.5" y="-3" width="11" height="6" rx=".6"/><rect x="-5.5" y="-1.6" width="11" height="3.2" stroke-width=".2"/><circle r="1.9"/><circle r="1.5" stroke-width=".2"/></g></svg>'
def box(*it): return '<div class="box">'+''.join(f'<div class="it"><b>{n}×</b><div>{s}<small>{t}</small></div></div>' for n,s,t in it)+'</div>'
def man(face='smile'):
    mo='<path d="M41 27q9 8 18 0" fill="none"/>' if face=='smile' else '<path d="M41 31q9 -8 18 0" fill="none"/>'
    return f'<g fill="#fff" stroke="#111" stroke-width="3.2" stroke-linecap="round" stroke-linejoin="round"><circle cx="50" cy="20" r="17"/><circle cx="44" cy="16" r="1.2" fill="#111"/><circle cx="56" cy="16" r="1.2" fill="#111"/>{mo}<path d="M34 42q16 -8 32 0l12 42q-6 5 -10 1l-6 -20v28l5 57h-14l-3 -48 -3 48h-14l5 -57v-28l-6 20q-5 4 -10 -1z"/></g>'
X=lambda w,h:f'<path d="M4 4L{w-4} {h-4}M{w-4} 4L4 {h-4}" stroke="#111" stroke-width="5" stroke-linecap="round"/>'
pages=[]; 
def page(h,c=''): pages.append((h,c))
stepn=0
def step(img,left,cap):
    global stepn; stepn+=1
    return f'<section class="step"><div class="l"><div class="n">{stepn}</div>{left}</div><div class="r"><div class="im">{img}</div><p>{cap}</p></div></section>'
# 1 cover
page(f'<h1>OVERHEAD</h1><h2>Boeing 777 – frame</h2><div class="cov">{fig("cover")}</div><div class="cf">Build manual</div>','cover')
# 2 before you start
two=f'<svg viewBox="0 0 230 160">{man()}<g transform="translate(125,0)">{man()}</g></svg>'
one=f'<svg viewBox="0 0 110 160">{man("sad")}{X(110,158)}</svg>'
tight='<svg viewBox="0 0 200 150"><g fill="none" stroke="#111" stroke-width="4" stroke-linejoin="round" stroke-linecap="round"><path d="M95 118V44q0-14 14-14h72" stroke-width="13"/><path d="M95 118V44q0-14 14-14h72" stroke="#fff" stroke-width="6"/><rect x="72" y="116" width="46" height="24" fill="#fff"/><path d="M60 92a42 20 0 0 0 78 0m0 0l4 14m-4-14l-14 6"/></g></svg>'
soft='<svg viewBox="0 0 230 150"><g fill="#fff" stroke="#111" stroke-width="3.5" stroke-linejoin="round"><path d="M10 92h210l-18 26H28z"/><path d="M28 118v26M202 118v26"/><path d="M22 84q12-9 24 0t24 0 24 0 24 0 24 0 24 0 24 0 18 0v8H22z"/><path d="M50 74h130v-16H50z"/></g></svg>'
num='<svg viewBox="0 0 230 150"><g fill="#fff" stroke="#111" stroke-width="3.5" stroke-linejoin="round"><path d="M12 60L190 24l28 26L40 92z"/><path d="M40 92v30l178-40V50M12 60v30l28 32"/></g><text transform="matrix(.96 -.2 .5 .55 104 71)" font-size="44" font-weight="700">12</text></svg>'
hot='<svg viewBox="0 0 230 150"><g fill="#fff" stroke="#111" stroke-width="3.5" stroke-linejoin="round" stroke-linecap="round"><rect x="110" y="52" width="100" height="26" rx="10"/><path d="M110 57H76v16h34M76 60L42 65 76 70z"/><path d="M36 48q-8-9 0-18t0-18M56 44q-8-9 0-18t0-18" fill="none"/></g><path d="M115 96l24 42H91z" fill="#fff" stroke="#111" stroke-width="4" stroke-linejoin="round"/><text x="115" y="133" font-size="28" font-weight="700" text-anchor="middle">!</text></svg>'
def tip(s,t): return f'<div class="tip"><div>{s}</div><p>{t}</p></div>'
page('<h3>Read this first</h3><div class="tips">'+tip(f'<div class="duo">{one}{two}</div>','Work in pairs. Never turn or lift the frame alone.')+tip(soft,'Build on a large, flat table of at least 100 × 100 cm. Put a blanket on it to prevent scratches.')+tip(num,'Each part has a number on the <b>rear</b>. During the build, that number always faces you.')+tip(tight,'Tighten bolts loosely at first. Only in step 23 do you tighten everything: firm, but not with force. Plastic can crack.')+tip(hot,'The soldering iron in step 1 is hot: about 220–250 °C. Work in fresh air and do not touch the tip.')+tip(f'<svg viewBox="0 0 200 150"><g transform="translate(45,0) scale(.95)">{man("sad")}</g><text x="150" y="60" font-size="60" font-weight="700">?</text></svg>','A part does not fit? Do not push or hit. Check the number and the direction.')+'</div>')
# 3 tools
key='<svg viewBox="0 0 120 90"><path d="M20 14v44q0 12 12 12h72" fill="none" stroke="#111" stroke-width="13"/><path d="M20 15.500v42.500q0 12 12 12h70.500" fill="none" stroke="#fff" stroke-width="7"/></svg>'
wr='<svg viewBox="0 0 150 90"><path d="M50 36h84q10 0 10 10t-10 10H50q-6 12-20 13-12 0-20-9l18-6V38l-18-6q8-9 20-9 14 1 20 13z" fill="#fff" stroke="#111" stroke-width="3.5" stroke-linejoin="round"/></svg>'
iron='<svg viewBox="20 40 200 50"><g fill="#fff" stroke="#111" stroke-width="3.5" stroke-linejoin="round"><rect x="110" y="52" width="100" height="26" rx="10"/><path d="M110 57H76v16h34M76 60L42 65 76 70z"/></g></svg>'
lat='<svg viewBox="0 0 150 90"><g fill="#fff" stroke="#111" stroke-width="3" stroke-linejoin="round"><path d="M6 40L120 10l22 10L28 52zM28 52v12L142 32V20M6 40v12l22 12"/></g></svg>'
tape='<svg viewBox="0 0 150 90"><g fill="#fff" stroke="#111" stroke-width="3.500" stroke-linejoin="round"><rect x="14" y="14" width="62" height="58" rx="12"/><circle cx="45" cy="43" r="16"/><path d="M76 60h62v12H64M138 56v20"/><path d="M90 60v6M102 60v6M114 60v6M126 60v6"/></g></svg>'
def tool(s,t): return f'<div class="tool"><div>{s}</div><p>{t}</p></div>'
def hw(n,s,t): return f'<div class="hwr"><div class="q">{n}×</div><div class="d">{s}</div><p>{t}</p></div>'
page('<h3>Tools</h3><div class="tools">'+tool(key,'Hex key 3 mm')+tool(wr,'Open-end wrench 7 mm')+tool(iron,'Soldering iron')+tool(tape,'Tape measure')+tool(lat,'2 straight slats<br>± 70 cm long, at least<br>1 cm thick, both the same thickness')+'</div><h3 style="margin-top:9mm">Bolts and nuts <em>full size, print at 100%</em></h3><div class="hws">'+hw(37,bolt(30),'<b>Bolt M4 × 30</b><br>socket head, hex')+hw(37,NUT,'<b>Nut M4</b>')+hw(33,bolt(20),'<b>Bolt M4 × 20</b><br>socket head, hex')+hw(33,INS,'<b>Threaded insert M4</b><br>to heat-set, max. 8 mm long, for hole Ø 5.6 mm')+hw(24,bolt(25),'<b>Bolt M4 × 25</b><br>socket head, hex')+hw(24,TN,'<b>T-nut M4</b><br>sliding nut for 2020/2040 profile')+hw(2,'<svg class="hw" style="width:46mm;height:12mm" viewBox="0 0 46 12"><g fill="#fff" stroke="#111" stroke-width=".4" stroke-linejoin="round"><path d="M1 6L36 1l9 2.500L10 9zM10 9v2.500L45 6V3.500M1 6v2.500l9 3"/><path d="M4 6.900L39 1.900M7 7.900L42 2.800" stroke-width=".25"/></g></svg>','<b>Aluminium profile 2040</b><br>706 mm long')+'</div>')
# 4 parts
g=''
for k in range(1,32):
    m=M[f'los{k:02d}']; g+=f'<div class="{"c" if k<17 else "e"}"><b>{k}</b>{fig(f"los{k:02d}")}</div>'
page(f'<h3>Parts <em>31 pieces, 1× each</em></h3><div class="parts">{g}</div>')
# 5 how it works
a=pj('zwA',(-92,-45,-62)); 
ar=arrow((640,60),(640,235),26)
secA='''<svg viewBox="-6 -8 72 44"><g stroke="#111" stroke-width=".7" fill="#fff"><rect x="18" y="0" width="12" height="28"/><rect x="30" y="0" width="12" height="28" fill="#cfcfcf"/></g><g stroke="#111" stroke-width=".5" fill="#fff"><rect x="14" y="6.500" width="4" height="7" /><rect x="18" y="8" width="30" height="4"/><rect x="42" y="6" width="3.200" height="8"/></g></svg>'''
secB='''<svg viewBox="-6 -8 72 44"><g stroke="#111" stroke-width=".7" fill="#fff"><rect x="18" y="0" width="12" height="28"/><rect x="30" y="0" width="12" height="31" fill="#cfcfcf"/></g><g stroke="#111" stroke-width=".5" fill="#fff"><rect x="30" y="7" width="8" height="6" fill="#777"/><rect x="14" y="6.500" width="4" height="7"/><rect x="18" y="8" width="20" height="4"/></g></svg>'''
page(f'''<h3>How it works</h3><div class="how"><div class="hh"><b class="k">A</b><div>{fig("zwA",ar)}</div><p>Lower the new part <b>straight from above</b>. The tabs drop into the slots.</p></div>
<div class="hh"><b class="k">B</b><div>{fig("zwB")}</div><p>Good: the top edges are <b>flush</b>. You can no longer pull the parts apart.</p></div>
<div class="hh"><b class="k">C</b><div class="sec">{secA}</div><p>Bay to bay: bolt <b>M4 × 30</b> through both walls, with a nut on the other side.</p></div>
<div class="hh"><b class="k">D</b><div class="sec">{secB}</div><p>Bay to rim: bolt <b>M4 × 20</b> from the inside, into the threaded insert. No nut needed.</p></div></div>
<div class="leg">This is how to read the map at each step: <svg viewBox="-18 -12 60 24" style="height:6mm"><rect x="-15" y="-10" width="14" height="20"/><rect x="-1" y="-4" width="30" height="8"/><rect x="25" y="-10" width="9" height="20" fill="#fff" stroke="#111" stroke-width="3"/></svg> bolt with nut &nbsp; <svg viewBox="-18 -12 44 24" style="height:6mm"><rect x="-15" y="-10" width="14" height="20"/><rect x="-1" y="-4" width="22" height="8"/></svg> bolt without nut &nbsp; <i></i> new part</div>''')
# 6 inserts
cnt=Counter(max(b[4]) for b in RIM)
ov=''
for b in RIM:
    if max(b[4])==18:
        p=(b[1][0],0-3.9+3.9,-18); q=pj('rand',(b[1][0],.15,-18)); e=pj('rand',(b[1][0],-26,-18)); 
        if 0<q[0]<1000: ov+=arrow(e,(q[0]+(e[0]-q[0])*.12,q[1]+(e[1]-q[1])*.12),24)
rimg=''.join(f'<div><b>{k}</b>{fig(f"los{k:02d}")}<span>{cnt[k]}×</span></div>' for k in range(17,32))
s=step(f'<div class="ins">{fig("rand",ov)}<div class="rg">{rimg}</div></div>',box((33,INS,'threaded insert M4'))+f'<div class="sm">{iron}</div>','Place the insert on the hole. It is only on the <b>inside</b> of the rim. Press it slowly straight in with the hot soldering iron until it sits flush. Let it cool.')
page(s.replace('class="step"','class="step full"'))
# cassettes
hold=[]
extra={1:'Put part 1 on the table, with the number facing up and the long closed side away from you.',2:'Place part 2 loosely against it. There is no bolt between 1 and 2: the next parts hold them together.',6:'Part 6 has no bolt to part 5. That is correct.',10:'Part 10 has no bolt to part 9. That is correct.',14:'Part 14 has no bolt to part 13. That is correct.'}
used=0
for k in range(1,17):
    bs=[b for b in INNER if max(b[4])==k]; used+=len(bs); n=f'c{k:02d}'; o=''
    for j in range(1,k):
        if j==k-1 and k not in (5,9,13): continue
        x,y=cen(j); q=pj(n,(x,y,-14)); o+=f'<text x="{q[0]:.0f}" y="{q[1]+14:.0f}" font-size="{40*600/M[n]["mm"]:.0f}" font-weight="700" fill="#a8a8a8" text-anchor="middle">{j}</text>'
    x,y=cen(k); sc=600/M[n]['mm']
    if k==1: q=pj(n,(x,y,-14)); o+=CIR(q[0],q[1],k,60)
    elif k==2: q=pj(n,(x,y,-124)); o+=arrow((q[0],q[1]+40*sc),(q[0],q[1]+150*sc),20)+CIR(q[0],q[1],k,34*max(1,sc*.8))
    else:
        for (cx,cy) in P3[k]:
            o+=''
        q=pj(n,(x,y,-124)); o+=arrow((q[0],q[1]+40*sc),(q[0],q[1]+145*sc),18*sc**.5)+CIR(q[0],q[1],k,34*max(1,sc*.8))
    left=(box((len(bs),bolt(30),'M4 × 30'),(len(bs),NUT,'nut M4')) if bs else '')+plan(range(1,k),[k],bs)
    cap=extra.get(k,'Lower the part from above into the slots. Insert the bolts and turn the nuts on loosely.')
    if k in (6,10,14): cap='Lower it, insert the bolts, nuts loosely. '+cap
    hold.append(step(fig(n,o),left,cap))
assert used==37
for i in range(0,16,2): page(hold[i]+hold[i+1])
# slats
n='opt'; q=pj(n,(92,-340,-60)); o=arrow(pj(n,(-300,-330,-10)),pj(n,(-300,-330,-105)),26)+arrow(pj(n,(480,-330,-10)),pj(n,(480,-330,-105)),26)
s1=step(fig(n,o),f'<div class="sm duo2">{two}</div><div class="sm">{lat}</div>','Lift the whole thing with two people and slide the two slats underneath. The slats stay <b>inside the outer edge</b>. The rim will stick out 3 mm lower and needs that space.')
def rims(n,ks,cap):
    bs=[b for b in RIM if max(b[4]) in ks]; o=''
    for k in ks:
        x,y=cen(k); 
        q=pj(n,(x,y,-28-90)); t=pj(n,(x,y,-30)); 
        dx,dy=(0,-52)
        o+=arrow((q[0],q[1]+38),(t[0],t[1]-4),14)+CIR(q[0]+dx,q[1]+dy,k,27)
    return step(fig(n,o),box((len(bs),bolt(20),'M4 × 20'))+plan(range(1,min(ks)),ks,bs),cap)
s2=rims('r1',list(range(17,22)),'Now the rim, with the numbers facing up. Lower 17 to 21 one by one. Screw from the <b>inside</b> into the threaded inserts.')
s3=rims('r2',[22,23,24],'Rim 22, 23 and 24. Again lower them from above and screw them in from the inside.')
s4=rims('r3',[25,26,27],'Rim 25, 26 and 27, on the other side.')
s5=rims('r4',[28,29,30,31],'The last four have no tabs. One person holds the part against the frame, with the top edges flush. The other screws it in.')
allp=plan(range(1,32),[],INNER+RIM)
s6=step(f'<div class="big">{allp}</div>',f'<div class="sm">{key}</div><div class="sm">{wr}</div>','Is everything flush? Now tighten <b>all 70 bolts</b>. Start in the middle and work outwards. Firm, but not with force.')
page(s1+s2);page(s3+s4);page(s5+s6)
# profiles
ys=sorted({round(b[1][1]) for b in prof},reverse=True); dist=[round(Y0-y) for y in ys]; assert len(ys)==6
def pro():
    o='';L=706.4
    for (ya) in (0,20): o+=''
    o+=f'<rect x="0" y="0" width="{L}" height="40" fill="#fff" stroke="#111" stroke-width="2.500"/>'
    for c in (10,30): o+=f'<rect x="0" y="{c-3.1}" width="{L}" height="6.200" fill="#ddd" stroke="#111" stroke-width="1.200"/>'
    for i,d in enumerate(dist):
        for c in (10,30): o+=f'<rect x="{d-5.5}" y="{c-4}" width="11" height="8" fill="#111"/><circle cx="{d}" cy="{c}" r="2.200" fill="#fff"/>'
        yy=66+i*19; o+=f'<path d="M{d} 44V{yy+5}" stroke="#111" stroke-width="1.200" stroke-dasharray="4 3"/>'
    for i,d in enumerate(dist):
        yy=66+i*19; o+=f'<path d="M0 {yy}H{d}" stroke="#111" stroke-width="1.600"/><path d="M0 {yy}l8 -4v8zM{d} {yy}l-8 -4v8z" fill="#111"/><rect x="{d+5}" y="{yy-8}" width="76" height="16" fill="#fff"/><text x="{d+8}" y="{yy+6}" font-size="17" font-weight="700">{d} mm</text>'
    o+='<path d="M0 44V166" stroke="#111" stroke-width="1.600"/><text x="0" y="-10" font-size="17" font-weight="700">top edge</text>'
    return f'<svg class="fig" viewBox="-8 -30 724 206">{o}</svg>'
s7=step(f'<div class="pp">{pro()}{fig("prof",css="max-height:58mm")}</div>',box((24,TN,'T-nut M4'))+f'<div class="sm">{tape}</div>','Lay the 2 profiles flat on the table. Slide 12 T-nuts into <b>each</b> profile: 6 in each slot, at the dimensions in the drawing. Measure from the top edge.')
n='opprof'; 
o=''.join(arrow(pj(n,(x,-706,95)),pj(n,(x,-706,5)),24) for x in ())+''.join(arrow(pj(n,(x,y,130)),pj(n,(x,y,15)),26) for x,y in ((-335,-330),(520,-330)))+''.join(dash(pj(n,(x,y,122)),pj(n,(x,y,-28))) for x in (-92.075,276.225) for y in (12,))
s8=step(fig(n,o),f'<div class="sm duo2">{two}</div><div class="nb">92 mm<br><small>between left side of frame and centre of holes</small></div>','x')
stepn-=1
s8=step(fig(n,o),f'<div class="sm duo2">{two}</div>','Remove the slats. Turn the frame over with two people: the numbers now face <b>down</b>. Put it on the profiles. The straight top edge of the frame is flush with the top of the profiles.')
n='profklaar'; o=''
for b in prof:
    x,y=b[1][0],b[1][1]; o+=(lambda t:f'<circle cx="{t[0]:.0f}" cy="{t[1]:.0f}" r="11" fill="#111"/>')(pj(n,(x,y,-8)))
for x in (-92.075,276.225):
    t=pj(n,(x,-65,-8)); o+=arrow((t[0],t[1]-150),(t[0],t[1]-22),22)
s9=step(fig(n,o),box((24,bolt(25),'M4 × 25'))+f'<div class="sm">{key}</div>','Look through the holes and slide the T-nuts right underneath. First fit <b>all 24 bolts</b> loosely, at the black dots. Then tighten them.')
s10=f'<section class="step done"><div class="l"><svg viewBox="0 0 110 160" style="width:26mm">{man()}</svg></div><div class="r"><div class="im">{fig("eind")}</div><p><b>Done!</b> This is what the rear looks like. Do not hang the frame yet: wall mounting is not covered in this manual.</p></div></section>'
page(s7+s8);page(s9+s10)
css='''@page{size:210mm 297mm;margin:0}*{box-sizing:border-box}body{margin:0;font-family:Verdana,Arial,sans-serif;color:#111;-webkit-print-color-adjust:exact}
.pg{width:210mm;height:297mm;padding:13mm 13mm 14mm;position:relative;page-break-after:always;overflow:hidden;background:#fff}.pg:last-child{page-break-after:auto}
.no{position:absolute;bottom:6mm;left:0;right:0;text-align:center;font-size:9pt}
h1{font-size:50pt;margin:8mm 0 0;letter-spacing:-1.5pt;line-height:1}h2{font-size:17pt;font-weight:400;margin:3mm 0 0}h3{font-size:18pt;margin:0 0 6mm}h3 em{font:400 9.5pt Verdana;color:#555;margin-left:2mm}
.cov{margin:38mm 0 0}.cov svg{width:100%}.cf{position:absolute;bottom:14mm;left:13mm;font-size:12pt}
.fig{display:block;max-width:100%;max-height:100%;margin:auto}p{font-size:10.5pt;line-height:1.4;margin:0}
.tips{display:grid;grid-template-columns:1fr 1fr;gap:6mm}.tip{border:.5mm solid #111;padding:4mm;height:79mm;display:flex;flex-direction:column;justify-content:space-between}.tip>div{height:42mm;display:flex;justify-content:center}.tip svg{height:42mm;max-width:100%}.duo{display:flex;gap:7mm}
.tools{display:grid;grid-template-columns:repeat(5,1fr);gap:4mm}.tool{text-align:center}.tool div{height:22mm;display:flex;align-items:center;justify-content:center}.tool svg{max-height:20mm;max-width:27mm}.tool p{font-size:9pt}
.hws{border:.5mm solid #111}.hwr{display:grid;grid-template-columns:24mm 58mm 1fr;align-items:center;min-height:22mm;border-bottom:.25mm solid #999;padding:0 5mm}.hwr:last-child{border:0}.q{font-size:18pt;font-weight:700}.hw{display:block}
.parts{display:grid;grid-template-columns:repeat(5,1fr);gap:2mm 4mm}.parts>div{height:35.500mm;position:relative;display:flex;align-items:flex-end;padding-top:5mm}.parts b{position:absolute;left:0;top:0;font-size:13pt}.parts .fig{max-height:29mm;width:100%}
.how{display:grid;grid-template-columns:1fr 1fr;gap:7mm}.hh{border:.5mm solid #111;padding:4mm;height:104mm;position:relative;display:flex;flex-direction:column;justify-content:space-between}.hh>div{height:70mm;display:flex;align-items:center}.k{position:absolute;left:4mm;top:3mm;font-size:18pt}.sec svg{width:100%}
.leg{margin-top:7mm;font-size:9.5pt;line-height:2}.leg svg{vertical-align:middle}.leg i{display:inline-block;width:6mm;height:4mm;background:#bdbdbd;border:.4mm solid #111;vertical-align:middle}
.step{height:131mm;display:grid;grid-template-columns:49mm 1fr;gap:5mm}.step+.step{border-top:.3mm solid #111;padding-top:6mm;height:136mm}.full{height:265mm}
.n{font-size:44pt;font-weight:700;line-height:.95;margin-bottom:4mm}.r{display:flex;flex-direction:column;min-height:0;height:100%}.im{flex:1;min-height:0;display:flex;align-items:center;justify-content:center}.im>.fig{width:100%;height:100%}.r p{padding:3mm 0 2mm;min-height:19mm}
.box{border:.5mm solid #111;border-radius:3mm;padding:2.500mm 3mm;margin-bottom:4mm}.it{display:flex;gap:2mm;align-items:flex-start;font-size:12pt;margin:1mm 0}.it b{width:11mm;flex:none}.it small{display:block;font-size:8pt}.it .hw{max-width:30mm}
.plan{width:49mm}.sm{margin:3mm 0}.sm svg{width:30mm;max-height:24mm}.duo2 svg{width:44mm;max-height:34mm}.big{width:100%;height:100%;display:flex}.big .plan{width:100%;height:100%}
.ins{height:100%;width:100%;display:flex;flex-direction:column;gap:5mm}.ins>.fig{height:88mm}.rg{display:grid;grid-template-columns:repeat(4,1fr);gap:3mm;flex:1}.rg div{position:relative;height:32mm;display:flex;align-items:center;padding:6mm 0 0}.rg b{position:absolute;left:0;top:0;font-size:12pt}.rg span{position:absolute;right:0;top:0;font-size:10pt;border:.4mm solid #111;border-radius:2mm;padding:.3mm 1.500mm}.rg .fig{max-height:25mm}
.pp{width:100%;display:flex;flex-direction:column;gap:4mm}.pp .fig:first-child{width:100%}'''
h='<!doctype html><html lang="en"><meta charset="utf-8"><title>Build manual overhead frame</title><style>'+css+'</style><body>'+''.join(f'<div class="pg {c}">{x}<div class="no">{"" if c=="cover" else i}</div></div>' for i,(x,c) in enumerate(pages,1))
open('h.html','w').write(h); print(len(pages),'pages',stepn,'steps',dist,dict(cnt))
