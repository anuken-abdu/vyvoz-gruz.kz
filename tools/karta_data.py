# Контур Казахстана (npm world-atlas, countries-50m.json) и дороги из Караганды -> tools/kz.json, src/karta.json
import bpy, json, math, sys
from mathutils import Vector
t=json.load(open(sys.argv[1])); s,tr=t['transform']['scale'],t['transform']['translate']
g=next(x for x in t['objects']['countries']['geometries'] if x['properties']['name']=='Kazakhstan')
def arc(i):
    a=t['arcs'][~i if i<0 else i]; x=y=0; o=[]
    for d in a: x+=d[0]; y+=d[1]; o.append((x*s[0]+tr[0], y*s[1]+tr[1]))
    return o[::-1] if i<0 else o
rings=[]
for p in (g['arcs'] if g['type']=='MultiPolygon' else [g['arcs']]):
    r=[]
    for i in p[0]: a=arc(i); r+= a[1:] if r else a
    rings.append(r)
ring=max(rings,key=len)
K=.30; P=lambda lo,la: ((lo-67)*math.cos(math.radians(48))*K,(la-48)*K)
if ring[0]==ring[-1]: ring=ring[:-1]
C={"karaganda":(73.09,49.80),"astana":(71.45,51.17),"temirtau":(72.96,50.06),"balkhash":(74.98,46.85),"almaty":(76.9,43.25),"zhezkazgan":(67.71,47.80),"pavlodar":(76.95,52.29),"shymkent":(69.6,42.33),"ust-kamenogorsk":(82.61,49.95),
 "kokshetau":(69.39,53.28),"petropavlovsk":(69.15,54.87),"kostanay":(63.63,53.21),"aktobe":(57.17,50.28),"uralsk":(51.37,51.23),"atyrau":(51.92,47.10),"aktau":(51.17,43.65),
 "kyzylorda":(65.51,44.85),"turkestan":(68.25,43.30),"taraz":(71.37,42.90),"taldykorgan":(78.37,45.02),"semey":(80.25,50.41)}
R=[["karaganda","temirtau","astana"],["karaganda",(73.4,48.8),(74.0,47.7),"balkhash",(74.0,45.6),(74.6,44.3),"almaty"],["karaganda",(71.6,48.9),(69.8,48.0),"zhezkazgan"],["karaganda",(74.8,50.3),(75.7,50.8),"pavlodar"],["karaganda",(75.5,49.4),(78.3,49.6),"semey","ust-kamenogorsk"],[(74.0,45.6),(73.6,43.6),"taraz","shymkent"],
 ["astana",(70.2,52.3),"kokshetau","petropavlovsk"],["astana",(68.4,51.8),(66.2,52.2),"kostanay",(63.4,51.7),(61.6,50.1),(59.3,49.8),"aktobe",(54.3,50.65),"uralsk"],["aktobe",(56.6,48.9),(54.6,47.7),"atyrau"],[(54.6,47.7),(55.1,45.6),(53.2,44.2),"aktau"],
 ["zhezkazgan",(66.6,46.3),"kyzylorda","turkestan","shymkent"],["almaty",(77.4,44.1),"taldykorgan"]]
def sm(p):
    p=[P(*(C[q] if isinstance(q,str) else q)) for q in p]; q=[p[0]]+p+[p[-1]]; o=[]
    for i in range(1,len(q)-2):
        for k in range(12):
            u=k/12; o.append([.5*(2*q[i][j]+(-q[i-1][j]+q[i+1][j])*u+(2*q[i-1][j]-5*q[i][j]+4*q[i+1][j]-q[i+2][j])*u*u+(-q[i-1][j]+3*q[i][j]-3*q[i+1][j]+q[i+2][j])*u**3) for j in (0,1)])
    return o+[list(p[-1])]
A,EL=math.radians(6),math.radians(52)
d=Vector((math.sin(A)*math.cos(EL),-math.cos(A)*math.cos(EL),math.sin(EL))); r=Vector((math.cos(A),math.sin(A),0)); u=d.cross(r)
pr=lambda x,y,z=0:(Vector((x,y,z)).dot(r),Vector((x,y,z)).dot(u))
Q=[P(*c) for c in ring]; S=[pr(*q) for q in Q]+[pr(*q,-.32) for q in Q]
x0,x1,y0,y1=min(a for a,_ in S),max(a for a,_ in S),min(b for _,b in S),max(b for _,b in S)
m=.1; W=x1-x0+2*m; H=y1-y0+2*m; cen=((x0+x1)/2,(y0+y1)/2); asp=W/H
json.dump(dict(ring=Q,roads=[sm(p) for p in R],home=P(*C['karaganda']),cities={k:P(*v) for k,v in C.items() if k!='karaganda'},scale=W,center=cen,asp=asp),open('tools/kz.json','w'))
pos={}
for k,v in C.items(): a,b=pr(*P(*v),.08); pos[k]=[round((a-cen[0]+W/2)/W*100,2),round((cen[1]+H/2-b)/H*100,2)]
print(len(ring),asp,pos); json.dump(dict(asp=round(asp,4),pos=pos),open('src/karta.json','w'))
