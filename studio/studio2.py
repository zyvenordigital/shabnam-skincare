# Shabnam product photography, shot in Blender Cycles. Units are centimetres.
import bpy, math, json, sys, os, random
from mathutils import Vector
from PIL import Image, ImageDraw, ImageFont
D='/home/claude/studio/'
FR={ # liquid, wall, surface, ink, name
 'malta':((1,.40,.035),(.62,.33,.17),(.70,.42,.25)),'kheera':((.45,.72,.28),(.33,.40,.25),(.44,.50,.34)),'anaar':((.62,.012,.05),(.47,.20,.19),(.56,.28,.25)),'tarbooz':((1,.24,.24),(.66,.34,.30),(.74,.44,.38)),
 'aam':((1,.50,.04),(.68,.43,.15),(.74,.52,.24)),'jamun':((.16,.02,.24),(.30,.22,.33),(.38,.30,.41)),'nariyal':((.93,.89,.80),(.56,.50,.41),(.66,.60,.50)),'nimbu':((.82,.85,.18),(.55,.54,.24),(.64,.63,.33))}
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True); s=bpy.context.scene; s.render.engine='CYCLES'; c=s.cycles; c.device='CPU'; c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'; c.max_bounces=14; c.transmission_bounces=12; c.transparent_max_bounces=14; c.glossy_bounces=6; c.diffuse_bounces=3; c.sample_clamp_indirect=4; c.caustics_reflective=False; c.caustics_refractive=False; c.use_adaptive_sampling=True; c.adaptive_threshold=.03; s.view_settings.view_transform='AgX'; s.view_settings.look='AgX - Punchy'; s.view_settings.exposure=.62; s.render.threads_mode='AUTO'; s.render.use_persistent_data=True; return s
def mat(name,**k):
    m=bpy.data.materials.new(name); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']
    for a,v in k.items():
        i=b.inputs[a.replace('_',' ')]; i.default_value=(*v,1) if isinstance(v,tuple) and len(v)==3 and i.type=='RGBA' else v
    return m
def bump(m,scale,strength,dist=.02,detail=6,kind='NOISE',stretch=None):
    t=m.node_tree; n=t.nodes; co=n.new('ShaderNodeTexCoord'); mp=n.new('ShaderNodeMapping'); tx=n.new('ShaderNodeTexNoise' if kind=='NOISE' else 'ShaderNodeTexVoronoi'); tx.inputs['Scale'].default_value=scale
    if kind=='NOISE': tx.inputs['Detail'].default_value=detail
    if stretch: mp.inputs['Scale'].default_value=stretch
    b=n.new('ShaderNodeBump'); b.inputs['Strength'].default_value=strength; b.inputs['Distance'].default_value=dist; t.links.new(co.outputs['Object'],mp.inputs[0]); t.links.new(mp.outputs[0],tx.inputs['Vector']); t.links.new(tx.outputs[0],b.inputs['Height']); t.links.new(b.outputs[0],n['Principled BSDF'].inputs['Normal']); return tx
def vary(m,tx,a,b,lo=.35,hi=.65):
    t=m.node_tree; r=t.nodes.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position=lo; r.color_ramp.elements[1].position=hi; r.color_ramp.elements[0].color=(*a,1); r.color_ramp.elements[1].color=(*b,1); t.links.new(tx.outputs[0],r.inputs[0]); t.links.new(r.outputs[0],t.nodes['Principled BSDF'].inputs['Base Color']); return r
def obj(name,v,f,m,smooth=True,uv=None):
    me=bpy.data.meshes.new(name); me.from_pydata(v,[],f); me.update(); o=bpy.data.objects.new(name,me); bpy.context.collection.objects.link(o); o.data.materials.append(m)
    if smooth:
        for p in me.polygons: p.use_smooth=True
    if uv:
        l=me.uv_layers.new()
        for p in me.polygons:
            for li,vi in zip(p.loop_indices,p.vertices): l.data[li].uv=uv[vi]
    return o
