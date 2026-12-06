const { MongoClient } = require("mongodb");

const uri = process.env.MONGODB_URI || "mongodb://127.0.0.1:27017/numismatics";
const client = new MongoClient(uri);

async function run() {
  try {
    await client.connect();
    const notes = client.db().collection("lab10_notes");

    const updateResult = await notes.updateOne(
      { title: "Учебная монета" },
      { $set: { catalogPrice: 1200, updatedBy: "Node.js" } }
    );

    console.log("Результат updateOne():");
    console.dir(updateResult, { depth: null });

    const updatedDocument = await notes.findOneAndUpdate(
      { title: "Учебная монета" },
      { $set: { year: 1901 } },
      { returnDocument: "after" }
    );

    console.log("Документ после findOneAndUpdate():");
    console.dir(updatedDocument, { depth: null });
  } catch (error) {
    console.error("Ошибка обновления документа:", error);
    process.exitCode = 1;
  } finally {
    await client.close();
  }
}

run();
