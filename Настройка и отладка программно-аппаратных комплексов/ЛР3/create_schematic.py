from pathlib import Path
from uuid import uuid4
import json

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "A4_Amplifier"
OUT.mkdir(exist_ok=True)

def uid(): return str(uuid4())
def q(s): return '"' + str(s).replace('\\','\\\\').replace('"','\\"') + '"'
def effects(size=1.27, justify=None):
    j = f" (justify {justify})" if justify else ""
    return f"(effects (font (size {size} {size})){j})"
def prop(name, value, x, y, hide=False):
    return f"(property {q(name)} {q(value)} (at {x} {y} 0) {effects()}{' (hide yes)' if hide else ''})"
def pin(num, name, x, y, angle, length=2.54):
    return f"(pin passive line (at {x} {y} {angle}) (length {length}) (name {q(name)} {effects()}) (number {q(num)} {effects()}))"
def graphic_rectangle(x1,y1,x2,y2):
    return f"(rectangle (start {x1} {y1}) (end {x2} {y2}) (stroke (width 0.254) (type default)) (fill (type none)))"
def graphic_poly(points):
    p = ' '.join(f"(xy {x} {y})" for x,y in points)
    return f"(polyline (pts {p}) (stroke (width 0.254) (type default)) (fill (type none)))"

# symbol name -> (reference prefix, value, pins, graphics)
SYMS = {
 "R": ("R", "MLT-0.125", [pin("1","~",0,5.08,270),pin("2","~",0,-5.08,90)], [graphic_rectangle(-2.032,-2.54,2.032,2.54)]),
 "R_TRIM": ("R", "SP5", [pin("1","1",0,7.62,270),pin("2","2",0,-7.62,90),pin("3","wiper",7.62,0,180)], [graphic_rectangle(-2.032,-5.08,2.032,5.08),graphic_poly([(2.032,0),(5.08,0),(3.81,1.27)])]),
 "C": ("C", "KM-5b", [pin("1","~",0,5.08,270),pin("2","~",0,-5.08,90)], [graphic_poly([(-2.54,0.762),(2.54,0.762)]),graphic_poly([(-2.54,-0.762),(2.54,-0.762)])]),
 "D": ("VD", "KD521A", [pin("A","A",0,5.08,270),pin("K","K",0,-5.08,90)], [graphic_poly([(-2.032,1.27),(2.032,1.27),(0,-1.27),(-2.032,1.27)]),graphic_poly([(-2.032,-1.27),(2.032,-1.27)])]),
 "ZT": ("VT", "KT503G", [pin("B","B",-7.62,0,0),pin("6","C",7.62,2.54,180),pin("3","E",0,-7.62,90)], [graphic_rectangle(-3.81,-5.08,3.81,5.08)]),
 "K553UD2": ("D", "K553UD2", [pin("5","IN+",-12.7,2.54,0),pin("4","IN-",-12.7,-2.54,0),pin("6","OFFSET",-12.7,-7.62,0),pin("11","+U",0,12.7,270),pin("3","-U",0,-12.7,90),pin("10","OUT",12.7,2.54,180),pin("12","FC",12.7,-2.54,180)], [graphic_poly([(-7.62,7.62),(-7.62,-7.62),(7.62,0),(-7.62,7.62)])]),
 "X1": ("X", "SNP59-20", [pin(n,n,-10.16,y,0) for n,y in zip(["29C","13C","26C","2C","32C","31C","4C","27C"],[8.89,6.35,3.81,1.27,-1.27,-3.81,-6.35,-8.89])], [graphic_rectangle(-7.62,-10.16,7.62,10.16)])
}

def symbol_definition(name, embedded=False):
    ref,val,pins,graphics = SYMS[name]
    libname = "A4_Symbols:" + name if embedded else name
    drawings = '\n'.join(graphics)
    connections = '\n'.join(pins)
    return f'''(symbol {q(libname)} (pin_names (offset 0.5)) (exclude_from_sim no) (in_bom yes) (on_board yes)
 {prop("Reference",ref,0,12.7)} {prop("Value",val,0,15.24)} {prop("Footprint","",0,17.78,True)} {prop("Datasheet","",0,20.32,True)} {prop("Description","Variant A4 component",0,22.86,True)}
 (symbol "{name}_0_1" {drawings}) (symbol "{name}_1_1" {connections}) )'''