def fillet(pts,n=8): # [(r,z,radius)] to a smooth outline
    out=[]
    for i,(x,y,r) in enumerate(pts):
        if r<=0 or i in(0,len(pts)-1): out.append((x,y)); continue
        p=Vector((x,y)); a=(Vector(pts[i-1][:2])-p); b=(Vector(pts[i+1][:2])-p); r=min(r,a.length*.49,b.length*.49); a=p+a.normalized()*r; b=p+b.normalized()*r
        for k in range(n+1): t=k/n; q=a*(1-t)**2+p*2*t*(1-t)+b*t*t; out.append((q.x,q.y))
    return out
def lathe(name,pts,m,seg=128,n=8,z=0,autos=None):
    P=fillet(pts,n); v=[];f=[]
    for x,y in P:
        for i in range(seg): a=i/seg*2*math.pi; v.append((max(x,1e-4)*math.cos(a),max(x,1e-4)*math.sin(a),y+z))
    for j in range(len(P)-1):
        for i in range(seg): k=(i+1)%seg; f.append((j*seg+i,j*seg+k,(j+1)*seg+k,(j+1)*seg+i))
    return obj(name,v,f,m)
def glass(tint=(1,1,1),rough=0.0):
    m=bpy.data.materials.new('glass'); m.use_nodes=True; t=m.node_tree; t.nodes.clear(); o=t.nodes.new('ShaderNodeOutputMaterial'); g=t.nodes.new('ShaderNodeBsdfGlass'); g.inputs['Color'].default_value=(*tint,1); g.inputs['Roughness'].default_value=rough; g.inputs['IOR'].default_value=1.5; tr=t.nodes.new('ShaderNodeBsdfTransparent'); tr.inputs[0].default_value=(*[.9*c for c in tint],1); lp=t.nodes.new('ShaderNodeLightPath'); mx=t.nodes.new('ShaderNodeMixShader'); ma=t.nodes.new('ShaderNodeMath'); ma.operation='MAXIMUM'; t.links.new(lp.outputs['Is Shadow Ray'],ma.inputs[0]); t.links.new(lp.outputs['Is Diffuse Ray'],ma.inputs[1]); t.links.new(ma.outputs[0],mx.inputs[0]); t.links.new(g.outputs[0],mx.inputs[1]); t.links.new(tr.outputs[0],mx.inputs[2]); t.links.new(mx.outputs[0],o.inputs[0]); return m
def liquid(c,milky=False):
    if milky: return mat('cream',Base_Color=c,Roughness=.35,Subsurface_Weight=.5,Subsurface_Scale=.4,Subsurface_Radius=(1.,.8,.6))
    m=bpy.data.materials.new('liquid'); m.use_nodes=True; t=m.node_tree; t.nodes.clear(); o=t.nodes.new('ShaderNodeOutputMaterial'); g=t.nodes.new('ShaderNodeBsdfRefraction'); g.inputs['IOR'].default_value=1.36; gl=t.nodes.new('ShaderNodeBsdfGlossy'); gl.inputs['Roughness'].default_value=.02; fr=t.nodes.new('ShaderNodeFresnel'); fr.inputs[0].default_value=1.2; m1=t.nodes.new('ShaderNodeMixShader'); t.links.new(fr.outputs[0],m1.inputs[0]); t.links.new(g.outputs[0],m1.inputs[1]); t.links.new(gl.outputs[0],m1.inputs[2]); tr=t.nodes.new('ShaderNodeBsdfTransparent'); tr.inputs[0].default_value=(*[min(1,x**.5) for x in c],1); lp=t.nodes.new('ShaderNodeLightPath'); mx=t.nodes.new('ShaderNodeMixShader'); t.links.new(lp.outputs['Is Shadow Ray'],mx.inputs[0]); ss=t.nodes.new('ShaderNodeBsdfTranslucent'); ss.inputs[0].default_value=(*c,1); df=t.nodes.new('ShaderNodeBsdfDiffuse'); df.inputs[0].default_value=(*c,1); ad=t.nodes.new('ShaderNodeMixShader'); ad.inputs[0].default_value=.45; t.links.new(ss.outputs[0],ad.inputs[1]); t.links.new(df.outputs[0],ad.inputs[2]); gel=t.nodes.new('ShaderNodeMixShader'); gel.inputs[0].default_value=.46; t.links.new(m1.outputs[0],gel.inputs[1]); t.links.new(ad.outputs[0],gel.inputs[2]); t.links.new(gel.outputs[0],mx.inputs[1]); t.links.new(tr.outputs[0],mx.inputs[2]); t.links.new(mx.outputs[0],o.inputs['Surface']); ab=t.nodes.new('ShaderNodeVolumeAbsorption'); ab.inputs['Color'].default_value=(*c,1); ab.inputs['Density'].default_value=.34; t.links.new(ab.outputs[0],o.inputs['Volume']); return m
