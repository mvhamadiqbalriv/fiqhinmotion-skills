import bpy,sys,os,math
os.chdir(os.path.dirname(os.path.abspath(__file__)))
os.makedirs('hasil/anim',exist_ok=True)
sys.path.insert(0,os.path.abspath('../../skill/fiqh-in-motion/template/mesin'))
import ruang as A,gaya as G,karakter as K
from ruang import RX,RY,RZ,P,box,mat,flat,ball,V
from math import sin,cos,pi
walls={}
sys.path.insert(0,os.path.abspath('../rukuk'))
import serambi as S
walls={}; folded={}
def room():
 def b(x,y,z,w,d,h,c):box((x,y,z),(w,d,h),flat(c),0)
 cream='#F0DDB8';sage='#A9B08F';gold='#E7BA6E';wood='#805035'
 b(0,-5,-.1,50,31,.2,'#7F9A6C')
 def rug(x,y):
  for i,c in enumerate(['#264F45','#F3E3B8','#457960','#D4B577','#537F62' if x or y else '#356556']):
   b(x,y,.006+i*.005,3.98-[0,.12,.22,.52,.60][i],7.97-[0,.12,.22,.52,.60][i],.005,c)
  for i,c in enumerate(['#E6BD75','#32604F','#92AB76','#48795F' if x or y else '#295744']):
   w=2.98-i*.13
   K.sheet(lambda u,v:V((x+w*(u-.5),y-3.42+i*.06+v*S.lengkung(w*(u-.5),w,5.2-i*.14,1.28),.032+i*.004)),36,1,None,flat(c),thick=0,line=0,sub=0)
  for j in [-1,1]:
   for q in range(-4,5):
    K.sheet(lambda u,v:V((x+.35*q+.14*(u+v-1),y+j*3.54+.105*(u-v),.055)),1,1,None,flat('#FFF1BE'),thick=0,line=0,sub=0)
  for i,c in enumerate(['#E9C280','#934E32','#F8DE98']):
   r=(.55-i*.12) if x==y==0 else (.33-i*.09)
   K.mesh([(x+cos(j*pi/8)*r*(1 if j%2==0 else .66),y+2.26+sin(j*pi/8)*r*(1 if j%2==0 else .66),.06+i*.004) for j in range(16)],[tuple(range(16))],None,flat(c),line=0,sub=0)
 for y in [0,-8,-16]:
  for x in range(-16,17,4):rug(x,y)
 def arch(x,y,w,z,h,c):
  K.sheet(lambda u,v:V((x+(u-.5)*w,y,v*S.lengkung((u-.5)*w,w,z,h))),48,2,None,flat(c),thick=.025,line=0,sub=0)
 start=set(bpy.data.objects)
 for j,c in enumerate(['#632A26','#F4C977','#943B2F','#FFDF9C','#A9402E']):
  b(0,8.42,.03+.013*j,4.96-j*.18,8.25-j*.17,.012,c)
 for j,c in enumerate(['#F8D995','#692F2E','#F0AA54','#903127']):
  w=3.96-j*.14
  K.sheet(lambda u,v:V((w*(u-.5),5.01+j*.06+v*S.lengkung(w*(u-.5),w,5.14-j*.1,1.54),.10+j*.01)),36,1,None,flat(c),thick=0,line=0,sub=0)
 for j in range(-18,19):
  b(j*.128,4.25,.043,.063,.24,.012,'#FFE9AE')
  b(j*.128,12.59,.043,.063,.24,.012,'#FFE9AE')
 for j in [-1,1]:
  for k in range(27):ball((.056,.092,.014),(j*2.11,4.99+k*.26,.1),None,flat('#F5C573'),line=0)
 global mic
 old=set(bpy.data.objects)
 b(1.91,11.81,1.67,.065,.065,3.32,'#392B2B')
 b(1.91,11.81,.12,.63,.47,.11,'#392B2B')
 for k in range(16):ball((.055,)*3,(1.91-k*.051,11.81-k*.02,3.33+k*.032),None,flat('#39312B'),line=0)
 ball((.215,.15,.14),(1.09,11.49,3.84),None,flat('#26231E'),line=.01)
 mic=set(bpy.data.objects)-old
 before=set(bpy.data.objects)

 b(0,11,-.09,36,9,.18,'#739164')
 for sign in [-1,1]:
  b(sign*16,9,16,25,.3,33,cream); b(sign*16,8.77,1.3,25,.17,2.6,sage)
  b(sign*3.43,11,4,.16,6,8,'#568A78')
  for yy in (9,11,13):b(sign*3.31,yy,3.6,.12,.2,7.2,gold)
 b(0,9,22,22,.25,22,cream)
 b(0,13.85,6,7,.25,13,'#22433D')
 for i,c in enumerate([gold,'#326757','#174637']):arch(0,13.65-i*.08,5.9-i*.34,6-i*.2,2.6,c)
 for i,c in enumerate([cream,sage,gold,wood,gold]):
  w=8.45-i*.48
  K.sheet(lambda u,v:V(((u-.5)*w,8.6-i*.09,S.lengkung((u-.5)*w,w,7.35-i*.14,3.4-i*.11)+v*(18 if not i else .32))),64,1,None,flat(c),thick=.04,line=0,sub=0)
 x=5.76
 for i,(r,c) in enumerate([(1.77,wood),(1.64,gold),(1.53,'#FFF4CC')]):
  bpy.ops.mesh.primitive_cylinder_add(vertices=64,radius=r,depth=.12,location=(x,8.36-i*.1,5.55),rotation=(pi/2,0,0))
  bpy.context.object.data.materials.append(flat(c))
 def hand(t,l,w,rad,y):
  a=2*pi*t
  K.mesh([(x+(rad+j*l)*sin(a)+k*w*cos(a),y,5.55+(rad+j*l)*cos(a)-k*w*sin(a)) for j,k in [(-.5,-.5),(-.5,.5),(.5,.5),(.5,-.5)]],[(0,1,2,3)],None,flat('#302126'),line=0,sub=0)
 for k in range(12):hand(k/12,.27,.11,1.3,8.03)
 hand(55/60,1.17,.09,.54,7.94);hand(2.916/12,.85,.15,.38,7.85)
 ball((.14,)*3,(x,7.77,5.55),None,flat(wood))
 for s in [-1,1]:
  x=s*3.28
  for z,w,h,c in [(3.5,.45,7,cream),(.6,.67,1.2,wood),(1.3,.75,.19,gold),(6.85,.8,.35,gold)]: b(x,8,z,w,.66,h,c)
  S.lampu(4.35*s,6.5,8.8)
  arch(s*10,8.3,2.8,6,1.8,'#FFCA82')
  for j in [-1,0,1]: b(s*10+j*1.4,8.17,4,.12,.16,6,sage)
  b(s*10,8.13,4.7,3,.15,.15,sage)
 for j in range(5):b(10,5.3+j*.5,.28*(j+1),2.55,.55,.56*(j+1),wood)
 for x in [8.74,11.26]:
  for j in range(5):b(x,5.3+j*.5,1+.56*j,.19,.19,2.05,wood);ball((.16,)*3,(x,5.3+j*.5,2.06+.56*j),None,flat(gold))
  b(x,7.6,3.2,.28,.35,6.4,wood)
 b(10,7.65,6.5,3.2,1.9,.32,wood)
 S.lampu(0,11,6.1)
 for o in set(bpy.data.objects)-start:
  if not o.parent:o.location.x-=8
 walls[1]=set(bpy.data.objects)-before
 for o in walls[1]:o.visible_shadow=False
 before=set(bpy.data.objects)
 b(0,-15,9,54,.4,19,cream);b(0,-14.7,1,50,.2,2,sage)
 for x in [-10,0,10]:
  for i,c in enumerate([sage,'#FFF2D4',wood,'#DDA768','#FFF2CB']):arch(x,-14.5+i*.08,7.3-i*.4,6.9,2.45,c)
  for j,c in enumerate(['#EED193','#A7B988','#769774']):
   b(x,-14.02+j*.05,1.7-j*.46,5.7,.04,3.4-j*.92,c)
  for s in [-1,1]:
   b(x+s*2.38,-13.7,3.48,1.12,.45,6.96,wood)
   for z in [1.7,5]:b(x+s*2.38,-13.4,z,.82,.12,2.8,'#B47947')
   ball((.12,)*3,(x+s*1.97,-13.28,3.3),None,flat(gold))
   S.pot(x+s*3.95,-12,0,1.3)
  S.lampu(x,-11,8.5)
 for x in [-6,6]:
  b(x,-10,6,.9,.9,12,cream);b(x,-10,.7,1.3,1.3,1.4,sage);b(x,-10,7,1.3,1.3,.5,sage)
 walls[-1]=set(bpy.data.objects)-before
 for n,c in [('dika','#565F41'),('rafi','#CFAE8C')]:
  before=set(bpy.data.objects)
  for s in [-1,1]:
   ball((.54,.95,.48),(s*.45,.32,1.87),bpy.data.objects[n],mat(c),line=.024)
   ball((.29,.48,.25),(s*.46,-.73,1.7),bpy.data.objects[n],mat('#EEE2CB'),line=.02)
  folded[n]=set(bpy.data.objects)-before
 for nm in ['dika','rafi']:
  for l in 'LR':
   foot=bpy.data.objects[nm+'_foot'+l]
   for o in foot.children:o.hide_render=True
   ball((.31,.53,.26),(0,.13,-.21),foot,mat('#EEE2CB'),line=.02)
   ball((.29,.3,.27),(0,0,-.04),foot,mat('#EEE2CB'),line=.015)