# component id, symbol, x, y, value, footprint, pin -> net
Rstd="A4_Footprints:R_Axial_P10.16mm"
Cstd="A4_Footprints:C_Radial_P5.00mm"
Dstd="A4_Footprints:D_Axial_P10.16mm"
Tstd="A4_Footprints:TO-92_KT503G"
components=[
 ("R1","R_TRIM",45,80,"SP5-5 68 Ohm","A4_Footprints:Trimmer_SP5_5",{"1":"N27C","2":"N32C","3":"R1_WIPER"}),
 ("D1","K553UD2",90,80,"K553UD2","A4_Footprints:TO-99-12_K553UD2",{"5":"N27C","4":"R1_WIPER","6":"N32C","11":"N2C","3":"N32C","10":"D1_OUT","12":"D1_OUT"}),
 ("C1","C",115,105,"KM-5b 1200 pF",Cstd,{"1":"N32C","2":"D1_OUT"}),
 ("C2","C",140,45,"KM-5b 1200 pF",Cstd,{"1":"D1_OUT","2":"N26C"}),
 ("R2","R",155,60,"510 Ohm",Rstd,{"1":"D1_OUT","2":"R2_C4"}),
 ("C4","C",170,60,"KM-5b 1200 pF",Cstd,{"1":"R2_C4","2":"N26C"}),
 ("C3","C",140,85,"KM-5b 1200 pF",Cstd,{"1":"D1_OUT","2":"N26C"}),
 ("R3","R",155,100,"10 kOhm",Rstd,{"1":"D1_OUT","2":"N26C"}),
 ("R4","R",195,35,"10 kOhm",Rstd,{"1":"N29C","2":"N26C"}),
 ("VT1","ZT",210,75,"KT503G",Tstd,{"B":"N26C","6":"N26C","3":"VT1_E"}),
 ("R5","R",210,105,"510 Ohm",Rstd,{"1":"VT1_E","2":"R6_WIPER"}),
 ("VT2","ZT",230,45,"KT503G",Tstd,{"B":"N26C","6":"VT2_C","3":"VT2_C"}),
 ("C5","C",250,25,"KM-5b 270 pF",Cstd,{"1":"N29C","2":"VT2_C"}),
 ("VD1","D",130,135,"KD521A",Dstd,{"K":"N31C","A":"VD1_VD2"}),
 ("VD2","D",150,135,"KD521A",Dstd,{"K":"VD1_VD2","A":"VT2_C"}),
 ("R6","R_TRIM",250,105,"SP5-14 10 kOhm","A4_Footprints:Trimmer_SP5_14",{"1":"VT3_E","2":"R6_WIPER","3":"N4C"}),
 ("VD3","D",270,110,"D818D",Dstd,{"K":"VT3_E","A":"N4C"}),
 ("R7","R",285,35,"510 Ohm",Rstd,{"1":"N13C","2":"VT3_B"}),
 ("VT3","ZT",290,75,"KT503G",Tstd,{"B":"VT3_B","6":"OUT1","3":"VT3_E"}),
 ("VD4","D",315,35,"KD521A",Dstd,{"A":"N13C","K":"VD4_VD5"}),
 ("VD5","D",315,60,"KD521A",Dstd,{"A":"VD4_VD5","K":"OUT1"}),
 ("R8","R",315,100,"10 kOhm",Rstd,{"1":"OUT1","2":"N4C"}),
 ("X1","X1",30,35,"SNP59-20","A4_Footprints:SNP59-20_Used08",{"29C":"N29C","13C":"N13C","26C":"N26C","2C":"N2C","32C":"N32C","31C":"N31C","4C":"N4C","27C":"N27C"})
]

# Correct VT2: source drawing labels base B, collector 3 right, emitter K top.
# Symbol for VT2 is rotated by using a dedicated definition with collector 3 right and emitter 6 top.
SYMS["ZT2"]=("VT","KT503G",[pin("B","B",-7.62,0,0),pin("3","C",7.62,0,180),pin("6","E",0,7.62,270)],[graphic_rectangle(-3.81,-5.08,3.81,5.08)])
components=[(r,"ZT2" if r=="VT2" else s,x,y,v,f,{"B":"N26C","3":"VT2_C","6":"N26C"} if r=="VT2" else nets) for r,s,x,y,v,f,nets in components]

lib = "(kicad_symbol_lib (version 20211014) (generator kimi_a4)\n" + '\n'.join(symbol_definition(n) for n in SYMS) + "\n)\n"
(OUT/"A4_Symbols.kicad_sym").write_text(lib,encoding="utf-8")

# Compute pin positions in schematic coordinates (library Y axis is inverted on placement).
def pin_xy(comp, pnum):
    ref,sname,x,y,val,fp,nets=comp
    for p in SYMS[sname][2]:
        # parse our known pin representation via regex
        import re
        m=re.search(r'\(number "([^"]+)"',p)
        if m and m.group(1)==str(pnum):
            a=re.search(r'\(at ([-\d.]+) ([-\d.]+) ([-\d.]+)\)',p)
            px,py=float(a.group(1)),float(a.group(2))
            return x+px,y-py
    raise KeyError((ref,pnum))

