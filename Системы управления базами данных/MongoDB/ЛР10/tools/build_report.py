import copy, shutil, sys
from pathlib import Path
import lxml.etree as ET

ROOT = Path.cwd()
UNP = ROOT / 'work_docx' / 'unpacked'
SKILL_V = r'C:\Users\ppljc\AppData\Roaming\kimi-desktop\daimon-share\daimon\runtime\kimi-code\home\plugins\managed\kimi-word\skills\kimi-word\scripts\verify'
sys.path.insert(0, SKILL_V)
from ooxml_order import insert_ord

W = 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'
R = 'http://schemas.openxmlformats.org/officeDocument/2006/relationships'
A = 'http://schemas.openxmlformats.org/drawingml/2006/main'
WP = 'http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing'
W14 = 'http://schemas.microsoft.com/office/word/2010/wordml'
XML = 'http://www.w3.org/XML/1998/namespace'
ns = {'w': W, 'r': R, 'a': A, 'wp': WP}
q = lambda uri, tag: f'{{{uri}}}{tag}'

doc_path = UNP / 'word' / 'document.xml'
tree = ET.parse(str(doc_path))
body = tree.getroot().find('w:body', ns)
orig = list(body)

head_intro = orig[37]
head_1 = orig[41]
head_2 = orig[43]
head_3 = orig[53]
head_4 = orig[58]
head_5 = orig[64]
head_conc = orig[87]
head_src = orig[90]
tpl_body = orig[38]
tpl_code = orig[57]
tpl_cap = orig[68]
tpl_imgs = [orig[i] for i in (67, 70, 72, 76, 78, 80, 83)]
sectPr = orig[-1]
assert ET.QName(sectPr).localname == 'sectPr'

para_counter = [0x21000000]
def clean_clone_p(el):
    p = copy.deepcopy(el)
    p.attrib.pop(q(W14, 'paraId'), None)
    p.attrib.pop(q(W14, 'textId'), None)
    para_counter[0] += 1
    p.set(q(W14, 'paraId'), f'{para_counter[0]:08X}')
    for x in p.findall('.//w:lastRenderedPageBreak', ns):
        x.getparent().remove(x)
    return p

def first_rpr(tpl):
    r = tpl.find('w:r', ns)
    rpr = r.find('w:rPr', ns) if r is not None else None
    return copy.deepcopy(rpr) if rpr is not None else None

def make_text(text, tpl=tpl_body):
    p = clean_clone_p(tpl)
    for ch in list(p):
        if ET.QName(ch).localname != 'pPr':
            p.remove(ch)
    r = ET.SubElement(p, q(W, 'r'))
    rpr = first_rpr(tpl)
    if rpr is not None:
        r.append(rpr)
    t = ET.SubElement(r, q(W, 't'))
    if text != text.strip() or '  ' in text:
        t.set(q(XML, 'space'), 'preserve')
    t.text = text
    return p

def make_code(code, tpl=tpl_code):
    p = clean_clone_p(tpl)
    for ch in list(p):
        if ET.QName(ch).localname != 'pPr':
            p.remove(ch)
    rpr = first_rpr(tpl)
    lines = code.split('\n')
    for i, line in enumerate(lines):
        r = ET.SubElement(p, q(W, 'r'))
        if rpr is not None:
            r.append(copy.deepcopy(rpr))
        if i > 0:
            ET.SubElement(r, q(W, 'br'))
        if line:
            t = ET.SubElement(r, q(W, 't'))
            t.set(q(XML, 'space'), 'preserve')
            t.text = line
    return p

CX = 5940000
CY = int(CX * 1000 / 1600)