A.room=room;G.extras=G.sinar=lambda:None
G.siapkan()
sc=bpy.context.scene;ob=bpy.data.objects
sc.camera.data.dof.aperture_fstop=1.25
ob['bukudepan'].location=(60,0,0);ob['bukudepan'].scale=(1,)*3
P['lap']=S.TAHIYAT
def actor(n,x,y,yaw,sit=1,a='lap',b='lap',tilt=0,nod=0,turn=0,walk=0):
 r=ob[n];r.location=(x,y,-1.4*sit+.05);r.rotation_quaternion=RZ(yaw).to_quaternion()
 ob[n+'_head'].rotation_quaternion=(RZ(turn)@RY(tilt)@RX(-nod)).to_quaternion()
 for o in folded[n]:o.hide_render=not sit
 for side in [1,-1]:
  l=ob[n+'_leg'+'LR'[side>0]];l.rotation_quaternion=RX(walk*side).to_quaternion()
  for o in l.children_recursive:
   if o.type=='MESH':o.hide_render=bool(sit) or ('foot' in o.parent.name and not o.data.materials[0].name.startswith('#EEE2CB'))
  A.set_arm(n,side,P[a if side==1 else b])
actor("rafi",0,0,0)
bpy.context.view_layer.update()
for j,(x,y) in enumerate([(4,-9),(-4,-9),(0,-9),(8,-1),(-12,-1)]):
 root=K.piv("rafi_extra"+str(j),None,(x,y,.06))
 root.scale=(.88+j*.026,)*3
 root.rotation_quaternion=RZ([4,-6,1,-2,2][j]).to_quaternion()
 pal=S.JAMAAH[j]
 repl={"#9BA383":pal[0],"#5A4133":pal[1],"#CFAE8C":pal[2] or ("#706765","#524B45")}
 for src in list(ob["rafi"].children_recursive):
  if src.type!="MESH" or src.hide_render:continue
  z=src.copy();z.data=src.data.copy();bpy.context.collection.objects.link(z)
  z.parent=root;z.matrix_basis=src.matrix_world.copy()
  for idx,m in enumerate(z.data.materials):
   if m and m.name[:7] in repl:z.data.materials[idx]=mat(*repl[m.name[:7]])