def metal(): m=mat('alu',Base_Color=(.80,.77,.73),Metallic=1.,Roughness=.27); bump(m,60,.05,.004,3,stretch=(1,1,40)); return m
def label(pr,W,H,k,ink):
    p=D+f"tex/{pr['id']}.png"; im=Image.new('RGBA',(W,H),(*ink,0)); d=ImageDraw.Draw(im); T=lambda s:ImageFont.truetype(D+'tenor.ttf',int(s*k)); 
    def F(s,w=500): f=ImageFont.truetype(D+'figtree.ttf',int(s*k)); f.set_variation_by_axes([w]); return f
    c=(*ink,255); y=0
    def line(t,f,gap,sp=0):
        nonlocal y; w=sum(d.textlength(ch,font=f)+sp*k for ch in t)-sp*k; x=(W-w)/2
        for ch in t: d.text((x,y),ch,font=f,fill=c); x+=d.textlength(ch,font=f)+sp*k
        y+=gap*k
    line('Shabnam',T(196),262,2); y+=pr.get('gap',120)*k
    line(pr['name'].split(' ')[0],F(74,600),96,1)
    ws=pr['what'].split(' '); lines=[' '.join(ws)] if len(' '.join(ws))<17 else [' '.join(ws[:-1]),ws[-1]] if 'SPF' not in ws else [' '.join(ws[:-2]),' '.join(ws[-2:])]
    for l in lines: line(l,F(62,450),80,.5)
    y=H-66*k; line(pr['size'],F(50,450),0,.5); im.save(p); return p
def decal(path,r,z0,h,arc,ink_rough=.35,rfun=None,m=None):
    m=bpy.data.materials.new('ink'); m.use_nodes=True; t=m.node_tree; b=t.nodes['Principled BSDF']; b.inputs['Roughness'].default_value=ink_rough; i=t.nodes.new('ShaderNodeTexImage'); i.image=bpy.data.images.load(path); t.links.new(i.outputs[0],b.inputs['Base Color']); t.links.new(i.outputs[1],b.inputs['Alpha']); v=[];uv=[];f=[];N=48;M=24
    for j in range(M+1):
        for k in range(N+1): a=-math.pi/2+(k/N-.5)*arc; z=z0+h*j/M; x,y=(math.cos(a)*r,math.sin(a)*r) if not rfun else rfun(a,z); v.append((x,y,z)); uv.append((k/N,j/M))
    for j in range(M):
        for k in range(N): q=j*(N+1)+k; f.append((q,q+1,q+N+2,q+N+1))
    o=obj('label',v,f,m,True,uv); o.visible_shadow=False; o.visible_diffuse=False; o.visible_transmission=False; o.visible_glossy=False; return o
def drops(R,z0,z1,n,seed,m): # condensation, sitting on the glass
    rnd=random.Random(seed); bpy.ops.mesh.primitive_uv_sphere_add(segments=20,ring_count=12,radius=1); s=bpy.context.object; s.data.materials.append(m); [setattr(p,'use_smooth',True) for p in s.data.polygons]; s.hide_render=True; me=s.data
    for i in range(n):
        a=rnd.uniform(0,2*math.pi); z=rnd.uniform(z0,z1); q=.018+rnd.random()**4*.10; d=abs((a+math.pi/2+math.pi)%(2*math.pi)-math.pi)
        if d<.8 and q>.03: continue
        o=bpy.data.objects.new('d',me); o.location=(R*math.cos(a),R*math.sin(a),z); o.scale=(q*.45,q,q*rnd.uniform(1,1.35)); o.rotation_euler=(0,0,a); bpy.context.collection.objects.link(o)