def make_img(orig_tpl, rid=None, new_id=None):
    p = clean_clone_p(orig_tpl)
    old_ppr = p.find('w:pPr', ns)
    if old_ppr is not None:
        p.remove(old_ppr)
    p.insert(0, copy.deepcopy(tpl_imgs[0].find('w:pPr', ns)))
    blip = p.find('.//a:blip', ns)
    if rid:
        blip.set(q(R, 'embed'), rid)
    ext = p.find('.//wp:extent', ns)
    ext.set('cx', str(CX)); ext.set('cy', str(CY))
    aext = p.find('.//a:xfrm/a:ext', ns)
    aext.set('cx', str(CX)); aext.set('cy', str(CY))
    docPr = p.find('.//wp:docPr', ns)
    if new_id is not None:
        docPr.set('id', str(new_id))
        docPr.set('name', 'Рисунок 8')
    return p

def use_heading(h):
    c = copy.deepcopy(h)
    for x in c.findall('.//w:lastRenderedPageBreak', ns):
        x.getparent().remove(x)
    return c

B = make_text
items = []
items += [
    use_heading(head_intro),
    B('Целью расчётно-графической работы является разработка приложения на платформе Node.js для интеграции с документной системой управления базами данных MongoDB и проверки операций над базой данных numismatics предметной области «Нумизматика».'),
    B('Задачи: изучить официальный драйвер MongoDB для Node.js; реализовать консольные сценарии подключения, CRUD-операций, обхода курсора и агрегации; разработать HTTP-сервер и веб-интерфейс для просмотра, фильтрации, добавления, изменения и удаления документов; проверить работу приложения на реальной базе данных.'),
    B('Объект разработки – база данных numismatics с коллекциями countries (22 документа), alloys (13), coins (11), collections (36), collectors (5), conditions (7), professions (20), workplaces (15), вспомогательной коллекцией lab10_notes для проверки CRUD-операций и набором агрегированных показателей acquisition_stats_by_year (7 записей).'),
]
items += [
    use_heading(head_1),
    B('Цель работы: научиться подключать и использовать MongoDB в приложении Node.js, выполнять основные CRUD-операции и работать с данными в NoSQL-формате.'),
    B('Дополнительно рассматриваются два способа взаимодействия с базой данных: автономные консольные скрипты, запускаемые командами npm run connect, create, read, update, delete, cursor и aggregate, и веб-приложение «Numismatics — MongoDB Explorer», запускаемое командой npm start.'),
]
items += [
    use_heading(head_2),
    B('Приложение состоит из набора консольных скриптов (connect.js, create.js, read.js, update.js, delete.js, cursor.js, aggregate.js) и веб-приложения. Веб-сервер реализован в файле server.js, а клиентские файлы index.html, styles.css и app.js размещены в каталоге public. Во всех модулях используется пакет mongodb версии ^6.20.0; строка подключения по умолчанию – mongodb://127.0.0.1:27017/numismatics, она может быть задана переменной окружения MONGODB_URI.'),
    B('Веб-часть построена по схеме «клиент – сервер». Браузер загружает страницу, таблицу стилей и сценарий с сервера Node.js, после чего обращается к API и получает данные в формате Extended JSON. Сервер работает с MongoDB через единый экземпляр MongoClient.'),
    B('Маршруты сервера:'),
    B('• GET /api/collections – список коллекций с количеством документов в каждой;'),
    B('• GET /api/documents – документы коллекции с учётом фильтра filter, параметров limit (не более 200) и skip, а также общее число найденных документов total;'),
    B('• POST /api/documents – добавление документа методом insertOne;'),
    B('• PUT /api/documents – полная замена документа по идентификатору методом replaceOne;'),
    B('• DELETE /api/documents – удаление документа по идентификатору методом deleteOne;'),
    B('• POST /api/aggregate – выполнение конвейера агрегации с ограничением выдачи до 200 записей.'),
    B('Статические файлы отдаются функцией serveStatic из каталога public. Перед чтением файла проверяется, что его абсолютный путь начинается с пути PUBLIC_DIR, что исключает доступ к файлам за пределами каталога клиента. При ошибке сервер возвращает JSON-ответ с кодом 500 и полем error.'),
]

