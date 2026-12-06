const { MongoClient } = require("mongodb");

const uri = process.env.MONGODB_URI || "mongodb://127.0.0.1:27017/numismatics";
const client = new MongoClient(uri);

async function run() {
  try {
    await client.connect();
    const db = client.db();

    console.log("Подключение к MongoDB установлено.");
    console.log(`Текущая база данных: ${db.databaseName}`);
    console.log(`Коллекции: ${(await db.listCollections().toArray()).map(({ name }) => name).join(", ")}`);
  } catch (error) {
    console.error("Ошибка подключения:", error);
    process.exitCode = 1;
  } finally {
    await client.close();
    console.log("Подключение закрыто.");
  }
}

run();