def pack(pr,wet=True,lift=0):
    f=pr['fruit']; c=FR[f][0]; milky=f=='nariyal'; before=set(bpy.data.objects); G=glass(); L=liquid(c,milky); A=metal(); dark=(24,30,26); light=(250,246,238); s=pr['shape']; ink=dark if f in('nariyal','nimbu','kheera','aam') else light
    if s=='dropper':
        k=.82 if pr['size']=='15 ml' else 1; R,H=1.72,5.9
        lathe('body',[(0,0,0),(R,0,.22),(R,H,.42),(.92,H+.12,.16),(.92,H+1.0,0),(.70,H+1.0,0),(.70,H,.12),(R-.2,H-.32,.32),(R-.2,.62,.30),(0,.62,0)],G)
        lathe('serum',[(0,.612,0),(R-.192,.612,.30),(R-.192,H-1.15,0),(R-.26,H-1.2,0),(0,H-1.2,0)],L)
        decal(label(pr,1500,1500,1.0,ink),R+.006,.95,3.9,3.9/R*1.0)
        n0=set(bpy.data.objects); lathe('collar',[(0,H+.2,0),(1.08,H+.2,.05),(1.08,H+1.75,.09),(.72,H+1.75,0),(0,H+1.75,0)],A)
        rub=mat('rubber',Base_Color=(.90,.87,.81) if not milky else (.12,.13,.12),Roughness=.48); lathe('bulb',[(0,H+1.7,0),(.72,H+1.7,.06),(.66,H+2.1,.2),(.60,H+3.9,.56),(0,H+3.9,0)],rub)
        lathe('pip',[(.27,H+.3,0),(.27,1.9,.2),(.12,1.2,0),(.08,1.2,0),(.2,1.95,.2),(.2,H+.3,0)],G,64)
        if lift: lathe('fill',[(0,3.6,0),(.192,3.6,0),(.192,1.97,.15),(.082,1.22,0),(0,1.22,0)],L,48)
        for o in set(bpy.data.objects)-n0: o.location.z+=lift
        if wet: drops(R+.01,.5,H-.6,150,pr['seed'],G)
        top=(H+3.95)*k
    elif s in('pump','spray'):
        R,H=(2.35,9.4) if s=='pump' else (1.95,9.2); k=1
        lathe('body',[(0,0,0),(R,0,.3),(R,H,.55),(1.05,H+.2,.2),(1.05,H+.8,0),(.8,H+.8,0),(.8,H,.2),(R-.22,H-.35,.45),(R-.22,.6,.4),(0,.6,0)],G)
        lathe('fill',[(0,.592,0),(R-.212,.592,.4),(R-.212,H-1.3,0),(0,H-1.32,0)],L); decal(label(pr,1500,2100,1.28,ink),R+.006,1.5,5.9,4.214/R)
        if s=='pump':
            lathe('collar',[(0,H+.25,0),(1.25,H+.25,.06),(1.25,H+1.5,.1),(.45,H+1.55,.05),(.45,H+2.3,0),(0,H+2.3,0)],A); lathe('head',[(0,H+2.2,0),(.98,H+2.2,.08),(.98,H+2.75,.12),(0,H+2.8,0)],A)
            bpy.ops.mesh.primitive_cylinder_add(radius=.26,depth=2.3,vertices=48,location=(-1.55,0,H+2.5),rotation=(0,math.pi/2+.06,0)); o=bpy.context.object; o.data.materials.append(A); [setattr(p,'use_smooth',len(p.vertices)==4) for p in o.data.polygons]; mb=o.modifiers.new('b','BEVEL'); mb.width=.04; mb.segments=3; top=H+2.8
        else: lathe('cap',[(0,H+.22,0),(1.2,H+.22,.06),(1.2,H+3.3,.12),(0,H+3.34,0)],A); top=H+3.34
        if wet: drops(R+.01,.5,H-.5,190,pr['seed'],G)
    elif s=='jar':
        R,H=3.05,3.5; k=.72 if pr['size']=='15 ml' else 1
        lathe('body',[(0,0,0),(R,0,.35),(R,H,.3),(R-.35,H+.05,.05),(R-.35,H-.02,0),(R-.42,.95,.6),(0,.95,0)],G); lathe('cream',[(0,.94,0),(R-.412,.94,.6),(R-.345,H-.1,0),(0,H-.12,0)],mat('cr',Base_Color=tuple(x*.75+.25*y for x,y in zip(c,(1,.95,.9))) if f!='jamun' else (.30,.14,.36),Roughness=.4,Subsurface_Weight=.4,Subsurface_Scale=.3,Subsurface_Radius=(1.,.6,.5)))
        decal(label({**pr,'gap':6},1900,860,.98,dark if f not in('jamun','anaar') else light),R+.006,.62,2.3,5.08/R); lathe('lid',[(0,H+.08,0),(R+.02,H+.08,.05),(R+.02,H+1.75,.12),(0,H+1.8,0)],A)
        if wet: drops(R+.01,.4,H-.3,110,pr['seed'],G)
        top=(H+1.8)*k
    else:
        k=1; H=10.6; z0=2.1; N=128; M=60; v=[];uv=[];fc=[]
        rad=lambda t:(1.72+.95*(t*t*(3-2*t)),1.72*(1-t**1.6)+.045)
        for j in range(M+1):
            t=j/M; rx,ry=rad(t)
            for i in range(N): a=2*math.pi*i/N; v.append((rx*math.cos(a),ry*math.sin(a),z0+H*t)); uv.append((i/N,t))
        for j in range(M):
            for i in range(N): q=(i+1)%N; fc.append((j*N+i,j*N+q,(j+1)*N+q,(j+1)*N+i))
        body=tuple(x*.74+y*.26 for x,y in zip(c,(.80,.72,.62))) if not milky else (.80,.76,.68); m=mat('tube',Base_Color=body,Roughness=.42,Coat_Weight=.15,Coat_Roughness=.3,Subsurface_Weight=.08,Subsurface_Scale=.2); tx=bump(m,.55,.10,.25,2); obj('tube',v,fc,m,True,uv)
        bpy.ops.mesh.primitive_cube_add(size=1,location=(0,0,z0+H+.32)); o=bpy.context.object; o.scale=(5.36,.12,.95); o.data.materials.append(m); mb=o.modifiers.new('b','BEVEL'); mb.width=.04; mb.segments=2
        for i in range(5): bpy.ops.mesh.primitive_cube_add(size=1,location=(0,-.065,z0+H+.05+i*.15)); q=bpy.context.object; q.scale=(5.2,.02,.045); q.data.materials.append(m)
        def rf(a,z): rx,ry=rad((z-z0)/H); return ((rx+.004)*math.cos(a),(ry+.006)*math.sin(a))
        decal(label(pr,1500,2100,1.36,dark if f in('nariyal','aam','kheera') else light),1.72,z0+2.6,5.7,4.07/1.95,rfun=rf); lathe('cap',[(0,0,0),(1.62,0,.12),(1.70,2.0,.06),(0,2.06,0)],A); top=z0+H+.8
    objs=[o for o in bpy.data.objects if o not in before]; e=bpy.data.objects.new('pack',None); bpy.context.collection.objects.link(e)
    for o in objs: o.parent=e
    if k!=1: e.scale=(k,)*3
    return e,top