srv_code = '''async function handleApi(req, res, url) {
  const parts = url.pathname.split("/").filter(Boolean);
  const resource = parts[1];

  if (req.method === "GET" && resource === "collections") {
    const list = await db.listCollections({}, { nameOnly: true }).toArray();
    const result = await Promise.all(
      list.map(async ({ name }) => ({
        name,
        count: await db.collection(name).countDocuments(),
      }))
    );
    result.sort((a, b) => a.name.localeCompare(b.name, "ru"));
    return replyJson(res, 200, result);
  }
  // Проверка параметра collection и разбор тела опущены
  if (req.method === "GET" && resource === "documents") {
    const filterText = url.searchParams.get("filter") || "{}";
    const limit = Math.min(
      Number(url.searchParams.get("limit")) || 50, MAX_LIMIT);
    const skip = Math.max(Number(url.searchParams.get("skip")) || 0, 0);
    const filter = EJSON.parse(filterText);
    const [items, total] = await Promise.all([
      col.find(filter).skip(skip).limit(limit).toArray(),
      col.countDocuments(filter),
    ]);
    return replyJson(res, 200, { items, total, limit, skip });
  }
  if (req.method === "PUT" && resource === "documents") {
    const result = await col.replaceOne(
      { _id: body.id }, cleanDoc(body.doc));
    return replyJson(res, 200, result);
  }
  if (req.method === "DELETE" && resource === "documents") {
    const result = await col.deleteOne({ _id: body.id });
    return replyJson(res, 200, result);
  }
}'''
items += [
    use_heading(head_3),
    B('Сервер создаётся функцией http.createServer модуля node:http и принимает подключения на адресе 127.0.0.1 (порт 3000, настраивается переменными окружения HOST и PORT). Подключение MongoClient открывается один раз в функции main() до старта HTTP-сервера и закрывается при получении сигнала SIGINT.'),
    B('Тело запроса читается с ограничением в 2 000 000 символов и разбирается через EJSON.parse, а ответ формируется через EJSON.stringify. Благодаря этому идентификаторы ObjectId и даты передаются в Extended JSON. Функция cleanDoc проверяет, что обновляемый документ является объектом, и удаляет поле _id, чтобы его значение не пыталось измениться при замене.'),
    B('Фрагмент функции handleApi файла server.js:'),
    make_code(srv_code),
    B('Консольные скрипты самостоятельно создают MongoClient, выполняют операцию и закрывают соединение в блоке finally. В create.js применяются insertOne и insertMany, в read.js – find и findOne, в update.js – updateOne и findOneAndUpdate с оператором $set, в delete.js – deleteOne и findOneAndDelete. Скрипт cursor.js выводит первые пять монет методами cursor.hasNext() и cursor.next() с проекцией, сортировкой по году и limit(5). Скрипт aggregate.js строит конвейер из стадий $unwind, $group и $sort по массиву features коллекции coins. Скрипты добавления, чтения, обновления и удаления работают с учебной коллекцией lab10_notes, не затрагивая основные коллекции предметной области.'),
]

