from pathlib import Path
import pymupdf
from PIL import Image
ROOT=Path(__file__).resolve().parent
OUT=ROOT/'A4_Amplifier'
doc=pymupdf.open(OUT/'A4_Schematic.pdf')
page=doc[0]
mm=72/25.4
clip=pymupdf.Rect(15*mm,5*mm,338*mm,151*mm)
pix=page.get_pixmap(matrix=pymupdf.Matrix(5,5),clip=clip,alpha=False)
pix.save(OUT/'A4_Schematic_full.png')
im=Image.open(OUT/'A4_Schematic_full.png').convert('RGB')
im.thumbnail((2800,1800),Image.Resampling.LANCZOS)
im.save(OUT/'A4_Schematic.png',optimize=True)
im.save(OUT/'A4_Schematic_preview.png',optimize=True)
print('Schematic:',im.size)
