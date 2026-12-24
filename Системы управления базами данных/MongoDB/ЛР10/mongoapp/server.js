const http = require("node:http");
const fs = require("node:fs/promises");
const path = require("node:path");
const { MongoClient, BSON: { EJSON } } = require("mongodb");

const PORT = Number(process.env.PORT) || 3000;
const HOST = process.env.HOST || "127.0.0.1";
const DB_NAME = process.env.MONGODB_DB || "numismatics";
const URI = process.env.MONGODB_URI || "mongodb://127.0.0.1:27017";
const PUBLIC_DIR = path.join(__dirname, "public");
const MAX_LIMIT = 200;

const MIME = {
  ".html": "text/html; charset=utf-8",
  ".css": "text/css; charset=utf-8",
  ".js": "text/javascript; charset=utf-8",
};

let client;
let db;

async function parseJsonBody(req) {
  let raw = "";
  for await (const chunk of req) {
    raw += chunk;
    if (raw.length > 2_000_000) throw new Error("Тело запроса слишком большое");
  }
  return raw ? EJSON.parse(raw) : {};
}

function replyJson(res, status, payload) {
  res.writeHead(status, { "Content-Type": "application/json; charset=utf-8" });
  res.end(EJSON.stringify(payload));
}

function cleanDoc(doc) {
  if (!doc || typeof doc !== "object" || Array.isArray(doc)) {
    throw new Error("Документ должен быть объектом JSON");
  }
  const copy = { ...doc };
  delete copy._id;
  return copy;
}

async function handleApi(req, res, url) {
  const parts = url.pathname.split("/").filter(Boolean); // ["api", ...]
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

  let body = {};
  if (req.method !== "GET") body = await parseJsonBody(req);
  const name = url.searchParams.get("collection") || body.collection;
  if (!name || typeof name !== "string") {
    return replyJson(res, 400, { error: "Не указана коллекция (collection)" });
  }
  const col = db.collection(name);

  if (req.method === "GET" && resource === "documents") {
    const filterText = url.searchParams.get("filter") || "{}";
    const limit = Math.min(Number(url.searchParams.get("limit")) || 50, MAX_LIMIT);
    const skip = Math.max(Number(url.searchParams.get("skip")) || 0, 0);
    const filter = EJSON.parse(filterText);
    const [items, total] = await Promise.all([
      col.find(filter).skip(skip).limit(limit).toArray(),
      col.countDocuments(filter),
    ]);
    return replyJson(res, 200, { items, total, limit, skip });
  }

  if (req.method === "POST" && resource === "documents") {
    const result = await col.insertOne(body.doc);
    return replyJson(res, 201, result);
  }

  if (req.method === "PUT" && resource === "documents") {
    const result = await col.replaceOne({ _id: body.id }, cleanDoc(body.doc));
    return replyJson(res, 200, result);
  }

  if (req.method === "DELETE" && resource === "documents") {
    const result = await col.deleteOne({ _id: body.id });
    return replyJson(res, 200, result);
  }

  if (req.method === "POST" && resource === "aggregate") {
    if (!Array.isArray(body.pipeline)) {
      throw new Error("Конвейер агрегации должен быть массивом JSON");
    }
    const items = await col.aggregate(body.pipeline).limit(MAX_LIMIT).toArray();
    return replyJson(res, 200, items);
  }

  return replyJson(res, 404, { error: "Маршрут не найден" });
}

async function serveStatic(res, pathname) {
  const rel = pathname === "/" ? "index.html" : pathname.replace(/^\/+/, "");
  const filePath = path.resolve(PUBLIC_DIR, rel);
  if (!filePath.startsWith(PUBLIC_DIR)) {
    res.writeHead(403);
    return res.end("Forbidden");
  }
  try {
    const data = await fs.readFile(filePath);
    const ext = path.extname(filePath);
    res.writeHead(200, { "Content-Type": MIME[ext] || "application/octet-stream" });
    res.end(data);
  } catch {
    res.writeHead(404);
    res.end("Not found");
  }
}

async function main() {
  client = new MongoClient(URI, { serverSelectionTimeoutMS: 4000 });
  await client.connect();
  db = client.db(DB_NAME);

  const server = http.createServer(async (req, res) => {
    const url = new URL(req.url, `http://${HOST}:${PORT}`);
    try {
      if (url.pathname.startsWith("/api/")) {
        await handleApi(req, res, url);
      } else {
        await serveStatic(res, decodeURIComponent(url.pathname));
      }
    } catch (err) {
      replyJson(res, 500, { error: err.message });
    }
  });

  server.listen(PORT, HOST, () => {
    console.log(`Сервер запущен: http://${HOST}:${PORT} (база ${DB_NAME})`);
  });

  process.on("SIGINT", async () => {
    await client.close();
    process.exit(0);
  });
}

main().catch((err) => {
  console.error("Не удалось запустить приложение:", err);
  process.exit(1);
});
