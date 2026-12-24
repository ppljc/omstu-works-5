from pathlib import Path
from uuid import uuid4
import math, heapq, random, sys, os
import pcbnew
from create_schematic import components, OUT

LIB=OUT/"A4_Footprints.pretty"
LIB.mkdir(exist_ok=True)
def uid(): return str(uuid4())
def text(kind,value,x,y,layer="F.SilkS",hide=False):
    return f'(fp_text {kind} "{value}" (at {x} {y}) (layer "{layer}"){(" hide") if hide else ""} (uuid {uid()}) (effects (font (size 1 1) (thickness 0.15))))'
def pad(num,x,y,shape="circle",size=1.6,drill=0.8):
    return f'(pad "{num}" thru_hole {shape} (at {x} {y}) (size {size} {size}) (drill {drill}) (layers "*.Cu" "*.Mask") (uuid {uid()}))'
def line(x1,y1,x2,y2,layer="F.SilkS",width=0.2):
    return f'(fp_line (start {x1} {y1}) (end {x2} {y2}) (stroke (width {width}) (type solid)) (layer "{layer}") (uuid {uid()}))'
def make_fp(name,pads,ref="REF**",value="",w=6,h=4):
    body=[text("reference",ref,0,-h/2-1),text("value",value,0,h/2+1,hide=True)]
    body += [line(-w/2,-h/2,w/2,-h/2),line(w/2,-h/2,w/2,h/2),line(w/2,h/2,-w/2,h/2),line(-w/2,h/2,-w/2,-h/2)]
    body += pads
    s=f'(footprint "{name}" (version 20240108) (generator pcbnew) (generator_version "8.0") (layer "F.Cu") (descr "Custom footprint for A4") (attr through_hole) '+ ' '.join(body)+')\n'
    (LIB/(name+".kicad_mod")).write_text(s,encoding="utf-8")

make_fp("R_Axial_P10.16mm",[pad("1",-5.08,0,"rect"),pad("2",5.08,0)],"R","MLT-0.125",12,3)
make_fp("C_Radial_P5.00mm",[pad("1",-2.5,0,"rect"),pad("2",2.5,0)],"C","KM-5b",7,4)
make_fp("D_Axial_P10.16mm",[pad("A",-5.08,0,"rect"),pad("K",5.08,0)],"VD","Diode",12,3)
make_fp("TO-92_KT503G",[pad("B",-2.54,0,"rect"),pad("6",0,0),pad("3",2.54,0)],"VT","KT503G",7,4)
make_fp("Trimmer_SP5_5",[pad("1",-2.54,0,"rect"),pad("2",2.54,0),pad("3",0,2.54)],"R","SP5-5",7,7)
make_fp("Trimmer_SP5_14",[pad("1",-2.54,0,"rect"),pad("2",2.54,0),pad("3",0,2.54)],"R","SP5-14",7,7)
make_fp("SNP59-20_Used08",[pad(n,0,(i-3.5)*2.54,"rect" if i==0 else "circle",2.0,1.0) for i,n in enumerate(["29C","13C","26C","2C","32C","31C","4C","27C"])],"X","SNP59-20",5,22)
d1pads=[]
for i in range(12):
    a=math.radians(90-i*30)
    d1pads.append(pad(str(i+1),round(7.5*math.cos(a),4),round(-7.5*math.sin(a),4),"rect" if i==0 else "circle",1.6,0.8))
make_fp("TO-99-12_K553UD2",d1pads,"D","K553UD2",17,17)

board=pcbnew.BOARD()
# 140 x 110 mm board outline
for a,b in [((0,0),(140,0)),((140,0),(140,110)),((140,110),(0,110)),((0,110),(0,0))]:
    seg=pcbnew.PCB_SHAPE(board); seg.SetShape(pcbnew.SHAPE_T_SEGMENT)
    seg.SetStart(pcbnew.VECTOR2I(pcbnew.FromMM(a[0]),pcbnew.FromMM(a[1])))
    seg.SetEnd(pcbnew.VECTOR2I(pcbnew.FromMM(b[0]),pcbnew.FromMM(b[1])))
    seg.SetLayer(pcbnew.Edge_Cuts); seg.SetWidth(pcbnew.FromMM(0.1)); board.Add(seg)

positions={
"X1":(12,45,0),"R1":(28,25,0),"D1":(47,42,0),"C1":(40,67,0),
"C2":(60,20,0),"R2":(75,15,0),"C4":(90,20,0),"C3":(60,38,0),"R3":(72,43,0),
"R4":(100,15,90),"VT1":(82,52,0),"R5":(86,72,0),"VT2":(66,65,0),"C5":(105,27,90),
"VD1":(25,77,0),"VD2":(48,82,0),"R6":(100,76,0),"VD3":(112,64,90),
"R7":(103,43,90),"VT3":(100,56,0),"VD4":(115,18,90),"VD5":(115,38,90),"R8":(110,84,0)
}
netcodes={}
def getnet(name):
    if name not in netcodes:
        n=pcbnew.NETINFO_ITEM(board,name); board.Add(n); netcodes[name]=n.GetNetCode()
    return netcodes[name]

pad_points={}
for ref,sname,x,y,val,fp,nets in components:
    name=fp.split(":",1)[1]
    f=pcbnew.FootprintLoad(str(LIB),name)
    if f is None: raise RuntimeError(name)
    px,py,rot=positions[ref]
    f.SetPosition(pcbnew.VECTOR2I(pcbnew.FromMM(px),pcbnew.FromMM(py)))
    f.SetOrientationDegrees(rot)
    f.SetReference(ref); f.SetValue(val)
    board.Add(f)
    for p in f.Pads():
        pn=p.GetNumber()
        if pn in nets:
            p.SetNetCode(getnet(nets[pn]))
            pad_points[(ref,pn)]=(p.GetPosition().x,p.GetPosition().y,nets[pn])
        else:
            p.SetNetCode(0)

