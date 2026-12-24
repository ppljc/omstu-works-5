from copy import deepcopy
from pathlib import Path
import sys

from docx import Document
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT, WD_ROW_HEIGHT_RULE
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Pt

ROOT = Path(r"C:\Users\ppljc\omstu-works-5\Системы управления базами данных\Postgres")
VERIFY = Path(r"C:\Users\ppljc\AppData\Roaming\kimi-desktop\daimon-share\daimon\runtime\kimi-code\home\plugins\managed\kimi-word\skills\kimi-word\scripts\verify")
sys.path.insert(0, str(VERIFY))
from opc import edit_docx

figure_no = 0


def set_first_line(paragraph, points=0):
    paragraph.paragraph_format.first_line_indent = Pt(points)


def add_text(doc, text, style="Normal", align=None, first=None):
    p = doc.add_paragraph(text, style=style)
    if align is not None:
        p.alignment = align
    if first is not None:
        set_first_line(p, first)
    return p


def add_bullet(doc, text, num_pr):
    p = add_text(doc, text, style="List Paragraph")
    p_pr = p._p.get_or_add_pPr()
    if num_pr is not None:
        p_pr.append(deepcopy(num_pr))
    return p


def add_lab(doc, number, title, bullets, num_pr):
    add_text(doc, f"Лабораторная работа № {number}", style="heading 1")
    add_text(doc, f"«{title}»", style="heading 1")
    add_text(doc, "Описание работы: необходимо для созданной базы данных:")
    for bullet in bullets:
        add_bullet(doc, bullet, num_pr)


def add_figure(doc, relative_path, caption, width=447):
    global figure_no
    figure_no += 1
    p = doc.add_paragraph(style="Normal")
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    set_first_line(p)
    p.paragraph_format.keep_with_next = True
    p.add_run().add_picture(str(ROOT / relative_path), width=Pt(width))
    add_text(doc, f"Рисунок {figure_no} – {caption}", align=WD_ALIGN_PARAGRAPH.CENTER, first=0)


def set_cell_borders(cell):
    tc_pr = cell._tc.get_or_add_tcPr()
    borders = OxmlElement("w:tcBorders")
    for edge in ("top", "left", "bottom", "right"):
        element = OxmlElement(f"w:{edge}")
        element.set(qn("w:val"), "single")
        element.set(qn("w:sz"), "8")
        element.set(qn("w:color"), "808080")
        borders.append(element)
    tc_pr.append(borders)


def add_placeholder(doc, caption):
    global figure_no
    figure_no += 1
    table = doc.add_table(rows=1, cols=1)
    table.autofit = False
    table.columns[0].width = Pt(447)
    table.rows[0].height = Pt(220)
    table.rows[0].height_rule = WD_ROW_HEIGHT_RULE.EXACTLY
    cell = table.cell(0, 0)
    cell.width = Pt(447)
    cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
    set_cell_borders(cell)
    p = cell.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    set_first_line(p)
    run = p.add_run("МЕСТО ДЛЯ СКРИНШОТА")
    run.bold = True
    add_text(doc, f"Рисунок {figure_no} – {caption}", align=WD_ALIGN_PARAGRAPH.CENTER, first=0)