away=(32,0,0);D=(4,-1,40,0,'rest','shrug',4,12,12);R=(0,-1,-28,1,'chest','lap',-4,-9,-18)
d=(0,-1,0,1,'lap','lap',0,7);r=(-4,-1,0,1,'lap','lap',0,5)
lock=(0,17,23,0,-1,2.9,12.6)
front=(2,-19,16,-4,3.6,3,17.6)
shots=[
(D,R,(2,21,11,2,-1,4.7,8.7)),
(away,(0,-1,-20,1,'shrug','shrug',-8,-6,-9),(0,19,6,0,-1,4.5,5.6)),
(d,away,front),
((2,-3,-135,0,'back','rest',0,4,0,16),away,lock),
(away,(-2,-1,-72,0,'rest','back',0,10,0,18),lock),
(away,(0,-1,0),lock),
(away,away,(60.8,11,10,60,0,2.3,6)),
(d,away,(-10,-15,14,-4,3,6,17)),
((0,-1,-25,0,'chest','rest',4,12),away,(0,21,10,0,-1,6.65,8)),
((4,-2,40,0,'back','rest',2,4,0,19),R,(2,21,8,2,-1,6.7,9)),
(D,R,(2,22,9,2,-1,6.7,9)),
((4,-1,34,0,'chest','rest',4,9),R,(2,20,12,2,-1,5.7,9)),
(D,R,lock),
(D,(-2,-1,78,0,'rest','back',0,10,-15,19),lock),
(D,(-4,-1,-32,1,'shrug','lap',-5,3,-10),lock),
((2,-1,64,0,'back','rest',4,8,0,19),(-4,-1,-25),lock),
((0,-1,16,1,'chest','lap',6,12),(-4,-1,-12),lock),
((0,-1,20,1,'chest','lap',5,9,9),r,(0,18,6,0,-1,4.35,6)),
(d,(-4,-1,-19,1,'lap','shrug',-6,4,-7),(-4,18,6,-4,-1,4.35,6)),
(d,r,(-5,-18,17,-4,3.6,3,17.6))]
from pathlib import Path
import bisect
cuts=[0,3.1,6,6.95,8,9.1,9.95,13.94,17.48,19.76,21.4,24.1,31.62,33.5,35.32,36.12,36.8,37.06,38.89,42.06,45.34]
def ease(x):
 x=max(0,min(1,x));return x*x*(3-2*x)
