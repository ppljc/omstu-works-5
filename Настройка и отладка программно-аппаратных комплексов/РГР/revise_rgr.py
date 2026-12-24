import sys, re, copy
from pathlib import Path
from docx import Document
from docx.text.paragraph import Paragraph
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Pt

ROOT = Path(r"C:\Users\ppljc\omstu-works-5\Настройка и отладка программно-аппаратных комплексов\РГР")
VERIFY = Path(r"C:\Users\ppljc\AppData\Roaming\kimi-desktop\daimon-share\daimon\runtime\kimi-code\home\plugins\managed\kimi-word\skills\kimi-word\scripts\verify")
sys.path.insert(0, str(VERIFY))
import opc


def text_of(el):
    return ''.join(el.itertext()) if not hasattr(el, 'xpath') else ''.join(el.xpath('.//w:t/text()'))


def para_text(p):
    return ''.join(p._p.xpath('.//w:t/text()'))


def replace_para_text(p, new):
    # Preserve paragraph properties and the first run's formatting.
    runs = p._p.xpath('./w:r | ./w:hyperlink/w:r')
    if not runs:
        r = OxmlElement('w:r'); p._p.append(r); runs = [r]
    for r in runs:
        for child in list(r):
            if child.tag != qn('w:rPr'):
                r.remove(child)
    t = OxmlElement('w:t'); t.text = new
    runs[0].append(t)
    for r in runs[1:]:
        r.getparent().remove(r)


def set_cell_text(cell, value):
    ps = cell.paragraphs
    replace_para_text(ps[0], value)
    for p in ps[1:]:
        p._element.getparent().remove(p._element)


def insert_after(anchor, text, bold=False):
    new_p = copy.deepcopy(anchor._p)
    # Clone only formatting, not contents/bookmarks.
    for child in list(new_p):
        if child.tag != qn('w:pPr'):
            new_p.remove(child)
    new_p.attrib.pop(qn('w14:paraId'), None)
    new_p.attrib.pop(qn('w14:textId'), None)
    anchor._p.addnext(new_p)
    p = Paragraph(new_p, anchor._parent)
    r = p.add_run(text)
    r.bold = bold
    return p


def remove_paragraph(p):
    p._element.getparent().remove(p._element)


def delete_first_col(table, extra_total_twips):
    grid = table._tbl.tblGrid
    cols = grid.findall(qn('w:gridCol'))
    if cols:
        grid.remove(cols[0])
    rows = table.rows
    n = len(rows[0].cells) - 1
    addition = extra_total_twips // n
    for row in rows:
        cells = row._tr.findall(qn('w:tc'))
        row._tr.remove(cells[0])
        for tc in row._tr.findall(qn('w:tc')):
            tcw = tc.find(qn('w:tcPr') + '/' + qn('w:tcW'))
            if tcw is not None and tcw.get(qn('w:type')) == 'dxa':
                tcw.set(qn('w:w'), str(int(tcw.get(qn('w:w'))) + addition))
    for col in grid.findall(qn('w:gridCol')):
        col.set(qn('w:w'), str(int(col.get(qn('w:w'))) + addition))


def add_repeat_and_keep(table):
    for i, row in enumerate(table.rows):
        trPr = row._tr.get_or_add_trPr()
        if trPr.find(qn('w:cantSplit')) is None:
            trPr.append(OxmlElement('w:cantSplit'))
        if i == 0 and trPr.find(qn('w:tblHeader')) is None:
            trPr.append(OxmlElement('w:tblHeader'))


def add_text(p, suffix):
    p.add_run(suffix)

