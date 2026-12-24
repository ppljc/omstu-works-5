const PAGE_SIZE = 25;

const state = {
  collections: [],
  current: null,
  filter: "{}",
  skip: 0,
  total: 0,
  editing: null,
  tab: "docs",
};

const $ = (id) => document.getElementById(id);

async function api(url, method = "GET", body) {
  const res = await fetch(url, {
    method,
    headers: body !== undefined ? { "Content-Type": "application/json" } : {},
    body: body !== undefined ? JSON.stringify(body) : undefined,
  });
  const text = await res.text();
  let data;
  try {
    data = JSON.parse(text);
  } catch {
    throw new Error("Сервер вернул не-JSON ответ");
  }
  if (!res.ok) throw new Error(data.error || `HTTP ${res.status}`);
  return data;
}

// Отображение значения: ObjectId и даты приходят в Extended JSON ($oid, $date)
function formatValue(val) {
  if (val === undefined) return "";
  if (val === null) return "null";
  if (typeof val === "object") {
    if ("$oid" in val) return val.$oid;
    if ("$date" in val) return new Date(val.$date).toLocaleString("ru-RU");
    return JSON.stringify(val);
  }
  return String(val);
}

let toastTimer;
function notify(message, isError = false) {
  const el = $("toast");
  el.textContent = message;
  el.className = "toast" + (isError ? " error" : "");
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => el.classList.add("hidden"), 4500);
}

function runSafe(fn) {
  return (...args) => Promise.resolve(fn(...args)).catch((e) => notify(e.message, true));
}

async function loadCollections(keepSelection = true) {
  const list = await api("/api/collections");
  state.collections = list;
  renderCollectionList();
  if (!keepSelection || !state.current) {
    if (list.length && !state.current) selectCollection(list[0].name);
  } else {
    $("current-subtitle").textContent = `Документов в коллекции: ${(list.find(c => c.name === state.current) || {}).count ?? "?"}`;
  }
}

function renderCollectionList() {
  const ul = $("collection-list");
  ul.replaceChildren();
  for (const col of state.collections) {
    const li = document.createElement("li");
    if (col.name === state.current) li.classList.add("active");
    const name = document.createElement("span");
    name.textContent = col.name;
    const badge = document.createElement("span");
    badge.className = "badge";
    badge.textContent = col.count;
    li.append(name, badge);
    li.onclick = () => runSafe(() => selectCollection(col.name))();
    ul.append(li);
  }
}

async function selectCollection(name) {
  state.current = name;
  state.skip = 0;
  state.filter = "{}";
  $("filter-input").value = "{}";
  $("current-title").textContent = name;
  renderCollectionList();
  await refreshDocs();
}

function renderTable(tableEl, docs, withActions) {
  tableEl.replaceChildren();
  if (!docs.length) {
    const tr = document.createElement("tr");
    const td = document.createElement("td");
    td.textContent = "Ничего не найдено";
    td.className = "muted";
    tr.append(td);
    tableEl.append(tr);
    return;
  }
  const keys = [...new Set(docs.flatMap((d) => Object.keys(d)))];
  const thead = document.createElement("thead");
  const headRow = document.createElement("tr");
  keys.forEach((k) => {
    const th = document.createElement("th");
    th.textContent = k;
    headRow.append(th);
  });
  if (withActions) {
    const th = document.createElement("th");
    th.textContent = "Действия";
    headRow.append(th);
  }
  thead.append(headRow);
  tableEl.append(thead);

  const tbody = document.createElement("tbody");
  for (const doc of docs) {
    const tr = document.createElement("tr");
    keys.forEach((k) => {
      const td = document.createElement("td");
      td.textContent = formatValue(doc[k]);
      td.title = td.textContent;
      tr.append(td);
    });
    if (withActions) {
      const td = document.createElement("td");
      const wrap = document.createElement("div");
      wrap.className = "row-actions";
      const editBtn = document.createElement("button");
      editBtn.className = "btn";
      editBtn.style.padding = "5px 10px";
      editBtn.style.fontSize = "12px";
      editBtn.textContent = "Править";
      editBtn.onclick = () => openEditor(doc);
      const delBtn = document.createElement("button");
      delBtn.className = "btn btn-danger";
      delBtn.textContent = "Удалить";
      delBtn.onclick = runSafe(() => deleteDoc(doc));
      wrap.append(editBtn, delBtn);
      td.append(wrap);
      tr.append(td);
    }
    tbody.append(tr);
  }
  tableEl.append(tbody);
}