if os.environ.get("UNROUTED"):
    pcbnew.SaveBoard(str(OUT/"A4_Amplifier.kicad_pcb"),board)
    pcbnew.ExportSpecctraDSN(board,str(OUT/"A4_Amplifier.dsn"))
    print("Saved unrouted board and Specctra DSN")
    sys.exit(0)

# Grid router: one copper layer, no vias. Pads and existing foreign tracks are obstacles.
STEP=0.25; W=140; H=110; CLEAR=0.65; PADCLEAR=0.90
NX=int(W/STEP)+1; NY=int(H/STEP)+1

def mm(v): return pcbnew.FromMM(v)/1e6*1e6  # numeric IU per mm scale kept explicit

def xy_mm(p): return (p[0]/1e6,p[1]/1e6)
def grid_of(p):
    x,y,_=p; return (round(x/1e6/STEP),round(y/1e6/STEP))
def iu(g): return pcbnew.FromMM(g*STEP)

def route_net(netname,points,blocked_pads,occupied):
    targets=[grid_of(p) for p in points]
    # connect each pad to nearest already reached point; first pad is the root
    reached={targets[0]}
    paths=[]
    for target in targets[1:]:
        starts=reached
        goal=target
        openq=[]
        for s in starts:
            heapq.heappush(openq,(0,s))
        dist={s:0 for s in starts}; prev={}; found=None
        while openq:
            f,g=heapq.heappop(openq)
            if g==goal: found=g; break
            gx,gy=g
            for dx,dy in ((1,0),(-1,0),(0,1),(0,-1)):
                n=(gx+dx,gy+dy)
                if not (2<=n[0]<NX-2 and 2<=n[1]<NY-2): continue
                if n in occupied and n not in reached and n!=goal: continue
                if n in blocked_pads and n!=goal and n not in reached: continue
                ng=dist[g]+1
                if ng<dist.get(n,10**9):
                    dist[n]=ng; prev[n]=g
                    h=abs(n[0]-goal[0])+abs(n[1]-goal[1])
                    heapq.heappush(openq,(ng+h,n))
        if found is None:
            print('unreachable',netname,'target_mm',(goal[0]*STEP,goal[1]*STEP),'reached',len(reached))
            return None
        path=[found]
        while path[-1] not in starts: path.append(prev[path[-1]])
        path.reverse(); paths.append(path)
        reached.update(path)
    return paths

def attempt(order):
    occupied={}; allpaths={}
    pads_by_grid={}
    for key,p in pad_points.items():
        g=grid_of(p)
        for dx in range(-4,5):
            for dy in range(-4,5):
                if math.hypot(dx*STEP,dy*STEP)<=PADCLEAR:
                    pads_by_grid.setdefault((g[0]+dx,g[1]+dy),set()).add(p[2])
    for netname in order:
        points=[p for p in pad_points.values() if p[2]==netname]
        if len(points)<2: continue
        blocked={g for g,ns in pads_by_grid.items() if any(n!=netname for n in ns)}
        foreign_occupied={g for g,ns in occupied.items() if any(n!=netname for n in ns)}
        paths=route_net(netname,points,blocked,foreign_occupied)
        if paths is None: return None,netname
        allpaths[netname]=paths
        for path in paths:
            for g in path:
                for dx in range(-1,2):
                    for dy in range(-1,2): occupied.setdefault((g[0]+dx,g[1]+dy),set()).add(netname)
    return allpaths,None

nets=sorted(set(n for *_,ns in components for n in ns.values()))
# High-fanout and long connections first; deterministic alternatives if a net gets trapped.
base=sorted(nets,key=lambda n:(-sum(1 for p in pad_points.values() if p[2]==n),n))
solution=None
for k in range(100):
    order=base[:] if k==0 else random.Random(100+k).sample(base,len(base))
    solution,fail=attempt(order)
    if solution is not None:
        print("ROUTED attempt",k+1); break
    print("route retry",k+1,"failed",fail)
if solution is None: raise RuntimeError("Routing failed: "+fail)

for netname,paths in solution.items():
    for path in paths:
        for a,b in zip(path,path[1:]):
            t=pcbnew.PCB_TRACK(board)
            t.SetStart(pcbnew.VECTOR2I(iu(a[0]),iu(a[1])))
            t.SetEnd(pcbnew.VECTOR2I(iu(b[0]),iu(b[1])))
            t.SetWidth(pcbnew.FromMM(0.25)); t.SetLayer(pcbnew.B_Cu)
            t.SetNetCode(getnet(netname)); board.Add(t)

# Board text
for value,x,y,size in [("A4 AMPLIFIER",45,103,1.5),("OmSTU 2026",45,106,1.0)]:
    t=pcbnew.PCB_TEXT(board); t.SetText(value); t.SetLayer(pcbnew.F_SilkS)
    t.SetPosition(pcbnew.VECTOR2I(pcbnew.FromMM(x),pcbnew.FromMM(y)))
    t.SetTextSize(pcbnew.VECTOR2I(pcbnew.FromMM(size),pcbnew.FromMM(size))); board.Add(t)

pcbnew.SaveBoard(str(OUT/"A4_Amplifier.kicad_pcb"),board)
print("Saved",OUT/"A4_Amplifier.kicad_pcb","tracks",len(list(board.GetTracks())))
