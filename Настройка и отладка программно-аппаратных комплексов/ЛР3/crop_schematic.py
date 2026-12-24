from pathlib import Path
from PIL import Image, ImageEnhance, ImageFilter, ImageOps

root = Path(__file__).resolve().parent
src = root / "source_materials" / "Вариант_А4.png"
out = root / "A4_Schematic_from_assignment.png"

im = Image.open(src)
print("source:", im.size)
im = im.crop((120, 50, 1080, 740)).convert("L")
im = ImageOps.autocontrast(im, cutoff=1)
im = ImageEnhance.Contrast(im).enhance(1.15)
im = im.resize((im.width * 3, im.height * 3), Image.Resampling.LANCZOS)
im = im.filter(ImageFilter.UnsharpMask(radius=1.2, percent=140, threshold=3))
im.save(out, dpi=(300, 300))
print("saved:", out, im.size, out.stat().st_size)