def move(a,b):return ease((t-a)/(b-a))
def blend(a,b,q):
 return tuple(tuple(x+(y-x)*q for x,y in zip(u,v)) for u,v in zip(P[a],P[b]))
def pose(n,p):
 x,y,yaw,sit,l,h,tilt,nod,turn,walk=(tuple(p)+(0,0,0,1,'lap','lap',0,0,0,0)[len(p):])
 phase=t*3+(1 if n=='rafi' else 0)
 nod+=1.7*sin(phase)+.65*sin(phase*2);turn+=2*sin(phase*.61);tilt+=1.15*sin(phase*.78)
 def beat(a,d=.5):return sin(pi*move(a,a+d))
 def step(q,length):
  nonlocal walk
  walk=24*sin(pi*q*length)
 def arms(a,b,q):
  nonlocal l,h
  P[n+'l']=blend(a,l,q);P[n+'h']=blend(b,h,q);l,h=n+'l',n+'h'
 if n=='dika':
  if i==1:arms('rest','rest',move(.38,1.15));nod+=9*beat(.62)+6*beat(1.57)
  if i==3:nod+=5*move(6.3,6.94)
  if i==4:
   q=move(6.96,8.12);sit=1-move(6.96,7.34);u=move(7.21,8.2);x=4*u;y=-1-5*u;yaw=-142*move(7,7.48);step(u,5);nod+=17*beat(6.95,.46);arms('lap','lap',q*2 if q<.5 else 1)
  if i==9:sit=1-move(17.56,18.24);nod+=17*beat(17.5,.8);yaw=-25*move(17.8,18.7);arms('lap','lap',move(17.54,18.35))
  if i==10:
   q=move(19.66,21.37);x=5.6-1.6*q;y=-6+5*q;step(q,4);yaw=18+22*q;h='shrug';arms('rest','rest',move(20.96,21.4))
  if i==11:nod+=6*beat(22.4)
  if i==12:
   h='shrug';arms('rest','rest',move(24.2,25.1)*(1-move(26.2,27.3))+move(28.35,29.24)*(1-move(30.64,31.6)));turn+=12*sin(2.2*(t-24.1));nod+=6*beat(26.39,.82)+7*beat(30,.65)
  if i in (13,14,15):
   arms('rest','rest',1-move(32.2,33.4));turn+=15*move(33.4,34.98);nod+=8*beat(35.46)
  if i in (16,17):
   q=move(36.02,36.94);x=4-4*q;yaw=74-54*move(36.58,37.12);step(q,3);sit=move(36.72,37.12);nod+=14*beat(36.69,.43);l='chest';h='lap';arms('back','rest',move(36.7,37.2))
  if i==18:nod+=12*beat(37.32,.75);arms('lap','lap',move(36.7,37.2)*(1-move(38.18,38.82)))
  if i==20:yaw=14*(1-move(42,42.85));nod+=4*beat(43.1,1)
 else:
  if i==1:turn+=40*(1-move(.57,1.42));arms('lap','lap',move(1.35,2.48))
  if i==2:arms('chest','lap',move(3.17,3.89)*(1-move(5.25,5.95)));nod+=9*beat(3.37);tilt+=7*move(4.3,5.6)
  if i in (5,6):
   q=move(7.94,9.22);x=-5+5*q;yaw=-87*(1-move(8.92,9.54));sit=move(9.04,9.61);step(q,4);l=h='lap';arms('rest','back',sit);nod+=16*beat(8.98,.61)
  if i in (10,11,12,13):
   turn+=45*(1-move(20.2,21.1));arms('lap','lap',move(20.6,21.8)*(1-move(30.8,31.62)));nod+=9*beat(25.3,.85)+10*beat(30.65,.8)+13*beat(32.53,.65)
  if 14<=i<=17:
   q=move(33.85,35.05);sit=1-move(33.51,33.97)+move(34.9,35.37);x=-4*q;yaw=-28+108*move(33.53,34.04)-107*move(34.65,35.36);step(q,3);nod+=16*beat(33.5,.55)+13*beat(34.88,.5);l='shrug';h='lap';arms('lap','lap',move(35.28,35.64)*(1-move(36.04,36.63)));turn=-8
  if i==19:arms('lap','lap',move(39.73,40.41)*(1-move(41.26,42)));nod+=11*beat(39.03,.65);turn+=18*move(40,41)
  if i==20:yaw=-19*(1-move(42,42.89))
 actor(n,x,y,yaw,sit>.51,l,h,tilt,nod,turn,walk)
 ob[n].location.z=.05-1.4*sit+.025*sin(phase)+.12*abs(walk)/24
 for side in 'LR':
  for o in ob[n+'_leg'+side].children_recursive:
   if o.type=='MESH' and sit<=.51:o.hide_render=('foot' in o.parent.name and not o.data.materials[0].name.startswith('#EEE2CB'))