def ball(m,loc,r,scale=(1,1,1),rot=(0,0,0),fn=None,seg=96):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg,ring_count=seg//2,radius=1); o=bpy.context.object
    if fn:
        for v in o.data.vertices: v.co=Vector(fn(*v.co))
    [setattr(p,'use_smooth',True) for p in o.data.polygons]; o.scale=tuple(r*x for x in scale); o.rotation_euler=rot; o.location=loc; o.data.materials.append(m); return o
def fruit(f,x,y,z=0,q=1.,rot=0):
    if f=='malta':
        m=mat('or',Base_Color=(.86,.22,.012),Roughness=.36,Subsurface_Weight=.18,Subsurface_Scale=.4); bump(m,34,.42,.05,2,'VORONOI'); return ball(m,(x,y,z+3.5*q),3.6*q,(1,1,.96),(.4,.3,rot),lambda a,b,c:(a,b,c-.09*math.exp(-((a*a+b*b)/.02)) if c>0 else c))
    if f=='nimbu':
        m=mat('le',Base_Color=(.83,.62,.03),Roughness=.36,Subsurface_Weight=.2,Subsurface_Scale=.3); bump(m,30,.4,.05,2,'VORONOI'); return ball(m,(x,y,z+2.35*q),2.4*q,(1,1,1),(0,1.45,rot),lambda a,b,c:(a,b,c*1.18+math.copysign(.16,c)*max(0,abs(c)-.86)/.14))
    if f=='anaar':
        m=mat('po',Base_Color=(.40,.02,.03),Roughness=.33); tx=bump(m,1.6,.25,.12,8); vary(m,tx,(.36,.012,.02),(.62,.10,.05)); o=ball(m,(x,y,z+3.55*q),3.7*q,(1,1,.95),(.62,0,0),lambda a,b,c:(a*(1+.022*math.cos(6*math.atan2(b,a))),b*(1+.022*math.cos(6*math.atan2(b,a))),c+max(0,c-.93)*1.6)); v=[];fc=[]; N=72
        for j in range(9):
            t=j/8
            for i in range(N): a=i/N*2*math.pi; sp=abs(((a*6/(2*math.pi))%1)-.5)*2; hgt=t*(.13+.20*sp); rr=.17+.02*t+.13*t*t*(.6+.6*sp); v.append((rr*math.cos(a),rr*math.sin(a),.99+hgt))
        for j in range(8):
            for i in range(N): k=(i+1)%N; fc.append((j*N+i,j*N+k,(j+1)*N+k,(j+1)*N+i))
        c=obj('crown',v,fc,m); c.modifiers.new('s','SOLIDIFY').thickness=.03; c.location=o.location; c.rotation_euler=o.rotation_euler; c.scale=o.scale; return
    if f=='kheera':
        m=mat('cu',Base_Color=(.05,.14,.02),Roughness=.38); tx=bump(m,3,.35,.08,5,stretch=(1,1,.16)); vary(m,tx,(.025,.085,.012),(.13,.25,.05),.4,.7); o=ball(m,(x,y,z+1.65*q),1.7*q,(1,1,4.2),(math.pi/2,0,rot+1.2),lambda a,b,c:(a,b,math.copysign(abs(c)**.72,c))); return o
    if f=='tarbooz':
        m=mat('wm',Base_Color=(.05,.17,.03),Roughness=.34); tx=bump(m,1.3,.05,.05,4,stretch=(2.6,2.6,.35)); vary(m,tx,(.02,.075,.012),(.24,.38,.10),.44,.56); return ball(m,(x,y,z+5.4*q),5.5*q,(1,1,1.06),(1.2,.3,rot))
    if f=='aam':
        m=mat('mg',Base_Color=(.84,.36,.03),Roughness=.38,Subsurface_Weight=.15,Subsurface_Scale=.4); tx=bump(m,.8,.12,.05,8); vary(m,tx,(.86,.42,.03),(.80,.20,.03),.4,.72); return ball(m,(x,y,z+2.75*q),2.9*q,(1,.93,1.38),(1.35,.2,rot),lambda a,b,c:(a+.16*c*c,b,c))
    if f=='jamun':
        m=mat('jm',Base_Color=(.035,.008,.05),Roughness=.42,Coat_Weight=.2); tx=bump(m,2.2,.1,.05,6); vary(m,tx,(.02,.004,.035),(.11,.06,.15)); r=random.Random(4)
        for i in range(8): ball(m,(x+r.uniform(-3.4,3.4)*q,y+r.uniform(-2,2)*q,z+1.2*q),1.25*q,(1,1,1.32),(1.5,0,r.uniform(0,6)),seg=48)
        return
    m=mat('co',Base_Color=(.17,.085,.04),Roughness=.9); tx=bump(m,7,1.,.25,10,stretch=(1,1,.12)); vary(m,tx,(.06,.03,.015),(.30,.17,.09)); return ball(m,(x,y,z+4.5*q),4.6*q,(1,1,1.04),(1.1,.3,rot))