lib_instances='\n'.join(symbol_definition(n, embedded=True) for n in SYMS)
components=[(r,s,round(x/1.27)*1.27,round(y/1.27)*1.27,v,f,nets) for r,s,x,y,v,f,nets in components]
wire_items=[]; label_items=[]; symbol_items=[]; terminals={}
# Keep real wires between all pins: local labels are not used as a substitute for drawing.
import re, heapq, math
GRID=1.27
for ci,comp in enumerate(components):
    ref,sname,x,y,val,fp,nets=comp
    props=[prop("Reference",ref,x,y-15.24),prop("Value",val,x,y-12.7),prop("Footprint",fp,x,y+17.78,True),prop("Datasheet","",x,y+20.32,True),prop("Description","Variant A4",x,y+22.86,True)]
    instpins=[]
    for pnum,net in nets.items():
        px,py=pin_xy(comp,pnum)
        instpins.append(f'(pin {q(pnum)} (uuid {uid()}))')
        pd=next(p for p in SYMS[sname][2] if re.search(r'\(number "([^"]+)"',p).group(1)==str(pnum))
        a=re.search(r'\(at ([-\d.]+) ([-\d.]+) ([-\d.]+)\)',pd)
        ang=int(float(a.group(3)))
        dx={0:-3.81,180:3.81,90:0,270:0}[ang]
        dy={0:0,180:0,90:3.81,270:-3.81}[ang]
        ex,ey=round(px+dx,2),round(py+dy,2)
        terminals.setdefault(net,[]).append(((px,py),(ex,ey)))
        if ref=="X1":
            label_items.append(f'(label {q(net)} (at {ex} {ey} 0) {effects(1.0,"left bottom")} (uuid {uid()}))')
    symbol_items.append(f'''(symbol (lib_id {q("A4_Symbols:"+sname)}) (at {x} {y} 0) (unit 1) (exclude_from_sim no) (in_bom yes) (on_board yes) (dnp no) (uuid {uid()})
 {' '.join(props)} {' '.join(instpins)} (instances (project "A4_Amplifier" (path "/a4a4a4a4-0000-4000-8000-000000000001" (reference {q(ref)}) (unit 1)))) )''')

# Named power/signal buses use labels; local connections are drawn with wires.
for net,pts in list(terminals.items()):
    if len(pts)>4:
        for pin,stub in pts:
            if not any(f'(label {q(net)} ' in s and f'(at {stub[0]} {stub[1]} ' in s for s in label_items):
                label_items.append(f'(label {q(net)} (at {stub[0]} {stub[1]} 0) {effects(1.0,"left bottom")} (uuid {uid()}))')
terminals={net:pts for net,pts in terminals.items() if len(pts)<=4}

def grid(p): return (round(p[0]/GRID),round(p[1]/GRID))
def point(g): return (round(g[0]*GRID,2),round(g[1]*GRID,2))
# Symbol bodies are obstacles; their own terminals remain accessible.
blocked=set()
for ref,sname,x,y,val,fp,nets in components:
    gx,gy=grid((x,y))
    rx=10 if sname in ("K553UD2","X1") else (7 if sname in ("ZT","ZT2") else 4)
    ry=11 if sname in ("K553UD2","X1") else (7 if sname in ("ZT","ZT2","R_TRIM") else 4)
    for ix in range(gx-rx,gx+rx+1):
        for iy in range(gy-ry,gy+ry+1): blocked.add((ix,iy))
for net,pts in terminals.items():
    for a,b in pts:
        blocked.discard(grid(a)); blocked.discard(grid(b))

occupied={}; all_segments=[]; junction_points=set()
def add_seg(a,b,net):
    if a!=b:
        all_segments.append((a,b,net))
        ga,gb=grid(a),grid(b)
        if ga[0]==gb[0]:
            for iy in range(min(ga[1],gb[1]),max(ga[1],gb[1])+1): occupied.setdefault((ga[0],iy),set()).add(net)
        elif gb[1]==ga[1]:
            for ix in range(min(ga[0],gb[0]),max(ga[0],gb[0])+1): occupied.setdefault((ix,ga[1]),set()).add(net)

def route(starts,goal,net):
    openq=[]; dist={}; prev={}
    for s in starts:
        dist[s]=0; heapq.heappush(openq,(0,0,s,None))
    best=None; prev_dir={}
    while openq:
        f,g,cur,pdir=heapq.heappop(openq)
        if g!=dist.get(cur): continue
        if cur==goal: best=cur; break
        for dx,dy in ((1,0),(-1,0),(0,1),(0,-1)):
            nxt=(cur[0]+dx,cur[1]+dy)
            if not (7<=nxt[0]<=310 and 7<=nxt[1]<=155): continue
            if nxt in blocked and nxt not in starts and nxt!=goal: continue
            foreign=occupied.get(nxt,set())-{net}
            if foreign and nxt not in starts and nxt!=goal: continue
            cost=1+(0.16 if pdir and pdir!=(dx,dy) else 0)
            ng=g+cost
            if ng<dist.get(nxt,1e9):
                dist[nxt]=ng; prev[nxt]=cur; prev_dir[nxt]=(dx,dy)
                h=abs(nxt[0]-goal[0])+abs(nxt[1]-goal[1])
                heapq.heappush(openq,(ng+h,ng,nxt,(dx,dy)))
    if best is None: raise RuntimeError("Schematic route failed: "+net)
    path=[best]
    while path[-1] not in starts: path.append(prev[path[-1]])
    path.reverse()
    return [point(g) for g in path]

