const { MongoClient } = require("mongodb");

const uri = process.env.MONGODB_URI || "mongodb://127.0.0.1:27017/numismatics";
const client = new MongoClient(uri);

async function run() {
  try {
    await client.connect();
    const notes = client.db().collection("lab10_notes");

    const oneResult = await notes.insertOne({
      title: "Учебная монета",
      year: 1900,
      catalogPrice: 1000,
      features: ["Учебный пример"]
    });

    console.log("Результат insertOne():");
    console.dir(oneResult, { depth: null });

    const manyResult = await notes.insertMany([
      {
        title: "Тестовая монета 1",
        year: 1913,
        catalogPrice: 2500,
        features: ["Учебный пример", "Серебро"]
      },
      {
        title: "Тестовая монета 2",
        year: 1924,
        catalogPrice: 1800,
        features: ["Учебный пример"]
      },
      {
        title: "Тестовая монета 3",
        year: 1961,
        catalogPrice: 500,
        features: ["Учебный пример"]
      }
    ]);

    console.log("Результат insertMany():");
    console.dir(manyResult, { depth: null });
  } catch (error) {
    console.error("Ошибка добавления документов:", error);
    process.exitCode = 1;
  } finally {
    await client.close();
  }
}

run();
