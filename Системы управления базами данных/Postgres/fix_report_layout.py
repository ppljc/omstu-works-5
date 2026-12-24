from pathlib import Path
from lxml import etree

path = Path(r"C:\Users\ppljc\omstu-works-5\Системы управления базами данных\Postgres\work_report\unpacked\word\document.xml")
W = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
NS = {"w": W}
parser = etree.XMLParser(remove_blank_text=False)
tree = etree.parse(str(path), parser)
body = tree.getroot().find("w:body", NS)

# Pair each placeholder table with its own numbered caption, always below it.
tables = list(body.findall("w:tbl", NS))
captions = {}
for paragraph in list(body.findall("w:p", NS)):
    text = "".join(paragraph.xpath(".//w:t/text()", namespaces=NS))
    for number in range(10, 20):
        if text.startswith(f"Рисунок {number} – "):
            captions[number] = paragraph
            body.remove(paragraph)
            break
fixed_tables = 0
for number, table in zip(range(10, 20), tables):
    if number in captions:
        table.addnext(captions[number])
        for paragraph in table.findall(".//w:p", NS):
            p_pr = paragraph.find("w:pPr", NS)
            if p_pr is None:
                p_pr = etree.Element(f"{{{W}}}pPr")
                paragraph.insert(0, p_pr)
            if p_pr.find("w:keepNext", NS) is None:
                p_pr.insert(0, etree.Element(f"{{{W}}}keepNext"))
        row_pr = table.find("w:tr/w:trPr", NS)
        if row_pr is None:
            row = table.find("w:tr", NS)
            row_pr = etree.Element(f"{{{W}}}trPr")
            row.insert(0, row_pr)
        if row_pr.find("w:cantSplit", NS) is None:
            row_pr.insert(0, etree.Element(f"{{{W}}}cantSplit"))
        fixed_tables += 1

# Keep each task description and its bullet list on one page.
fixed_lists = 0
children = list(body)
for i, paragraph in enumerate(children):
    if paragraph.tag != f"{{{W}}}p":
        continue
    text = "".join(paragraph.xpath(".//w:t/text()", namespaces=NS))
    if not text.startswith("Описание работы:"):
        continue
    group = [paragraph]
    j = i + 1
    while j < len(children):
        candidate = children[j]
        if candidate.tag != f"{{{W}}}p":
            break
        style = candidate.find("w:pPr/w:pStyle", NS)
        if style is None or style.get(f"{{{W}}}val") != "a5":
            break
        group.append(candidate)
        j += 1
    for item in group[:-1]:
        p_pr = item.find("w:pPr", NS)
        if p_pr is None:
            p_pr = etree.Element(f"{{{W}}}pPr")
            item.insert(0, p_pr)
        if p_pr.find("w:keepNext", NS) is None:
            keep_next = etree.Element(f"{{{W}}}keepNext")
            p_pr.insert(0, keep_next)
    fixed_lists += 1

tree.write(str(path), encoding="UTF-8", xml_declaration=True, standalone=True)
print(f"Placeholder captions moved: {fixed_tables}")
print(f"Task blocks protected: {fixed_lists}")