sc.render.image_settings.file_format='JPEG';sc.render.image_settings.quality=96
args=sys.argv[sys.argv.index('--')+1:]
for f in range(int(args[0]),681,int(args[1])):
 path=os.path.abspath('hasil/anim/%04d.jpg'%f)
 if os.path.exists(path):continue
 t=f/15;i=bisect.bisect_right(cuts,t);u=(t-cuts[i-1])/(cuts[i]-cuts[i-1])
 di,ra,c=shots[i-1]
 for side in walls:
  for o in walls[side]:o.hide_render=(side==(-1 if c[1]<0 else 1))
 pose('dika',di);pose('rafi',ra)
 bpy.context.view_layer.update();ob['dika_hat'].matrix_world=ob['dika_skull'].matrix_world@A.REST
 for j in range(5):
  for o in ob['rafi_extra'+str(j)].children:o.hide_render=(c[1]<0 and j<3)
 for o in mic:o.hide_render=c[1]>0 and c!=lock
 G.cam(c[:3],c[3:6],c[6]*(1 if c==lock else 1.03-.055*ease(u)),0,fokus=c[3:6])
 A.balik(ob['halaman'],move(10.41,12.26) if i==7 else 0)

 sc.render.filepath=path;bpy.ops.render.render(write_still=True)
