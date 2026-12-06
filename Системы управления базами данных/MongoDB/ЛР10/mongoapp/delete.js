const { MongoClient } = require("mongodb");

const uri = process.env.MONGODB_URI || "mongodb://127.0.0.1:27017/numismatics";
const client = new MongoClient(uri);

async function run() {
  try {
    await client.connect();
    const notes = client.db().collection("lab10_notes");

    const deleteResult = await notes.deleteOne({ title: "Тестовая монета 1" });
    console.log("Результат deleteOne():");
    console.dir(deleteResult, { depth: null });

    const deletedDocument = await notes.findOneAndDelete({ title: "Тестовая монета 2" });
    console.log("Документ, удалённый методом findOneAndDelete():");
    console.dir(deletedDocument, { depth: null });

    const remainingDocuments = await notes.find({}).sort({ year: 1 }).toArray();
    console.log("Документы, оставшиеся после удаления:");
    console.dir(remainingDocuments, { depth: null });
  } catch (error) {
    console.error("Ошибка удаления документов:", error);
    process.exitCode = 1;
  } finally {
    await client.close();
  }
}

run();