with opc.edit_docx(str(ROOT / 'revision_work' / 'unpacked')) as doc:
    body = doc._body._element

    # Fill only the assignment's placeholder cells, preserving its manual layout.
    assignment = None
    for t in doc.tables:
        table_text = '\n'.join(cell.text for row in t.rows for cell in row.cells)
        if 'Исходные данные к работе' in table_text and 'Содержание РГР' in table_text:
            assignment = t; break
    assert assignment is not None
    set_cell_text(assignment.rows[1].cells[-1], 'Федеральный закон от 27.07.2006 № 149-ФЗ «Об информации, информационных технологиях и о защите информации»;')
    set_cell_text(assignment.rows[2].cells[-1], 'Федеральный закон от 27.07.2006 № 152-ФЗ «О персональных данных»; постановление Правительства РФ от 01.11.2012 № 1119; приказ ФСТЭК России от 18.02.2013 № 21;')
    set_cell_text(assignment.rows[3].cells[-1], 'Единый реестр российского ПО (reestr.digital.gov.ru); официальные ресурсы «Код Безопасности», «ИнфоТеКС», Kaspersky; каталоги DNS, NIX и Ситилинк.')
    chapters = ('1 Назначение и требования к комплексу; 2 Обзор аналогов и обоснование выбора; '
                '3 Подбор аппаратной и программной базы; 4 Интеграция программных и аппаратных средств; '
                '5 Настройка, отладка и проверка комплекса; 6 Эксплуатация и обслуживание; заключение; '
                'список использованных источников; приложения А и Б.')
    # Assignment's three content rows are 7–9 in the rendered view.
    for idx in (7, 8, 9):
        set_cell_text(assignment.rows[idx].cells[-1], chapters if idx == 7 else '')

    all_paragraphs = [Paragraph(el, doc._body) for el in body.xpath('.//w:p')]

    # Numbered headings: no full stop after the number. TOC text is updated too.
    for p in all_paragraphs:
        text = para_text(p)
        new = re.sub(r'^(\d+(?:\.\d+)*)\.\s+', r'\1 ', text)
        if new != text:
            if p._p.xpath('ancestor::w:sdt'):
                for t in p._p.xpath('.//w:t'):
                    t.text = re.sub(r'^(\d+(?:\.\d+)*)\.\s+', r'\1 ', t.text or '')
            else:
                replace_para_text(p, new)

    # Stage labels are unnumbered subheadings, not standalone TOC entries.
    stage_titles = {
        'Этап 1. Аппаратная подготовка': 'Аппаратная подготовка',
        'Этап 2. Базовые ОС и сеть': 'Базовые ОС и сеть',
        'Этап 3. Средства защиты': 'Средства защиты',
    }
    for p in all_paragraphs:
        tx = para_text(p)
        if tx in stage_titles:
            replace_para_text(p, stage_titles[tx])
            p.style = doc.styles['Normal']
            p.paragraph_format.first_line_indent = Pt(0)
            for r in p.runs: r.bold = True
        elif tx.startswith('Этап ') and '. ' in tx and p._p.xpath('ancestor::w:sdt'):
            remove_paragraph(p)

    # Restore the missing functional requirements.
    p = next(p for p in doc.paragraphs if para_text(p).startswith('Целевые показатели:'))
    reqs = [
        'идентифицировать пользователя до загрузки ОС и при входе в домен;',
        'предоставлять доступ к ресурсам по ролям и принципу минимальных полномочий;',
        'запрещать незарегистрированные USB-накопители и фиксировать разрешённые операции;',
        'контролировать целостность критичных объектов и состава аппаратной конфигурации;',
        'обнаруживать вредоносное ПО и централизованно управлять антивирусными политиками;',
        'разделять пользовательский, серверный и административный сегменты сети;',
        'шифровать трафик при взаимодействии с удалённой площадкой;',
        'хранить журналы безопасности не менее 90 суток и обеспечивать их разбор;',
        'выполнять ежедневное резервное копирование и периодическую проверку восстановления;',
        'корректно завершать работу сервера при длительном отключении электропитания.'
    ]
    intro = insert_after(p, 'Комплекс должен выполнять следующие функции:')
    anchor = intro
    for i, req in enumerate(reqs):
        anchor = insert_after(anchor, f'{i + 1}) {req}')

    # Restore the steps of each deployment stage.
    stages = {
        'Аппаратная подготовка': [
            'установить сервер, коммутатор, шлюз и ИБП в шкаф; подключить и промаркировать кабели;',
            'собрать RAID 10, проверить состояние дисков и прошивки, включить уведомления;',
            'установить АПМДЗ «Соболь» согласно руководству на выбранное исполнение;',
            'настроить пароль администратора BIOS/UEFI, запретить неразрешённую загрузку с внешних устройств;',
            'проверить напряжение, вентиляцию, заземление и доступность оборудования только ответственным лицам.'
        ],
        'Базовые ОС и сеть': [
            'установить Windows Server, назначить имя и статический адрес, поднять AD DS и DNS;',
            'создать подразделения каталога для пользователей, компьютеров и администраторов;',
            'настроить VLAN, DHCP, шлюз и запрещающее базовое правило межсетевого экрана;',
            'открыть только документированные службы, проверить доступ из каждого сегмента;',
            'настроить NTP и синхронизировать время всех узлов.'
        ],
        'Средства защиты': [
            'установить сервер управления Secret Net Studio и добавить тестовый ПК;',
            'создать роли, назначить права на каталоги, политику устройств и персональный МЭ;',
            'инициализировать «Соболь», зарегистрировать идентификаторы и список контролируемых объектов;',
            'установить KSC и антивирусный агент, задать расписание обновлений и проверок;',
            'экспортировать политики, сохранить конфигурации шлюза и коммутатора на защищённом носителе.'
        ]
    }
    for title, items in stages.items():
        p = next(p for p in doc.paragraphs if para_text(p) == title)
        anchor = p
        for i, item in enumerate(items):
            anchor = insert_after(anchor, f'{i + 1}) {item}')

    # Explicit references to every numbered table and figure.
    refs = {
        'Рассматриваются внешний нарушитель': ' Основные угрозы и меры противодействия им приведены в таблице 1.',
        'Astra Linux Special Edition обеспечивает': ' Сравнение альтернатив по основным критериям приведено в таблице 2 и на рисунке 1.',
        'Аппаратная база рассчитана': ' Спецификация выбранного оборудования приведена в таблице 3.',
        'Secret Net Studio включён': ' Состав и размещение программного обеспечения приведены в таблице 4.',
        'Смета сформирована': ' Ориентировочная стоимость внедрения приведена в таблице 5, а структура затрат показана на рисунке 2.',
        'Аппаратные и программные компоненты образуют': ' Структурная схема комплекса показана на рисунке 3.',
        'Роли пользователей:': ' Последовательность доступа к защищённым данным показана на рисунке 4.',
        'Общий алгоритм отладки:': ' Типовые неисправности и действия по их устранению приведены в таблице 6.',
        'Критерием приёмки является': ' Программа проверки функциональных требований приведена в таблице 7.',
        'Матрица задаёт минимально необходимые права.': ' Ролевая матрица доступа приведена в таблице А.1.',
        'Форма заполняется после развёртывания': ' Ведомость результатов испытаний приведена в таблице Б.1.'
    }
    for start, suffix in refs.items():
        p = next(p for p in doc.paragraphs if para_text(p).startswith(start))
        add_text(p, suffix)

    # Remove the numbering columns requested by the reviewer.
    for cap in ('Таблица 7 —', 'Таблица Б.1 —'):
        p = next(p for p in doc.paragraphs if para_text(p).startswith(cap))
        tbl = p._p.getnext()
        while tbl is not None and tbl.tag != qn('w:tbl'):
            tbl = tbl.getnext()
        table = next(t for t in doc.tables if t._tbl is tbl)
        delete_first_col(table, 650)

    # Repeat headers and prevent individual rows from breaking across pages.
    for p in doc.paragraphs:
        if re.match(r'^Таблица (?:\d+|[АБ]\.\d+) —', para_text(p)):
            tbl = p._p.getnext()
            if tbl is not None and tbl.tag == qn('w:tbl'):
                table = next(t for t in doc.tables if t._tbl is tbl)
                add_repeat_and_keep(table)

    # Appendix title format follows the supplied course example: two centred lines.
    for letter, title in (('А', 'Матрица доступа'), ('Б', 'Акт испытаний')):
        p = next(p for p in doc.paragraphs if para_text(p) in (f'Приложение {letter} {title}', f'Приложение {letter}. {title}'))
        replace_para_text(p, f'Приложение {letter}\n{title}')
        # A literal line break, not a paragraph break, keeps one TOC heading.
        r = p.runs[0]
        t = r._r.find(qn('w:t'))
        parts = t.text.split('\n')
        r._r.remove(t)
        r._r.append(OxmlElement('w:t')); r._r[-1].text = parts[0]
        r._r.append(OxmlElement('w:br'))
        r._r.append(OxmlElement('w:t')); r._r[-1].text = parts[1]
        # Same two-line form in the TOC cache.
        for tp in all_paragraphs:
            if tp._p is not p._p and para_text(tp) in (f'Приложение {letter} {title}', f'Приложение {letter}. {title}'):
                for t in tp._p.xpath('.//w:t'):
                    if (t.text or '').startswith('Приложение '):
                        t.text = f'Приложение {letter} {title}'

    # Ask Word to refresh fields on opening as a fallback to the cached TOC.
    settings = doc.settings._element
    update = settings.find(qn('w:updateFields'))
    if update is None:
        update = OxmlElement('w:updateFields'); settings.append(update)
    update.set(qn('w:val'), 'true')

print('Revision edits applied.')