def world(f,strength=.42):
    w=bpy.data.worlds.new('w'); bpy.context.scene.world=w; w.use_nodes=True; b=w.node_tree.nodes['Background']; b.inputs[0].default_value=(.86,.90,1,1); b.inputs[1].default_value=strength
def area(loc,to,size,power,col=(1,1,1)):
    l=bpy.data.lights.new('a','AREA'); l.shape='RECTANGLE'; l.size,l.size_y=size; l.energy=power; l.color=col; o=bpy.data.objects.new('a',l); o.location=loc; o.rotation_euler=(Vector(to)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); bpy.context.collection.objects.link(o); return o
def sun(rot,power=4.2,angle=.9,col=(1,.89,.74)):
    l=bpy.data.lights.new('s','SUN'); l.energy=power; l.angle=math.radians(angle); l.color=col; o=bpy.data.objects.new('s',l); o.rotation_euler=rot; bpy.context.collection.objects.link(o); return o
def room(f,depth=17): # plaster wall curving into the table
    wall,floor=FR[f][1],FR[f][2]; m=mat('pl',Base_Color=wall,Roughness=.86); tx=bump(m,.5,.22,.25,10); vary(m,tx,tuple(x*.90 for x in wall),tuple(min(1,x*1.08) for x in wall),.3,.7); v=[];fc=[]; P=[(-140,0)]+[(depth-6+6*math.sin(t),6-6*math.cos(t)) for t in [i/24*math.pi/2 for i in range(25)]]+[(depth,60)]
    for y,z in P: v+=[(-70,y,z),(70,y,z)]
    for i in range(len(P)-1): fc.append((2*i,2*i+1,2*i+3,2*i+2))
    return obj('room',v,fc,m)
