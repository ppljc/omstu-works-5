from pathlib import Path
import sys
from PIL import Image
from docx.shared import Cm

root = Path(__file__).resolve().parent
skill = Path(r"C:\Users\ppljc\AppData\Roaming\kimi-desktop\daimon-share\daimon\runtime\kimi-code\home\plugins\managed\kimi-word\skills\kimi-word")
sys.path.insert(0, str(skill / "scripts" / "verify"))
from opc import edit_docx

unpacked = root / "schematic_fix_work" / "unpacked"
png = root / "A4_Schematic_from_assignment.png"
with edit_docx(str(unpacked)) as doc:
    shape = doc.inline_shapes[0]
    rid = shape._inline.graphic.graphicData.pic.blipFill.blip.embed
    doc.part.related_parts[rid]._blob = png.read_bytes()
    with Image.open(png) as im:
        width = Cm(15)
        height = int(width * im.height / im.width)
    shape.width = width
    shape.height = height
    print("replaced", rid, "size_cm", width.cm, height / Cm(1))
