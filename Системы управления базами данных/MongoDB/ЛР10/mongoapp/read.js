const { MongoClient } = require("mongodb");

const uri = process.env.MONGODB_URI || "mongodb://127.0.0.1:27017/numismatics";
const client = new MongoClient(uri);

async function run() {
  try {
    await client.connect();
    const notes = client.db().collection("lab10_notes");

    const documents = await notes.find({}).sort({ year: 1 }).toArray();
    console.log("Все документы lab10_notes:");
    console.dir(documents, { depth: null });

    const filteredDocument = await notes.findOne({ title: "Учебная монета" });
    console.log("Результат findOne() по названию «Учебная монета»:");
    console.dir(filteredDocument, { depth: null });
  } catch (error) {
    console.error("Ошибка чтения документов:", error);
    process.exitCode = 1;
  } finally {
    await client.close();
  }
}

run();