cli_code1 = '''async function api(url, method = "GET", body) {
  const res = await fetch(url, {
    method,
    headers: body !== undefined
      ? { "Content-Type": "application/json" } : {},
    body: body !== undefined
      ? JSON.stringify(body) : undefined,
  });
  const text = await res.text();
  const data = JSON.parse(text);
  if (!res.ok) throw new Error(data.error || `HTTP ${res.status}`);
  return data;
}

function formatValue(val) {
  if (val === undefined) return "";
  if (val === null) return "null";
  if (typeof val === "object") {
    if ("$oid" in val) return val.$oid;
    if ("$date" in val)
      return new Date(val.$date).toLocaleString("ru-RU");
    return JSON.stringify(val);
  }
  return String(val);
}'''
cli_code2 = '''const saveDoc = runSafe(async () => {
  if (!state.current) throw new Error("Выберите коллекцию");
  const doc = JSON.parse($("editor-input").value);
  if (state.editing) {
    await api("/api/documents", "PUT",
      { collection: state.current, id: state.editing._id, doc });
    notify("Документ обновлён");
  } else {
    await api("/api/documents", "POST",
      { collection: state.current, doc });
    notify("Документ добавлен");
  }
  closeEditor();
  await loadCollections();
  await refreshDocs();
});

const PRESETS = {
  count: [{ $count: "total" }],
  group: [{ $group: { _id: "$country", total: { $sum: 1 } } },
          { $sort: { total: -1 } }],
  sample: [{ $sample: { size: 5 } }],
};'''
items += [
    use_heading(head_4),
    B('Страница public/index.html содержит боковую панель со списком коллекций и счётчиками документов, вкладки «Документы» и «Агрегация», поле фильтра Extended JSON, таблицу с пагинацией (по 25 записей на страницу, константа PAGE_SIZE) и модальное окно редактора JSON. Оформление выполнено в тёмной теме с золотым цветом акцента (файл public/styles.css).'),
    B('Клиентский сценарий написан на JavaScript без внешних библиотек. Обмен данными выполняет функция api(), а функция formatValue() преобразует ObjectId из поля $oid и даты из поля $date в читаемую строку. Таблица формируется функцией renderTable(): столбцы определяются по объединению ключей выведенных документов, а значения ячеек записываются через textContent, поэтому содержимое базы не интерпретируется браузером как HTML.'),
    B('Функции api и formatValue файла public/app.js:'),
    make_code(cli_code1),
    B('Сохранение нового или изменённого документа выполняет обработчик saveDoc: в зависимости от флага state.editing отправляется метод POST или PUT, после чего обновляются список коллекций и таблица. Для вкладки агрегации предусмотрены кнопки-шаблоны PRESETS («Количество», «Группировка по полю», «5 случайных»). Ошибки всех асинхронных обработчиков перехватываются обёрткой runSafe и показываются пользователю через функцию notify в элементе toast.'),
    B('Обработчик сохранения и шаблоны конвейеров PRESETS:'),
    make_code(cli_code2),
]

res_blocks = [
    ('lead', 'Зависимости устанавливаются командой npm install, веб-сервер запускается командой npm start (node server.js). Интерфейс открывается по адресу http://127.0.0.1:3000; сервер MongoDB должен быть запущен. Все консольные команды из package.json были выполнены: connect.js подтвердил подключение к базе numismatics и вывел список из 10 коллекций, а aggregate.js вернул, например, по признаку «Редкая» значения coin_count = 3 и avg_catalog_price = 79700.'),
    ('lead', 'На рисунке 1 показано главное окно приложения сразу после запуска. По умолчанию выбирается первая по алфавиту коллекция acquisition_stats_by_year, в левой панели отображаются все коллекции и количество документов.'),
    ('img', 0, 'Рисунок 1 – Главное окно веб-приложения с коллекцией acquisition_stats_by_year'),
    ('lead', 'Фильтр задаётся в формате Extended JSON. На рисунке 2 приведён результат применения условия {"total_spent": {"$gte": 700000}}: выбраны 4 записи, в которых сумма расходов составляет не менее 700 000.'),
    ('img', 1, 'Рисунок 2 – Результат фильтрации по полю total_spent'),
    ('lead', 'Для проверки изменения данных использована учебная коллекция lab10_notes. Новый документ вводится в модальном окне в формате JSON (рисунок 3). После нажатия кнопки «Сохранить» документ появляется в таблице, а счётчик коллекции увеличивается до 5 (рисунок 4).'),
    ('img', 2, 'Рисунок 3 – Ввод нового документа в модальном окне редактора'),
    ('img', 3, 'Рисунок 4 – Результат добавления документа в коллекцию lab10_notes'),
    ('lead', 'При изменении выбранный документ загружается в редактор без поля _id. На рисунке 5 значение catalogPrice изменено с 14500 на 16000 и в массив features добавлен элемент «Правка». Рисунок 6 показывает обновлённую строку таблицы и уведомление «Документ обновлён».'),
    ('img', 4, 'Рисунок 5 – Редактирование ранее добавленного документа'),
    ('img', 5, 'Рисунок 6 – Результат сохранения изменений документа'),
    ('lead', 'Удаление выполняется кнопкой «Удалить» с подтверждением в диалоговом окне браузера. На рисунке 7 демонстрационный документ удалён: коллекция снова содержит 4 записи, а в правом верхнем углу выведено уведомление «Документ удалён».'),
    ('img', 6, 'Рисунок 7 – Результат удаления тестового документа'),
    ('lead', 'На вкладке «Агрегация» для коллекции coins выполнен тот же конвейер, что и в скрипте aggregate.js: $unwind раскрывает массив признаков features, $group вычисляет количество монет и среднюю каталожную цену по каждому признаку, а $sort сортирует результат (рисунок 8).'),
    ('img', 7, 'Рисунок 8 – Результат выполнения конвейера агрегации по коллекции coins'),
    ('lead', 'Проверены вывод списка коллекций, фильтрация с оператором $gte, добавление, изменение и удаление документов и выполнение конвейера агрегации. Демонстрационный документ после проверки удалён, данные основных коллекций не изменялись.'),
]
items.append(use_heading(head_5))
for entry in res_blocks:
    if entry[0] == 'lead':
        items.append(B(entry[1]))
    else:
        idx, caption = entry[1], entry[2]
        if idx < 7:
            ip = make_img(tpl_imgs[idx])
        else:
            ip = make_img(tpl_imgs[6], rid='rId22', new_id=250000001)
        items.append(ip)
        items.append(make_text(caption, tpl_cap))

