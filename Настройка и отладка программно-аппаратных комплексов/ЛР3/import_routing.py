from pathlib import Path
import pcbnew
ROOT=Path(__file__).resolve().parent/"A4_Amplifier"
p=ROOT/"A4_Amplifier.kicad_pcb"
b=pcbnew.LoadBoard(str(p))
ok=pcbnew.ImportSpecctraSES(b,str(ROOT/"A4_Amplifier.ses"))
print("SES import",ok)
tracks=list(b.GetTracks())
vias=[t for t in tracks if t.Type()==pcbnew.PCB_VIA_T]
front=[t for t in tracks if t.Type()==pcbnew.PCB_TRACE_T and t.GetLayer()==pcbnew.F_Cu]
back=[t for t in tracks if t.Type()==pcbnew.PCB_TRACE_T and t.GetLayer()==pcbnew.B_Cu]
print("Tracks B.Cu",len(back),"F.Cu",len(front),"vias",len(vias))
for value,x,y,size in [("A4 AMPLIFIER",45,103,1.5),("OmSTU 2026",45,106,1.0)]:
    t=pcbnew.PCB_TEXT(b); t.SetText(value); t.SetLayer(pcbnew.F_SilkS)
    t.SetPosition(pcbnew.VECTOR2I(pcbnew.FromMM(x),pcbnew.FromMM(y)))
    t.SetTextSize(pcbnew.VECTOR2I(pcbnew.FromMM(size),pcbnew.FromMM(size))); b.Add(t)
pcbnew.SaveBoard(str(p),b)
