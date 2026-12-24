from pathlib import Path
import sys

root = Path(__file__).resolve().parent
scripts = Path(r"C:\Users\ppljc\AppData\Roaming\kimi-desktop\daimon-share\daimon\runtime\kimi-code\home\plugins\managed\kimi-word\skills\kimi-word\scripts\verify")
sys.path.insert(0, str(scripts))
from opc import edit_docx

with edit_docx(str(root / "model_fix_work" / "unpacked")) as doc:
    shape = doc.inline_shapes[3]
    rid = shape._inline.graphic.graphicData.pic.blipFill.blip.embed
    doc.part.related_parts[rid]._blob = (root / "A4_Amplifier" / "A4_PCB_3D.png").read_bytes()
    print("replaced", rid, "size_cm", shape.width.cm, shape.height.cm)
