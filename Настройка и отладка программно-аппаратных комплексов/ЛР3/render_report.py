from pathlib import Path
import pymupdf
from PIL import Image,ImageDraw,ImageStat
root=Path(__file__).resolve().parent/'report_check'
pdf=root/'ЛР3_А4_Усилитель_Шмидт_ИВТ-244.pdf'
doc=pymupdf.open(pdf)
pages=[]
for i,page in enumerate(doc):
    pix=page.get_pixmap(matrix=pymupdf.Matrix(1.7,1.7),alpha=False)
    fn=root/f'page_{i+1:02}.png'; pix.save(fn)
    im=Image.open(fn).convert('RGB'); pages.append(im)
    gray=im.convert('L'); stat=ImageStat.Stat(gray)
    dark=sum(1 for v in gray.resize((150,220)).getdata() if v<235)
    print(f'Page {i+1}: {im.size}, nonwhite={dark}/33000')
thumb_w=420; thumb_h=594; margin=20; label=30; cols=3
rows=(len(pages)+cols-1)//cols
sheet=Image.new('RGB',(cols*(thumb_w+margin)+margin,rows*(thumb_h+label+margin)+margin),(210,210,210))
d=ImageDraw.Draw(sheet)
for i,im in enumerate(pages):
    t=im.copy(); t.thumbnail((thumb_w,thumb_h),Image.Resampling.LANCZOS)
    x=margin+(i%cols)*(thumb_w+margin); y=margin+(i//cols)*(thumb_h+label+margin)
    sheet.paste(t,(x,y+label)); d.text((x,y+5),f'Страница {i+1}',fill=(0,0,0))
sheet.save(root/'contact_sheet.png')
print('Pages:',len(pages),'contact:',sheet.size)
