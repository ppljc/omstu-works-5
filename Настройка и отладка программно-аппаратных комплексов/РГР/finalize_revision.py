import sys, re, copy
from pathlib import Path
from docx import Document
from docx.text.paragraph import Paragraph
from docx.oxml.ns import qn

ROOT = Path(r"C:\Users\ppljc\omstu-works-5\Настройка и отладка программно-аппаратных комплексов\РГР")
VERIFY = Path(r"C:\Users\ppljc\AppData\Roaming\kimi-desktop\daimon-share\daimon\runtime\kimi-code\home\plugins\managed\kimi-word\skills\kimi-word\scripts\verify")
sys.path.insert(0, str(VERIFY))
import opc


def ptext(p): return ''.join(p._p.xpath('.//w:t/text()'))
def settext(p, text):
    ts = p._p.xpath('.//w:t')
    if not ts:
        p.add_run(text)
    else:
        ts[0].text = text
        for t in ts[1:]: t.text = ''

with opc.edit_docx(str(ROOT / 'revision_work' / 'unpacked')) as doc:
    assignment = next(t for t in doc.tables if 'Исходные данные к работе' in '\n'.join(c.text for r in t.rows for c in r.cells))
    values = {
        0: 'Федеральный закон от 27.07.2006 № 149-ФЗ «Об информации, информационных технологиях и о защите информации»;',
        1: 'Федеральный закон от 27.07.2006 № 152-ФЗ «О персональных данных»;',
        2: 'Постановление Правительства РФ от 01.11.2012 № 1119; приказ ФСТЭК России от 18.02.2013 № 21;',
        3: 'Единый реестр российского ПО (reestr.digital.gov.ru); официальные ресурсы «Код Безопасности», «ИнфоТеКС», Kaspersky; каталоги DNS, NIX и Ситилинк.',
        7: '1 Назначение и требования к комплексу; 2 Обзор аналогов и обоснование выбора;',
        8: '3 Подбор аппаратной и программной базы; 4 Интеграция программных и аппаратных средств;',
        9: '5 Настройка, отладка и проверка комплекса; 6 Эксплуатация и обслуживание; заключение; список использованных источников; приложения А и Б.'
    }
    for idx, value in values.items():
        row = assignment.rows[idx]
        # Use the actual final XML cell, not python-docx's omitted-grid placeholder.
        tc = row._tr.findall(qn('w:tc'))[-1]
        p = Paragraph(tc.find(qn('w:p')), row.cells[-1])
        settext(p, value)
    # Remove the accidental narrow fourth cell in the first chapter row.
    row = assignment.rows[7]
    cells = row._tr.findall(qn('w:tc'))
    if len(cells) == 2:
        row._tr.remove(cells[1])
        tcpr = cells[0].find(qn('w:tcPr'))
        tcw = tcpr.find(qn('w:tcW')); tcw.set(qn('w:w'), '9889')
        span = tcpr.find(qn('w:gridSpan')); span.set(qn('w:val'), '4')

    # Table 2 really spans two pages: add the required visible continuation caption.
    cap2 = next(p for p in doc.paragraphs if ptext(p) == 'Таблица 2 — Сравнение альтернатив')
    tbl2 = cap2._p.getnext()
    if tbl2.tag == qn('w:tbl') and len(tbl2.findall(qn('w:tr'))) == 7:
        second = copy.deepcopy(tbl2)
        for pel in second.xpath('.//*[@w14:paraId]'):
            pel.attrib.pop(qn('w14:paraId'), None)
            pel.attrib.pop(qn('w14:textId'), None)
        for tr in list(tbl2.findall(qn('w:tr')))[3:]:
            tbl2.remove(tr)
        for tr in list(second.findall(qn('w:tr')))[1:3]:
            second.remove(tr)
        cont = copy.deepcopy(cap2._p)
        for child in list(cont):
            if child.tag != qn('w:pPr'):
                cont.remove(child)
        cont.attrib.pop(qn('w14:paraId'), None)
        cont.attrib.pop(qn('w14:textId'), None)
        cap2._p.addnext(cont)
        cp = Paragraph(cont, cap2._parent)
        cp.add_run('Продолжение таблицы 2')
        cp.paragraph_format.keep_with_next = True
        cont.addnext(second)
    elif tbl2.tag == qn('w:p') and ptext(Paragraph(tbl2, cap2._parent)) == 'Продолжение таблицы 2':
        # Restore logical order: first part, continuation caption, second part.
        second = tbl2.getnext()
        first = second.getnext()
        if first is not None and first.tag == qn('w:tbl'):
            tbl2.addprevious(first)

    # Cached PAGEREF values match the visually checked 30-page layout.
    pages = {
        'Введение': 6,
        '1 Назначение и требования к комплексу': 7,
        '1.1 Назначение и границы системы': 7,
        '1.2 Модель нарушителя и актуальные угрозы': 7,
        '1.3 Функциональные и технические требования': 8,
        '2 Обзор аналогов и обоснование выбора': 10,
        '2.1 Сравнение программных средств защиты': 10,
        '2.2 Выбор архитектуры': 11,
        '3 Подбор аппаратной и программной базы': 13,
        '3.1 Аппаратная часть': 13,
        '3.2 Программная часть': 14,
        '3.3 Расчёт основных параметров': 15,
        '3.4 Смета проекта': 16,
        '4 Интеграция программных и аппаратных средств': 18,
        '5 Настройка, отладка и проверка комплекса': 21,
        '5.1 Порядок развёртывания': 21,
        '5.2 Диагностика типовых неисправностей': 23,
        '5.3 Программа испытаний': 24,
        '6 Эксплуатация и обслуживание': 25,
        'Заключение': 27,
        'Список использованных источников': 28,
        'Приложение А Матрица доступа': 29,
        'Приложение Б Акт испытаний': 30,
    }
    for pel in doc._body._element.xpath('.//w:sdt//w:p'):
        p = Paragraph(pel, doc._body)
        text = ptext(p)
        for t in pel.xpath('.//w:t'):
            if (t.text or '').startswith('Приложение А.'):
                t.text = t.text.replace('Приложение А.', 'Приложение А', 1)
            elif (t.text or '').startswith('Приложение Б.'):
                t.text = t.text.replace('Приложение Б.', 'Приложение Б', 1)
        text = ptext(p)
        for title, page in pages.items():
            if text.startswith(title):
                # The numeric cached result is inside the PAGEREF field's separate/result run.
                ts = pel.xpath('.//w:t')
                if ts:
                    ts[-1].text = str(page)
                break
print('Assignment and TOC finalized.')
