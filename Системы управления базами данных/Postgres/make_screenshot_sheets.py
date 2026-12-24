from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

root = Path(r"C:\Users\ppljc\omstu-works-5\Системы управления базами данных\Postgres")
out = root / "screenshot_sheets"
out.mkdir(exist_ok=True)
font = ImageFont.truetype(r"C:\Windows\Fonts\arial.ttf", 24)
for lab in sorted(root.glob("ЛР*"), key=lambda p: int(p.name[2:])):
    files = sorted(lab.glob("*.png"), key=lambda p: p.name.lower())
    if not files:
        continue
    cells = []
    for path in files:
        with Image.open(path) as source:
            print(f"{lab.name}/{path.name}: {source.width}x{source.height}, {path.stat().st_size} bytes")
            image = source.convert("RGB")
            image.thumbnail((1000, 620))
            cell = Image.new("RGB", (1020, image.height + 55), "white")
            cell.paste(image, ((1020-image.width)//2, 45))
            ImageDraw.Draw(cell).text((10, 8), path.name, fill="black", font=font)
            cells.append(cell)
    cols = 2
    rows = (len(cells) + cols - 1)//cols
    row_heights = [max(cells[i].height for i in range(r*cols, min((r+1)*cols, len(cells)))) for r in range(rows)]
    sheet = Image.new("RGB", (cols*1020, sum(row_heights)), "#dddddd")
    y = 0
    for r, h in enumerate(row_heights):
        for c in range(cols):
            i = r*cols+c
            if i < len(cells):
                sheet.paste(cells[i], (c*1020, y))
        y += h
    target = out / f"{lab.name}.jpg"
    sheet.save(target, quality=88, optimize=True)
    print(f"SHEET {target}: {sheet.width}x{sheet.height}, {target.stat().st_size} bytes")