def slab(w,d,h,x=0,y=0,z=0,col=(.60,.53,.44),rot=0): # travertine
    m=mat('st',Base_Color=col,Roughness=.6); tx=bump(m,1.1,.5,.08,12,stretch=(.35,.35,2.6)); vary(m,tx,tuple(c*.78 for c in col),tuple(min(1,c*1.12) for c in col),.35,.62); bpy.ops.mesh.primitive_cube_add(size=1,location=(x,y,z+h/2),rotation=(0,0,rot)); o=bpy.context.object; o.scale=(w,d,h); bpy.ops.object.transform_apply(location=False,rotation=False,scale=True); o.data.materials.append(m); b=o.modifiers.new('b','BEVEL'); b.width=.09; b.segments=4; return o
def leaves(seed,centre,dv,n=8): # out of shot, only their shadows are seen
    r=random.Random(seed); m=mat('leaf',Base_Color=(.05,.1,.03)); 
    for s in range(n):
        L=r.uniform(5,8); a=-1.1+s/(n-1)*2.2+r.uniform(-.08,.08); w=L*.13; v=[];f=[]
        for i in range(13): t=i/12; e=w*math.sin(math.pi*t**.8); v+=[(-e,t*L,0),(e,t*L,0)]
        for i in range(12): f.append((2*i,2*i+1,2*i+3,2*i+2))
        o=obj('leaf',v,f,m); q=dv.to_track_quat('Z','Y'); from_=q@Vector((math.sin(a)*1.2,math.cos(a)*1.2-5,0)); o.location=Vector(centre)+from_; o.rotation_mode='QUATERNION'; from mathutils import Quaternion; o.rotation_quaternion=q@Quaternion((0,0,1),-a); o.scale=(1.3,)*3; o.visible_camera=False; o.visible_glossy=False; o.visible_transmission=False
def camera(loc,to,lens,focus,fstop,w,h,scale=1):
    s=bpy.context.scene; c=bpy.data.cameras.new('c'); c.lens=lens; c.sensor_width=36; c.dof.use_dof=True; c.dof.focus_distance=focus; c.dof.aperture_fstop=fstop; o=bpy.data.objects.new('c',c); o.location=loc; o.rotation_euler=(Vector(to)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); bpy.context.collection.objects.link(o); s.camera=o; s.render.resolution_x,s.render.resolution_y=int(w*scale),int(h*scale); s.render.resolution_percentage=100; return o
def shoot(path,spp): s=bpy.context.scene; s.cycles.samples=spp; s.render.image_settings.file_format='PNG'; s.render.filepath=path; bpy.ops.render.render(write_still=True)
def product(pr,out,w=900,h=1080,spp=80,scale=1):
    reset(); f=pr['fruit']; world(f); room(f); base=1.1; slab(13 if pr['shape']!='jar' else 14,9,base,0,.4,rot=.08); e,top=pack(pr); e.location=(0,0,base); e.rotation_euler=(0,0,.10)
    big=pr['shape'] in('pump','spray','tube'); side=1 if pr['seed']%2 else -1; q={'tarbooz':1.05,'nariyal':.95}.get(f,1.05 if big else .9); fruit(f,side*(4.9 if not big else 5.6),9.2 if f!='jamun' else 6.2,0,q,side*.5)
    S=sun((math.radians(50),0,math.radians(-52)),5.4,.6); bpy.context.view_layer.update(); dv=S.matrix_world.to_3x3()@Vector((0,0,-1)); area((-9,-8,13),(0,0,4),(6,10),260); area((9,-4,8),(0,0,5),(1.2,11),200,(1,.95,.88)); area((3,8,1.6+top*.5),(0,0,base+top*.45),(7,8),150).visible_camera=False; leaves(pr['seed'],Vector((side*2.5,13,9.5))-dv*26,dv)
    c=base+top/2; view={'jar':12.5,'dropper':15.2}.get(pr['shape'],19.4); 
    if pr['size']=='15 ml': view*=.9
    dist=view/(36*h/w/85); camera((1.2,-dist,c+dist*.10),(0,0,c+view*.015),85,dist,1.3,w,h,scale); shoot(out,spp)