with edit_docx(str(ROOT / "work_report" / "unpacked")) as doc:
    # Remove only trailing empty body paragraphs; the title and existing content stay intact.
    for p in list(doc.paragraphs)[::-1]:
        if p.text.strip() or p._p.xpath(".//w:drawing|.//w:pict|.//w:br"):
            break
        p._element.getparent().remove(p._element)

    list_source = next(p for p in doc.paragraphs if p.text.startswith("выделить сущности"))
    num_pr = list_source._p.pPr.numPr if list_source._p.pPr is not None else None

    add_figure(doc, "ЛР1/СУБД.drawio.png", "Исходная ER-диаграмма базы данных «Нумизматическая коллекция»", width=400)
    add_figure(doc, "ЛР1/СУБДv2.drawio.png", "Уточнённая ER-диаграмма со справочниками и связями", width=400)
    add_figure(doc, "ЛР1/СУБДv3.drawio.png", "Итоговая ER-диаграмма базы данных «Нумизматическая коллекция»", width=400)

    add_lab(doc, 2, "Создание новой базы данных в среде PostgreSQL", [
        "создать новую базу данных для учёта нумизматической коллекции;",
        "составить отчёт."
    ], num_pr)
    add_figure(doc, "ЛР2/1.png", "SQL-команда для создания базы данных numismatics")

    add_lab(doc, 3, "Создание и связывание таблиц базы данных в среде PostgreSQL", [
        "создать таблицы, определить поля таблиц и типы полей;",
        "определить связи между таблицами и ограничения целостности;",
        "составить отчёт."
    ], num_pr)
    add_figure(doc, "ЛР3/1.png", "SQL-команды для создания таблиц «Сплавы» и «Монеты»")
    add_figure(doc, "ЛР3/2.png", "SQL-команды для создания таблиц «Монеты в коллекции» и «Коллекционеры»")
    add_figure(doc, "ЛР3/3.png", "Определение ограничений таблиц «Коллекционеры», «Состояния» и «Страны»")
    add_figure(doc, "ЛР3/4.png", "SQL-команды для создания справочных таблиц базы данных")
    add_figure(doc, "ЛР3/5.png", "Схема базы данных «Нумизматическая коллекция»")

    add_lab(doc, 4, "Вставка, удаление и обновление данных", [
        "заполнить согласованными данными таблицы базы данных;",
        "при необходимости исправить введённую информацию;",
        "составить отчёт."
    ], num_pr)
    for caption in [
        "Вставка данных в справочники «Сплавы» и «Страны»",
        "Вывод данных из справочников «Сплавы» и «Страны»",
        "Вставка данных в справочники «Состояния», «Профессии» и «Места работы»",
        "Вывод данных из справочников «Состояния», «Профессии» и «Места работы»",
        "Вставка данных в таблицу «Коллекционеры»",
        "Вывод данных из таблицы «Коллекционеры»",
        "Вставка данных в таблицу «Монеты»",
        "Вывод данных из таблицы «Монеты»",
        "Вставка данных в таблицу «Монеты в коллекции»",
        "Вывод данных из таблицы «Монеты в коллекции»"
    ]:
        add_placeholder(doc, caption)

    add_lab(doc, 5, "Работа с массивами и типами JSON", [
        "добавить таблицу со столбцом, содержащим массив значений;",
        "добавить таблицу со столбцом, содержащим значения в формате JSON;",
        "составить отчёт."
    ], num_pr)
    add_figure(doc, "ЛР5/1.png", "Создание таблицы «Признаки монет» с массивом значений")
    add_figure(doc, "ЛР5/2.png", "Создание таблицы «Метаданные монет» со столбцом JSONB")
    add_figure(doc, "ЛР5/3.png", "Вывод массивов признаков монет")
    add_figure(doc, "ЛР5/4.png", "Вывод метаданных монет в формате JSONB")

    add_lab(doc, 6, "Создание запросов на выборку", [
        "построить запросы на выборку с использованием соединений;",
        "построить запрос, содержащий вложенный запрос;",
        "выполнить группировку и условную агрегацию данных;",
        "составить отчёт."
    ], num_pr)
    add_figure(doc, "ЛР6/1.png", "Запрос для вывода сведений о коллекции Сидорова")
    add_figure(doc, "ЛР6/2.png", "Запрос для подсчёта коллекционеров, владеющих золотыми монетами")
    add_figure(doc, "ЛР6/3.png", "Запрос с EXISTS для поиска владельцев серебряных монет Российской империи")
    add_figure(doc, "ЛР6/4.png", "Запрос для расчёта стоимости золотых монет Александра Петрова")
    add_figure(doc, "ЛР6/5_1.png", "Запрос с условной агрегацией стоимости и количества монет (часть 1)")
    add_figure(doc, "ЛР6/5_2.png", "Запрос с условной агрегацией стоимости и количества монет (часть 2)")

    add_lab(doc, 7, "Представления", [
        "создать простые и материализованные представления и включить их в базу данных;",
        "сформировать запросы к этим представлениям;",
        "составить отчёт."
    ], num_pr)
    figures7 = [
        ("pgAdmin4_WKFFg0zD4E.png", "Создание представления v_coin_details с описанием монет"),
        ("pgAdmin4_1if7kQBEJu.png", "Вывод сведений из представления v_coin_details с сортировкой по году"),
        ("pgAdmin4_pN07txBPEJ.png", "Выбор золотых монет из представления v_coin_details"),
        ("pgAdmin4_aVUZfx4Dca.png", "Создание представления v_collector_collection для описания коллекций"),
        ("pgAdmin4_1CbzgpqMF0.png", "Вывод коллекции Александра Петрова из представления v_collector_collection"),
        ("pgAdmin4_JRH68fEiqu.png", "Вывод сведений о золотых монетах из представления v_collector_collection"),
        ("pgAdmin4_uld3TwtwFq.png", "Создание материализованного представления mv_collector_statistics"),
        ("pgAdmin4_wsYx57Su9b.png", "Вывод статистики коллекционеров по убыванию стоимости покупок"),
        ("pgAdmin4_5qKAJK9AMU.png", "Создание материализованного представления mv_coin_statistics"),
        ("pgAdmin4_x7OOYK0g86.png", "Вывод статистики по серебряным монетам"),
        ("pgAdmin4_0HjzYzABhz.png", "Вывод пяти монет с наибольшим общим количеством экземпляров")
    ]
    for filename, caption in figures7:
        add_figure(doc, f"ЛР7/{filename}", caption)

    add_lab(doc, 8, "Функции и процедуры", [
        "написать хранимые процедуры для добавления, изменения и удаления данных;",
        "создать функцию для получения исторической справки о монете;",
        "составить отчёт."
    ], num_pr)
    figures8 = [
        ("pgAdmin4_ATSL5Kr6O3.png", "Создание процедуры coins_insert для добавления монеты"),
        ("pgAdmin4_vir77eX4zB.png", "Создание процедуры coins_update для изменения сведений о монете"),
        ("pgAdmin4_ouEwvJ48E9.png", "Вызов процедур добавления и изменения данных о монете"),
        ("pgAdmin4_pjlATTIdtn.png", "Создание процедуры coins_delete для удаления монеты"),
        ("pgAdmin4_vkcVHDd5Sr.png", "Создание функции fn_coin_history для получения истории монеты"),
        ("pgAdmin4_ZTbIYQoYeQ.png", "Вызов процедуры удаления и функции получения истории монеты")
    ]
    for filename, caption in figures8:
        add_figure(doc, f"ЛР8/{filename}", caption)

    add_lab(doc, 9, "Транзакции", [
        "создать транзакцию с точкой сохранения в режиме явных транзакций;",
        "произвести откат к точке сохранения и фиксацию изменений;",
        "составить отчёт."
    ], num_pr)
    add_figure(doc, "ЛР9/pgAdmin4_jIVtMqtHtB.png", "Транзакция с точкой сохранения, откатом и фиксацией изменений")

    add_lab(doc, 10, "Курсоры", [
        "решить задачи выборки и переноса данных с использованием курсоров;",
        "включить курсоры в хранимые процедуры;",
        "составить отчёт."
    ], num_pr)
    add_figure(doc, "ЛР10/pgAdmin4_fPn1Hz6Y3W.png", "Создание таблицы collections_2024 и процедуры coins_select с курсором")
    add_figure(doc, "ЛР10/pgAdmin4_ieOZvJwNIk.png", "Создание процедуры collections_to_2024 с курсором")
    add_figure(doc, "ЛР10/pgAdmin4_FDu1U6EmVI.png", "Вызов процедур с курсорами и вывод записей за 2024 год")

    add_lab(doc, 11, "Триггеры", [
        "написать два триггера, срабатывающих при модификации данных;",
        "автоматизировать заполнение полей коллекции и журналирование изменения цены монеты;",
        "составить отчёт."
    ], num_pr)
    figures11 = [
        ("pgAdmin4_gdJjsXWMdz.png", "Создание триггерной функции для заполнения полей записи коллекции"),
        ("pgAdmin4_cUTTrSqqHH.png", "Проверка автоматического заполнения цены и даты при добавлении записи"),
        ("pgAdmin4_cySfvnKzoa.png", "Создание триггерной функции для журналирования изменения каталожной цены"),
        ("pgAdmin4_mTvgCn5LeI.png", "Проверка сохранения истории цены монеты в метаданных JSONB")
    ]
    for filename, caption in figures11:
        add_figure(doc, f"ЛР11/{filename}", caption)

    doc.add_page_break()
    add_text(doc, "Заключение", style="heading 1")
    add_text(doc, "В результате выполнения лабораторных работ были рассмотрены основные возможности СУБД PostgreSQL, изучены синтаксис SQL и язык PL/pgSQL. Спроектирована и создана реляционная база данных для учёта нумизматической коллекции, наполненная согласованными данными. Реализованы запросы на выборку, простые и материализованные представления, функции, хранимые процедуры, транзакции, курсоры и триггеры. Работа выполнялась в pgAdmin 4, который предоставляет средства администрирования, просмотра объектов базы данных, выполнения SQL-запросов и анализа их результатов.")

    doc.add_page_break()
    add_text(doc, "Список использованных источников", style="heading 1")
    references = [
        "1. Домбровская, Г. Оптимизация запросов в PostgreSQL: полное руководство по созданию эффективных запросов / Г. Домбровская, Б. Новиков, А. Бейликова. – Москва: ДМК Пресс, 2022. – 277 с.",
        "2. Кригель, А. SQL. Библия пользователя / А. Кригель, Б. Трухнов. – 2-е изд. – Москва: Вильямс, 2010. – 744 с.",
        "3. Лузанов, П. В. Postgres. Первое знакомство / П. В. Лузанов, Е. В. Рогов, И. В. Лёвшин. – 6-е изд. – Москва: Постгрес Профессиональный, 2020. – 178 с.",
        "4. Моргунов, Е. П. PostgreSQL. Основы языка SQL: учеб. пособие / Е. П. Моргунов. – Санкт-Петербург: БХВ-Петербург, 2018. – 335 с.",
        "5. Новиков, Б. А. Основы технологий баз данных: учеб. пособие / Б. А. Новиков, Е. А. Горшкова, Н. Г. Графеева. – 2-е изд. – Москва: ДМК Пресс, 2020. – 582 с.",
        "6. Рогов, Е. В. PostgreSQL 15 изнутри / Е. В. Рогов. – Москва: ДМК Пресс, 2023. – 662 с.",
        "7. PostgreSQL Server Programming / U. Dar, H. Krosing, J. Mlodgenski, K. Roybal. – 2nd Edition Extend. – Birmingham: Packt Publishing, 2015. – 508 p.",
        "8. PostgreSQL. Documentation. – URL: https://www.postgresql.org/docs/ (дата обращения: 30.03.2023).",
        "9. PostgresPro. Документация к PostgreSQL 15.2. – URL: https://postgrespro.ru/docs/postgresql/15/ (дата обращения: 13.09.2023).",
        "10. pgAdmin 4. Documentation. The pgAdmin Development Team. – URL: https://www.pgadmin.org/docs/pgadmin4/latest/index.html (дата обращения: 13.09.2023)."
    ]
    for reference in references:
        add_text(doc, reference, first=0)

print(f"Figures: {figure_no}")
