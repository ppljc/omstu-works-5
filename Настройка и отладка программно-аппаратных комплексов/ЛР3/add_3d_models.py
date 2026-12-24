from pathlib import Path
import shutil
import pcbnew
ROOT=Path(__file__).resolve().parent
OUT=ROOT/'A4_Amplifier'
DEST=OUT/'3dmodels'; DEST.mkdir(exist_ok=True)
BASE=Path(r'C:\Program Files\KiCad\10.0\share\kicad\3dmodels')
models={
 'R':('Resistor_THT.3dshapes','R_Axial_DIN0207_L6.3mm_D2.5mm_P10.16mm_Horizontal.step'),
 'C':('Capacitor_THT.3dshapes','C_Disc_D5.0mm_W2.5mm_P5.00mm.step'),
 'VD':('Diode_THT.3dshapes','D_DO-35_SOD27_P10.16mm_Horizontal.step'),
 'VT':('Package_TO_SOT_THT.3dshapes','TO-92_Inline_Wide.step'),
 'X':('Connector_PinHeader_2.54mm.3dshapes','PinHeader_1x08_P2.54mm_Vertical.step'),
 'TRIM':('Potentiometer_THT.3dshapes','Potentiometer_Bourns_3296Y_Vertical.step'),
 'D1':('','TO-99-12.wrl'),
}
for folder,name in models.values():
    if not folder:
        continue
    src=BASE/folder/name
    if not src.exists(): raise FileNotFoundError(src)
    shutil.copy2(src,DEST/name)
board=pcbnew.LoadBoard(str(OUT/'A4_Amplifier.kicad_pcb'))
for f in board.GetFootprints():
    ref=f.GetReference()
    if ref=='D1': key='D1'
    elif ref in ('R1','R6'): key='TRIM'
    elif ref.startswith('VT'): key='VT'
    elif ref.startswith('VD'): key='VD'
    elif ref.startswith('R'): key='R'
    elif ref.startswith('C'): key='C'
    elif ref.startswith('X'): key='X'
    else: continue
    name=models[key][1]
    f.Models().clear()
    m=pcbnew.FP_3DMODEL(); m.m_Filename='${KIPRJMOD}/3dmodels/'+name
    scale=1/2.54 if ref=='D1' else 1.0
    m.m_Scale=pcbnew.VECTOR3D(scale,scale,scale)
    offsets={'R':(-5.08,0,0),'VD':(-5.08,0,0),'C':(-2.5,0,0),'VT':(-2.54,0,0),'X':(0.5,8.89,0),'TRIM':(2.54,0,0)}
    ox,oy,oz=(0,0,0) if ref=='D1' else offsets[key]
    m.m_Offset=pcbnew.VECTOR3D(ox,oy,oz)
    m.m_Rotation=pcbnew.VECTOR3D(0,0,0)
    f.Add3DModel(m)
    print(ref,name)
pcbnew.SaveBoard(str(OUT/'A4_Amplifier.kicad_pcb'),board)