PR={p['id']:p for p in json.load(open(D+'products.json'))}
def light(target,seed,lx,power=5.4): S=sun((math.radians(50),0,math.radians(-52)),power,.6); bpy.context.view_layer.update(); dv=S.matrix_world.to_3x3()@Vector((0,0,-1)); leaves(seed,Vector(lx)-dv*30,dv); return dv
def frame(wide,x,z,vh,w,h,out,spp,scale,fs=1.6,border=None):
    dist=vh/(24 if not wide else 36*h/w)*75 if wide else vh/(36)*75; o=camera((x+.8,-dist,z+dist*.075),(x,0,z),75,dist,fs,w,h,scale)
    if not wide: o.data.sensor_fit='VERTICAL'; o.data.sensor_height=36
    s=bpy.context.scene
    if border: s.render.use_border=True; s.render.use_crop_to_border=True; s.render.border_min_x,s.render.border_max_x,s.render.border_min_y,s.render.border_max_y=border
    shoot(out,spp)
def hero(wide,lift,out,spp,scale,border=None):
    reset(); world('malta'); room('malta',19); b=1.6; slab(15,10,b,.6,.6,rot=.06); slab(9,7,b+1.5,8.6,5.6,rot=-.2) ; p=PR['malta-serum']; e,top=pack(p,lift=lift); e.location=(0,0,b); e.rotation_euler=(0,0,.10); fruit('malta',7.6,6.2,b+1.5,.92,.4); fruit('malta',-5.0,10.5,0,.95,1.4)
    if lift>4.7: ball(liquid(FR['malta'][0]),(0,0,b+1.2+lift-.16),.15,(1,1,1.35),seg=32)
    light(0,3,(-2.5,17,13)); area((-9,-8,14),(0,0,5),(6,11),300); area((9,-4,9),(0,0,5),(1.2,12),220,(1,.95,.88)); area((3,8,9),(0,0,6),(7,10),170).visible_camera=False
    frame(wide,-6.3 if wide else 0,b+6.7 if wide else b+1.6,17.6 if wide else 28,1600 if wide else 900,900 if wide else 1600,out,spp,scale,1.5,border)
def family(wide,out,spp,scale):
    reset(); world('nariyal'); room('nariyal',20); slab(13,10,1.2,-5.2,.8,rot=.05); slab(9.5,9,3.2,4.4,1.8,rot=-.05); slab(9,8,1.2,12.2,.6,rot=.08,col=(.62,.50,.40))
    for i,x,y,z,a in(('kheera-gel',-8.0,1.4,1.2,.1),('malta-serum',-1.9,-.8,1.2,.14),('tarbooz-cream',4.4,.6,3.2,.06),('aam-sun',11.4,.6,1.2,-.06)): e,_=pack(PR[i]); e.location=(x,y,z); e.rotation_euler=(0,0,a)
    fruit('malta',2.6,8.5,3.2,.8,.4); fruit('nimbu',-4.8,6.4,1.2,.9,.5)
    light(0,8,(0,18,15)); area((-14,-9,15),(0,0,5),(8,11),420); area((17,-5,9),(2,0,5),(1.4,12),260,(1,.95,.88)); area((2,9,9),(2,0,6),(20,9),240).visible_camera=False
    frame(wide,-8.4 if wide else 1.9,7.4 if wide else 1.0,28.5 if wide else 60,1600 if wide else 900,900 if wide else 1600,out,spp,scale,2.2)