async function refreshDocs() {
  if (!state.current) return;
  const params = new URLSearchParams({
    collection: state.current,
    filter: state.filter,
    limit: String(PAGE_SIZE),
    skip: String(state.skip),
  });
  const data = await api(`/api/documents?${params}`);
  state.total = data.total;
  renderTable($("docs-table"), data.items, true);
  const page = Math.floor(state.skip / PAGE_SIZE) + 1;
  $("page-num").textContent = `Стр. ${page}`;
  $("docs-info").textContent = `Показано ${data.items.length} из ${data.total}`;
  $("prev-page").disabled = state.skip === 0;
  $("next-page").disabled = state.skip + PAGE_SIZE >= state.total;
  $("current-subtitle").textContent = `Документов в коллекции: ${data.total}`;
}

function openEditor(doc) {
  state.editing = doc;
  $("modal-title").textContent = doc ? "Редактирование документа" : "Новый документ";
  const clone = doc ? JSON.parse(JSON.stringify(doc)) : { title: "Новая монета" };
  if (doc) delete clone._id;
  $("editor-input").value = JSON.stringify(clone, null, 2);
  $("modal").classList.remove("hidden");
}

function closeEditor() {
  $("modal").classList.add("hidden");
  state.editing = null;
}

const saveDoc = runSafe(async () => {
  if (!state.current) throw new Error("Выберите коллекцию");
  let doc;
  try {
    doc = JSON.parse($("editor-input").value);
  } catch {
    throw new Error("Ошибка в JSON документа");
  }
  if (state.editing) {
    await api("/api/documents", "PUT", { collection: state.current, id: state.editing._id, doc });
    notify("Документ обновлён");
  } else {
    await api("/api/documents", "POST", { collection: state.current, doc });
    notify("Документ добавлен");
  }
  closeEditor();
  await loadCollections();
  await refreshDocs();
});

const deleteDoc = runSafe(async (doc) => {
  if (!confirm(`Удалить документ ${formatValue(doc._id)}?`)) return;
  await api("/api/documents", "DELETE", { collection: state.current, id: doc._id });
  notify("Документ удалён");
  await loadCollections();
  await refreshDocs();
});

const PRESETS = {
  count: [{ $count: "total" }],
  group: [
    { $group: { _id: "$country", total: { $sum: 1 } } },
    { $sort: { total: -1 } },
  ],
  sample: [{ $sample: { size: 5 } }],
};

function bindEvents() {
  $("reload-cols").onclick = runSafe(() => loadCollections());
  $("apply-filter").onclick = runSafe(async () => {
    JSON.parse($("filter-input").value || "{}");
    state.filter = $("filter-input").value || "{}";
    state.skip = 0;
    await refreshDocs();
  });
  $("reset-filter").onclick = runSafe(async () => {
    $("filter-input").value = "{}";
    state.filter = "{}";
    state.skip = 0;
    await refreshDocs();
  });
  $("prev-page").onclick = runSafe(async () => {
    state.skip = Math.max(0, state.skip - PAGE_SIZE);
    await refreshDocs();
  });
  $("next-page").onclick = runSafe(async () => {
    state.skip += PAGE_SIZE;
    await refreshDocs();
  });
  $("add-doc").onclick = () => {
    if (!state.current) return notify("Сначала выберите коллекцию", true);
    openEditor(null);
  };
  $("close-modal").onclick = closeEditor;
  $("cancel-modal").onclick = closeEditor;
  $("save-modal").onclick = saveDoc;

  document.querySelectorAll(".tab").forEach((btn) => {
    btn.onclick = () => {
      state.tab = btn.dataset.tab;
      document.querySelectorAll(".tab").forEach((b) => b.classList.toggle("active", b === btn));
      $("panel-docs").classList.toggle("hidden", state.tab !== "docs");
      $("panel-agg").classList.toggle("hidden", state.tab !== "agg");
    };
  });

  document.querySelectorAll(".chip").forEach((chip) => {
    chip.onclick = () => {
      $("pipeline-input").value = JSON.stringify(PRESETS[chip.dataset.preset], null, 2);
    };
  });

  $("run-agg").onclick = runSafe(async () => {
    if (!state.current) throw new Error("Выберите коллекцию");
    let pipeline;
    try {
      pipeline = JSON.parse($("pipeline-input").value);
    } catch {
      throw new Error("Ошибка в JSON конвейера");
    }
    const items = await api("/api/aggregate", "POST", { collection: state.current, pipeline });
    renderTable($("agg-table"), items, false);
  });
}

bindEvents();
runSafe(() => loadCollections())();
