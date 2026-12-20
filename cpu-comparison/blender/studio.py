import bpy as b, math,os,random,json
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
random.seed(44)
b.ops.wm.read_factory_settings(use_empty=True)
s=b.context.scene
s.render.engine='CYCLES';s.cycles.samples=28;s.cycles.max_bounces=5;s.cycles.use_denoising=False;s.render.film_transparent=True
s.render.resolution_x=s.render.resolution_y=1400;s.render.resolution_percentage=100
s.world=b.data.worlds.new('Skylight');s.world.use_nodes=True;s.world.node_tree.nodes['Background'].inputs[0].default_value=(.68,.79,1,1)
s.view_settings.look='AgX - Medium High Contrast'
def mat(c,metal=0,r=.36):
 m=b.data.materials.new(c);m.use_nodes=True;z=m.node_tree.nodes.get('Principled BSDF').inputs;z[0].default_value=tuple((int(c[i:i+2],16)/255)**2.2 for i in (0,2,4))+(1,);z['Metallic'].default_value=metal;z['Roughness'].default_value=r;return m
white=mat('fffcf5');stone=mat('b2bbc4');black=mat('263142',.35);glass=mat('435466',.64,.12);wood=mat('bc8757');pv=mat('132c59',.47,.19);silver=mat('c1d4e4',.65);grid=mat('56749b',.5);grass=mat('657454');leaf=mat('829465');blue=mat('137bff')
def box(x,y,z,w,d,h,m,be=.012,rot=0):
 b.ops.mesh.primitive_cube_add(size=1,location=(x,y,z));o=b.context.object;o.dimensions=w,d,h;b.ops.object.transform_apply(location=False,rotation=False,scale=True);o.rotation_euler.x=rot;o.data.materials.append(m)
 if be:
  q=o.modifiers.new('edge','BEVEL');q.segments=3;q.width=min(be,min(w,d,h)*.25);o.modifiers.new('normal','WEIGHTED_NORMAL')
 return o
box(0,0,-.18,9.7,7.6,.4,white,.17);box(0,0,-.42,9.35,7.25,.14,black,.06)
box(-.6,.35,.2,6.6,4.65,.35,stone,.05)
box(-.55,.45,1.76,5.9,3.9,2.85,white)
box(-.55,-1.51,1.68,5.85,.09,2.54,black)
for i in range(5):
 box(-3.09+i*.825,-1.57,1.68,.788,.052,2.39,glass)
for i in range(19):box(.73+i*.088,-1.65,1.68,.064,.21,2.54,wood)
for x in [-3.61,2.44]:box(x,.28,1.8,.22,4.65,3.1,white)
for i in range(3):box(-1.45,-2.08-i*.42,.315-i*.103,4.35,.43,.115,white)
for i in range(5):box(2+i*.46,-2.78,.073,.39,1.08,.1,stone)
for i in range(16):box(3.52,-1.4+i*.245,.056,1.75,.215,.08,wood)
# utility wall and conduit runs
for y in [.0,.32,.52,.99]:
 box(2.65,y,.78,.06,.047,1.19,black);box(2.65,y,2.85,.058,.044,1.39,black)
box(2.69,.23,1.81,.29,1.13,1.23,black,.1);box(2.84,.23,1.81,.18,1.11,1.19,white,.12)
box(2.94,.23,1.91,.02,.58,.25,black);box(2.96,.23,1.89,.02,.31,.064,blue)
box(2.68,1.27,1.73,.31,.65,.8,stone,.04)
for i in range(5):box(2.85,1.04+.106*i,1.77,.08,.073,.2,black)
ang=.263
def roof(x,y,z,w,d,h,m,be=0):
 return box(x-.55,.39+y*math.cos(ang)-z*math.sin(ang),3.84+y*math.sin(ang)+z*math.cos(ang),w,d,h,m,be,ang)
for j in range(32):
 y=-1.86+j*.12;h=.71+y*math.tan(ang);box(-.55,.39+y,3.1+h/2,6.12,.122,h,wood,0)
roof(0,0,0,6.97,5.18,.21,black,.035);roof(0,0,-.136,6.98,5.19,.088,white,.02)
for i in range(6):
 for j in range(2):
  x=(i-2.5)*1.047;y=(j-.5)*2.11
  roof(x,y,.184,1.028,2.09,.098,silver,.01);roof(x,y,.239,.983,2.044,.023,pv)
  for k in range(1,6):roof(x-.49+k*.163,y,.251,.006,2.04,.003,grid)
  for k in range(1,12):roof(x,y-1.02+k*.17,.251,.98,.006,.003,grid)
for x,y,r in [(-4.13,-1.5,.46),(-4.03,1.3,.79),(3.83,2.99,.56),(1.37,-2.88,.34),(-4,-2.7,.35)]:
 box(x,y,r*.7,.115,.115,r*1.5,wood)
 for i in range(17):
  b.ops.mesh.primitive_ico_sphere_add(subdivisions=2,radius=r*random.uniform(.29,.61),location=(x+r*random.uniform(-.6,.6),y+r*random.uniform(-.6,.6),1.86*r+r*random.uniform(-.62,.65)));o=b.context.object;o.scale.z=1.38;o.data.materials.append(random.choice([grass,leaf]))
def aim(o,v):o.rotation_euler=(Vector(v)-o.location).to_track_quat('-Z','Y').to_euler()
for loc,power,size in [((-5,-6,10),1850,5),((4,4,7),1200,4)]:
 b.ops.object.light_add(type='AREA',location=loc);o=b.context.object;o.data.energy=power;o.data.shape='DISK';o.data.size=size;aim(o,(0,0,0))
b.ops.object.camera_add(location=(9,-13,10));cam=s.camera=b.context.object;aim(cam,(0,0,1.48));cam.data.type='ORTHO';cam.data.ortho_scale=12.82;b.context.view_layer.update()
wire=[]
for o in s.objects:
 if o.type!='MESH' or len(o.data.vertices)>8 or min(o.dimensions)<.02:continue
 pts=[world_to_camera_view(s,cam,o.matrix_world@v.co) for v in o.data.vertices]
 for e in o.data.edges:
  wire.append([[round(pts[i].x,5),round(1-pts[i].y,5)] for i in e.vertices])
json.dump(wire,open('assets/wire.json','w'))
for mode in ['house','clay']:
 if mode=='clay':
  for o in s.objects:
   if o.type=='MESH':o.data.materials[0]=white
  s.cycles.samples=10;s.render.resolution_percentage=68
 s.render.filepath=os.path.abspath('assets/'+mode+'.png');b.ops.render.render(write_still=True)
