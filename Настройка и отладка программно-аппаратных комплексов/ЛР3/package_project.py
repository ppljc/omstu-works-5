from pathlib import Path
import zipfile
root=Path(__file__).resolve().parent
p=root/'A4_Amplifier'
base=['A4_Amplifier.kicad_pro','A4_Amplifier.kicad_sch','A4_Amplifier.kicad_pcb','A4_Symbols.kicad_sym','fp-lib-table','sym-lib-table','A4_Amplifier.net','ERC.txt','DRC.txt','A4_Schematic.pdf','A4_PCB.pdf','A4_Schematic.png','A4_Placement.png','A4_Routing.png','A4_PCB_3D.png','Прочти_меня.txt']
files=[p/n for n in base]
files+=sorted((p/'A4_Footprints.pretty').glob('*.kicad_mod'))
files+=sorted((p/'3dmodels').glob('*.step'))
for f in files:
    if not f.is_file(): raise FileNotFoundError(f)
out=root/'A4_Amplifier_KiCad10.zip'
with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
    for f in files: z.write(f,Path('A4_Amplifier')/f.relative_to(p))
with zipfile.ZipFile(out) as z:
    bad=z.testzip()
    print('Archive:',out)
    print('Files:',len(z.namelist()),'test:',bad or 'OK')
print('Size:',out.stat().st_size)