# Reserve every pin stub before routing, so later paths cannot cross unprocessed pins.
import random
base_order=sorted(terminals,key=lambda n:-len(terminals[n]))
for attempt in range(80):
    occupied={}; all_segments=[]
    for net,pts in terminals.items():
        for pin,stub in pts: add_seg(pin,stub,net)
    collision=False
    for net,pts in terminals.items():
        for pin,stub in pts:
            if occupied.get(grid(stub),set())-{net}: collision=True
    if collision: raise RuntimeError("Pin stub collision")
    order=base_order[:] if attempt==0 else random.Random(500+attempt).sample(base_order,len(base_order))
    try:
        for net in order:
            pts=terminals[net]
            reached={grid(pts[0][1])}
            remaining=[grid(p[1]) for p in pts[1:]]
            while remaining:
                goal=min(remaining,key=lambda g:min(abs(g[0]-s[0])+abs(g[1]-s[1]) for s in reached))
                path=route(reached,goal,net)
                for a,b in zip(path,path[1:]): add_seg(a,b,net)
                reached.update(grid(p) for p in path); remaining.remove(goal)
        print("Schematic routed, attempt",attempt+1)
        break
    except RuntimeError:
        if attempt==79: raise

for a,b,net in all_segments:
    wire_items.append(f'(wire (pts (xy {a[0]} {a[1]}) (xy {b[0]} {b[1]})) (stroke (width 0) (type default)) (uuid {uid()}))')
# Explicit junctions at T/branched nodes of the same electrical net.
for net,pts in terminals.items():
    degree={}
    for a,b,n in all_segments:
        if n!=net: continue
        for p in (a,b):
            g=grid(p); degree[g]=degree.get(g,0)+1
    for g,d in degree.items():
        if d>=3:
            x,y=point(g); junction_points.add((x,y))
for x,y in sorted(junction_points):
    wire_items.append(f'(junction (at {x} {y}) (diameter 0) (color 0 0 0 0) (uuid {uid()}))')

root_uuid="a4a4a4a4-0000-4000-8000-000000000001"
sch=f'''(kicad_sch (version 20231120) (generator eeschema) (generator_version "8.0") (uuid {root_uuid})
 (paper "A3") (title_block (title "A4 Amplifier") (date "2026-12-06") (rev "1") (company "OmSTU"))
 (lib_symbols {lib_instances})
 {' '.join(wire_items)} {' '.join(label_items)} {' '.join(symbol_items)}
 (sheet_instances (path "/" (page "1")))
 (embedded_fonts no)
)'''
(OUT/"A4_Amplifier.kicad_sch").write_text(sch,encoding="utf-8")
project={"board":{},"boards":[],"cvpcb":{"equivalence_files":[]},"libraries":{"pinned_footprint_libs":[],"pinned_symbol_libs":[]},"meta":{"filename":"A4_Amplifier.kicad_pro","version":1},"net_settings":{"classes":[{"name":"Default","clearance":0.2,"track_width":0.25,"via_diameter":0.8,"via_drill":0.4}]},"pcbnew":{"last_paths":{},"page_layout_descr_file":""},"schematic":{"annotate_start_num":0,"drawing":{"default_line_thickness":6.0,"default_text_size":50.0}},"sheets":[[root_uuid,"Root"]],"text_variables":{}}
(OUT/"A4_Amplifier.kicad_pro").write_text(json.dumps(project,indent=2),encoding="utf-8")
(OUT/"fp-lib-table").write_text('(fp_lib_table (version 7) (lib (name "A4_Footprints")(type "KiCad")(uri "${KIPRJMOD}/A4_Footprints.pretty")(options "")(descr "Project A4 footprints")))\n',encoding="utf-8")
(OUT/"sym-lib-table").write_text('(sym_lib_table (version 7) (lib (name "A4_Symbols")(type "KiCad")(uri "${KIPRJMOD}/A4_Symbols.kicad_sym")(options "")(descr "Project A4 symbols")))\n',encoding="utf-8")
print(OUT)
print(f"Components: {len(components)}, nets: {len(set(n for *_,nets in components for n in nets.values()))}")
