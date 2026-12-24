from pathlib import Path
import math
import pcbnew
from PIL import Image,ImageDraw,ImageFont
ROOT=Path(__file__).resolve().parent
OUT=ROOT/'A4_Amplifier'
board=pcbnew.LoadBoard(str(OUT/'A4_Amplifier.kicad_pcb'))
S=15
M=35
W,H=140*S+2*M,110*S+2*M
BG=(5,18,31); COPPER=(68,125,196); PAD=(81,143,211); SILK=(235,229,157); EDGE=(214,220,202); HOLE=(12,27,39)
def pt(p): return (round(M+pcbnew.ToMM(p.x)*S),round(M+pcbnew.ToMM(p.y)*S))
def mm(v): return pcbnew.ToMM(v)
def text_rot(im,xy,text,angle,size=16,fill=SILK):
    font=ImageFont.load_default(size=size)
    box=font.getbbox(text); tw=box[2]-box[0]+8; th=box[3]-box[1]+8
    tile=Image.new('RGBA',(tw,th),(0,0,0,0)); d=ImageDraw.Draw(tile)
    d.text((4-box[0],4-box[1]),text,font=font,fill=fill+(255,))
    tile=tile.rotate(-angle,expand=True,resample=Image.Resampling.BICUBIC)
    im.paste(tile,(round(xy[0]-tile.width/2),round(xy[1]-tile.height/2)),tile)
def shape(draw,s):
    if isinstance(s,pcbnew.PCB_TEXT): return
    if s.GetLayer() not in (pcbnew.F_SilkS,pcbnew.Edge_Cuts): return
    color=EDGE if s.GetLayer()==pcbnew.Edge_Cuts else SILK
    width=max(2,round(mm(s.GetWidth())*S))
    if s.GetShape()==pcbnew.SHAPE_T_SEGMENT:
        draw.line([pt(s.GetStart()),pt(s.GetEnd())],fill=color,width=width)
    elif s.GetShape()==pcbnew.SHAPE_T_CIRCLE:
        c=pt(s.GetCenter()); r=mm(s.GetRadius())*S
        draw.ellipse((c[0]-r,c[1]-r,c[0]+r,c[1]+r),outline=color,width=width)
    elif s.GetShape()==pcbnew.SHAPE_T_ARC:
        # Custom footprints currently use segments; retained for board-level arcs.
        draw.line([pt(s.GetStart()),pt(s.GetEnd())],fill=color,width=width)
def render(with_tracks,name):
    im=Image.new('RGB',(W,H),BG); d=ImageDraw.Draw(im)
    for s in board.GetDrawings(): shape(d,s)
    if with_tracks:
        for t in board.GetTracks():
            if t.GetLayer()==pcbnew.B_Cu:
                d.line([pt(t.GetStart()),pt(t.GetEnd())],fill=COPPER,width=max(3,round(mm(t.GetWidth())*S)))
    for f in board.GetFootprints():
        for s in f.GraphicalItems(): shape(d,s)
    for f in board.GetFootprints():
        for p in f.Pads():
            x,y=pt(p.GetPosition()); sx=mm(p.GetSizeX())*S/2; sy=mm(p.GetSizeY())*S/2
            box=(x-sx,y-sy,x+sx,y+sy)
            if p.GetShape()==pcbnew.PAD_SHAPE_RECT: d.rectangle(box,fill=PAD)
            else: d.ellipse(box,fill=PAD)
            r=mm(p.GetDrillSizeX())*S/2
            if r>0: d.ellipse((x-r,y-r,x+r,y+r),fill=HOLE)
        ref=f.Reference(); pos=pt(ref.GetPosition())
        text_rot(im,pos,f.GetReference(),ref.GetTextAngle().AsDegrees(),size=17)
    for s in board.GetDrawings():
        if isinstance(s,pcbnew.PCB_TEXT) and s.GetLayer()==pcbnew.F_SilkS:
            text_rot(im,pt(s.GetPosition()),s.GetText(),s.GetTextAngle().AsDegrees(),size=19)
    im.save(OUT/name,optimize=True)
    print(name,im.size)
render(False,'A4_Placement.png')
render(True,'A4_Routing.png')
render(True,'A4_PCB_preview.png')
