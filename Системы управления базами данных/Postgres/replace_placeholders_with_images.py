from pathlib import Path
import sys

from PIL import Image, ImageDraw, ImageFont
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Pt

ROOT = Path(r"C:\Users\ppljc\omstu-works-5\Системы управления базами данных\Postgres")
VERIFY = Path(r"C:\Users\ppljc\AppData\Roaming\kimi-desktop\daimon-share\daimon\runtime\kimi-code\home\plugins\managed\kimi-word\skills\kimi-word\scripts\verify")
sys.path.insert(0, str(VERIFY))
from opc import edit_docx

placeholder = ROOT / "placeholder_screenshot.png"
image = Image.new("RGB", (1600, 900), "white")
draw = ImageDraw.Draw(image)
draw.rectangle((3, 3, 1596, 896), outline="#808080", width=4)
font = ImageFont.truetype(r"C:\Windows\Fonts\timesbd.ttf", 64)
text = "МЕСТО ДЛЯ СКРИНШОТА"
box = draw.textbbox((0, 0), text, font=font)
draw.text(((1600-(box[2]-box[0]))/2, (900-(box[3]-box[1]))/2-box[1]), text, font=font, fill="black")
image.save(placeholder)

with edit_docx(str(ROOT / "work_report" / "unpacked")) as doc:
    body = doc._element.body
    tables = [t for t in body.tbl_lst if "МЕСТО ДЛЯ СКРИНШОТА" in "".join(t.itertext())]
    for table in tables:
        paragraph = doc.add_paragraph(style="Normal")
        paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
        paragraph.paragraph_format.first_line_indent = Pt(0)
        paragraph.paragraph_format.keep_with_next = True
        paragraph.add_run().add_picture(str(placeholder), width=Pt(447))
        table.addprevious(paragraph._p)
        table.getparent().remove(table)
    print(f"Placeholders replaced: {len(tables)}")
print(placeholder)
