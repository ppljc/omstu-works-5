import { spawn } from 'node:child_process';
import fs from 'node:fs';
import path from 'node:path';

const root = process.cwd();
const outDir = path.join(root, 'shots');
const server = spawn(process.execPath, ['server.js'], { cwd: path.join(root, 'mongoapp'), stdio: 'pipe' });
const edgePath = 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe';
const edge = spawn(edgePath, [
  '--headless=new', '--disable-gpu', '--no-first-run', '--no-default-browser-check',
  '--remote-debugging-port=9334', '--user-data-dir=' + path.join(root, 'edge-profile-2'),
  '--window-size=1600,1000', '--force-device-scale-factor=1', 'about:blank'
], { stdio: 'ignore' });

const sleep = ms => new Promise(r => setTimeout(r, ms));
async function getWsUrl() {
  for (let i = 0; i < 50; i++) {
    try {
      const res = await fetch('http://127.0.0.1:9334/json');
      const pages = await res.json();
      const page = pages.find(p => p.type === 'page');
      if (page) return page.webSocketDebuggerUrl;
    } catch {}
    await sleep(200);
  }
  throw new Error('Edge CDP not ready');
}
let ws, idSeq = 0;
const pending = new Map();
function send(method, params = {}) {
  return new Promise((resolve, reject) => {
    const id = ++idSeq;
    pending.set(id, { resolve, reject });
    ws.send(JSON.stringify({ id, method, params }));
  });
}
async function evaluate(expression) {
  const r = await send('Runtime.evaluate', { expression, awaitPromise: true, returnByValue: true });
  if (r.exceptionDetails) throw new Error(JSON.stringify(r.exceptionDetails));
  return r.result.value;
}
async function waitFor(expr, timeout = 8000) {
  const start = Date.now();
  while (Date.now() - start < timeout) {
    if (await evaluate(expr)) return;
    await sleep(150);
  }
  throw new Error('Timeout waiting: ' + expr);
}
async function shot(name) {
  await sleep(700);
  await evaluate(`document.body.offsetHeight`);
  const r = await send('Page.captureScreenshot', { format: 'png', fromSurface: true });
  fs.writeFileSync(path.join(outDir, name), Buffer.from(r.data, 'base64'));
  console.log('Saved', name);
}
const clickCol = (name) => `(() => { const li = [...document.querySelectorAll('#collection-list li')].find(x => x.querySelector('span') && x.querySelector('span').textContent === '${name}'); li.click(); })()`;

try {
  await sleep(1200);
  ws = new WebSocket(await getWsUrl());
  await new Promise(r => ws.onopen = r);
  ws.onmessage = ev => {
    const msg = JSON.parse(ev.data);
    if (msg.id && pending.has(msg.id)) {
      const p = pending.get(msg.id); pending.delete(msg.id);
      msg.error ? p.reject(new Error(JSON.stringify(msg.error))) : p.resolve(msg.result);
    } else if (msg.method === 'Page.javascriptDialogOpening') {
      send('Page.handleJavaScriptDialog', { accept: true });
    }
  };
  await send('Page.enable');
  await send('Runtime.enable');
  await send('Emulation.setDeviceMetricsOverride', { width: 1600, height: 1000, deviceScaleFactor: 1, mobile: false });
  await send('Page.navigate', { url: 'http://127.0.0.1:3000/' });
  await waitFor(`document.querySelectorAll('#docs-table tbody tr').length > 0`);

  // 1. Default main window (acquisition_stats_by_year)
  await shot('image1.png');

  // 2. Filter on acquisition_stats_by_year
  await evaluate(`(() => {
    document.getElementById('filter-input').value = JSON.stringify({ total_spent: { $gte: 700000 } });
    document.getElementById('apply-filter').click();
  })()`);
  await waitFor(`state.total === 4 && state.filter.includes("total_spent")`);
  await shot('image2.png');
  await evaluate(`document.getElementById('reset-filter').click()`);
  await sleep(500);

  // Switch to lab10_notes and ensure its rows are drawn
  await evaluate(clickCol('lab10_notes'));
  await waitFor(`state.current === 'lab10_notes' && document.getElementById('docs-table').textContent.includes('Учебная монета') && !document.getElementById('docs-table').textContent.includes('coin_title')`);

  // 3. Add modal
  await evaluate(`(() => {
    document.getElementById('add-doc').click();
    document.getElementById('editor-input').value = JSON.stringify({
      title: 'Полтина (пример РГР)',
      year: 1742,
      catalogPrice: 14500,
      features: ['Демонстрация', 'Серебро']
    }, null, 2);
  })()`);
  await shot('image3.png');

  // 4. Save added (toast visible, 5 rows)
  await evaluate(`document.getElementById('save-modal').click()`);
  await waitFor(`document.getElementById('modal').classList.contains('hidden') && document.getElementById('docs-table').textContent.includes('Полтина (пример РГР)')`);
  await shot('image4.png');

  // 5. Edit modal
  await evaluate(`(() => {
    const tr = [...document.querySelectorAll('#docs-table tbody tr')].find(r => r.textContent.includes('Полтина (пример РГР)'));
    [...tr.querySelectorAll('button')].find(b => b.textContent === 'Править').click();
    const ed = document.getElementById('editor-input');
    const obj = JSON.parse(ed.value);
    obj.catalogPrice = 16000;
    obj.features.push('Правка');
    ed.value = JSON.stringify(obj, null, 2);
  })()`);
  await shot('image5.png');

  // 6. Save edited
  await evaluate(`document.getElementById('save-modal').click()`);
  await waitFor(`document.getElementById('modal').classList.contains('hidden') && document.getElementById('docs-table').textContent.includes('16000')`);
  await shot('image6.png');

  // 7. Delete demo document
  await evaluate(`(() => {
    const tr = [...document.querySelectorAll('#docs-table tbody tr')].find(r => r.textContent.includes('Полтина (пример РГР)'));
    [...tr.querySelectorAll('button')].find(b => b.textContent === 'Удалить').click();
  })()`);
  await waitFor(`document.getElementById('toast').textContent === 'Документ удалён' && !document.getElementById('docs-table').textContent.includes('Полтина (пример РГР)')`);
  await shot('image7.png');

  // 8. Aggregation on coins
  await evaluate(clickCol('coins'));
  await waitFor(`state.current === 'coins' && state.total === 11`);
  const pipelineText = ['[', '  { "$unwind": "$features" },', '  { "$group": { "_id": "$features", "coin_count": { "$sum": 1 }, "avg_catalog_price": { "$avg": "$coin_catalog_price" } } },', '  { "$sort": { "coin_count": -1, "_id": 1 } }', ']'].join(String.fromCharCode(10));
  await evaluate(`(() => {
    document.querySelector('.tab[data-tab="agg"]').click();
    document.getElementById('pipeline-input').value = ${JSON.stringify(pipelineText)};
    document.getElementById('run-agg').click();
  })()`);
  await waitFor(`document.getElementById('agg-table').textContent.includes('avg_catalog_price')`);
  await shot('image8.png');
  console.log('ALL DONE');
} catch (e) {
  try { console.log(await evaluate(`JSON.stringify({state, info: document.getElementById("docs-info").textContent, toast: document.getElementById("toast").textContent, inp: document.getElementById("filter-input").value})`)); } catch (e2) { console.log(e2.message); }
  console.error(e);
} finally {
  try { ws && ws.close(); } catch {}
  edge.kill();
  server.kill();
}