src1, src2, src3 = orig[91], orig[92], orig[93]
items += [
    use_heading(head_conc),
    B('В результате расчётно-графической работы разработано и проверено приложение на Node.js для работы с базой данных numismatics, включающее набор консольных сценариев и веб-интерфейс «Numismatics — MongoDB Explorer».'),
    B('Изучены подключение к MongoDB и повторное использование соединения MongoClient, передача типов ObjectId и Date в формате Extended JSON, выполнение операций CRUD (insertOne, insertMany, find, findOne, updateOne, findOneAndUpdate, replaceOne, deleteOne, findOneAndDelete), постраничная выборка методами skip и limit, последовательный обход курсора и выполнение конвейеров агрегации.'),
    use_heading(head_src),
]
for s in (src1, src2, src3):
    c = copy.deepcopy(s)
    for t in c.findall('.//w:t', ns):
        if t.text and '21.12.2026' in t.text:
            t.text = t.text.replace('21.12.2026', '24.12.2026')
    items.append(c)

for el in orig[37:-1]:
    body.remove(el)
for el in items:
    body.insert(len(body) - 1, el)
tree.write(str(doc_path), encoding='UTF-8', xml_declaration=True, standalone=True)

rels_path = UNP / 'word' / '_rels' / 'document.xml.rels'
rels_tree = ET.parse(str(rels_path))
rels_root = rels_tree.getroot()
RNS = 'http://schemas.openxmlformats.org/package/2006/relationships'
if not any(r.get('Id') == 'rId22' for r in rels_root):
    rel = ET.SubElement(rels_root, f'{{{RNS}}}Relationship')
    rel.set('Id', 'rId22')
    rel.set('Type', 'http://schemas.openxmlformats.org/officeDocument/2006/relationships/image')
    rel.set('Target', 'media/image8.png')
rels_tree.write(str(rels_path), encoding='UTF-8', xml_declaration=True, standalone=True)

for i in range(1, 9):
    shutil.copyfile(ROOT / 'shots' / f'image{i}.png', UNP / 'word' / 'media' / f'image{i}.png')

settings_path = UNP / 'word' / 'settings.xml'
st_tree = ET.parse(str(settings_path))
st_root = st_tree.getroot()
if st_root.find('w:updateFields', ns) is None:
    uf = ET.Element(q(W, 'updateFields'))
    uf.set(q(W, 'val'), 'true')
    insert_ord(st_root, uf)
st_tree.write(str(settings_path), encoding='UTF-8', xml_declaration=True, standalone=True)
print('Report XML updated OK')
